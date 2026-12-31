"""Small RTSP client used to prove media really flows.

Transports: RTP/UDP, RTP/UDP multicast, RTP/RTSP/TCP, RTSPS (TLS), tunnelled over
HTTP or HTTPS, and over WebSocket. A stream passes only if RTP packets arrive.
"""
import base64, hashlib, os, re, socket, ssl, struct, time, uuid
from urllib.parse import urlsplit, urljoin

from .soap import redact, stamp

BACKCHANNEL = "www.onvif.org/ver20/backchannel"


class RtspError(Exception):
    pass


def _tls(verify):
    ctx = ssl.create_default_context(cafile=verify if isinstance(verify, str) else None)
    if verify is False:                      # only when the user passed --insecure
        ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
    return ctx


class Rtsp:
    def __init__(self, url, user, password, transport="tcp", verify=True, timeout=10, host=None, log=None):
        """transport: udp | multicast | tcp | http | https | websocket"""
        u = urlsplit(url)
        self.log = [] if log is None else log
        self.transport, self.user, self.password, self.timeout = transport, user, password, timeout
        self.host = host or u.hostname
        secure = u.scheme in ("rtsps", "https", "wss") or transport == "https"
        self.port = u.port or {"rtsps": 322, "https": 443, "http": 80, "ws": 80, "wss": 443}.get(u.scheme, 554)
        netloc = u.netloc.rsplit("@", 1)[-1]
        path = u.path + (f"?{u.query}" if u.query else "")
        scheme = "rtsps" if u.scheme == "rtsps" else "rtsp"
        self.url = url if u.scheme in ("rtsp", "rtsps") else f"{scheme}://{netloc}{path}"
        self.cseq, self.session, self.challenge, self.buf = 0, None, None, b""
        self.packets, self.payload, self.extensions = 0, b"", set()
        self.sock = self._open(secure, verify)
        self.wsock = self.sock
        if transport in ("http", "https"):
            self._tunnel(netloc, path, secure, verify)
        elif transport == "websocket":
            self._websocket(netloc, path)

    def _open(self, secure, verify):
        s = socket.create_connection((self.host, self.port), self.timeout)
        return _tls(verify).wrap_socket(s, server_hostname=self.host) if secure else s

    # -- tunnels ------------------------------------------------------------
    def _tunnel(self, netloc, path, secure, verify):
        """ONVIF Streaming spec: GET carries device-to-client, POST carries base64 requests."""
        cookie = uuid.uuid4().hex[:22]
        head = f"Host: {netloc}\r\nx-sessioncookie: {cookie}\r\nPragma: no-cache\r\nCache-Control: no-cache\r\n"
        auth = ""
        for _ in range(2):
            self.sock.sendall(f"GET {path} HTTP/1.0\r\n{head}Accept: application/x-rtsp-tunnelled\r\n{auth}\r\n".encode())
            status, headers = self._http_head()
            if status == 401 and "www-authenticate" in headers and not auth:
                self.challenge = headers["www-authenticate"]
                auth = self._authorization("GET", path)
                self.sock.close()
                self.sock, self.buf = self._open(secure, verify), b""
                continue
            break
        if status != 200:
            raise RtspError(f"HTTP tunnel GET returned {status}")
        self.wsock = self._open(secure, verify)
        auth = self._authorization("POST", path) if self.challenge else ""
        self.wsock.sendall((f"POST {path} HTTP/1.0\r\n{head}Content-Type: application/x-rtsp-tunnelled\r\n"
                            f"Content-Length: 32767\r\n{auth}\r\n").encode())

    def _websocket(self, netloc, path):
        """RTSP over WebSocket, sub-protocol rtsp.onvif.org."""
        key = base64.b64encode(os.urandom(16)).decode()
        auth = ""
        for _ in range(2):
            self.sock.sendall((f"GET {path} HTTP/1.1\r\nHost: {netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
                               f"Sec-WebSocket-Protocol: rtsp.onvif.org\r\n{auth}\r\n").encode())
            status, headers = self._http_head()
            if status == 401 and "www-authenticate" in headers and not auth:
                self.challenge = headers["www-authenticate"]
                auth = self._authorization("GET", path)
                continue
            break
        if status != 101:
            raise RtspError(f"WebSocket upgrade returned {status}")
        self.wsbuf, self.buf = self.buf, b""

    def _http_head(self):
        while b"\r\n\r\n" not in self.buf:
            self._fill()
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        lines = head.decode(errors="replace").split("\r\n")
        headers = {k.strip().lower(): v.strip() for k, v in (l.split(":", 1) for l in lines[1:] if ":" in l)}
        return int(lines[0].split()[1]), headers

    # -- byte stream --------------------------------------------------------
    def _raw(self, n=65536):
        d = self.sock.recv(n)
        if not d:
            raise RtspError("connection closed by device")
        return d

    def _fill(self):
        if self.transport != "websocket" or not hasattr(self, "wsbuf"):
            self.buf += self._raw()
            return
        def take(n):
            while len(self.wsbuf) < n:
                self.wsbuf += self._raw()
            out, self.wsbuf = self.wsbuf[:n], self.wsbuf[n:]
            return out
        b0, b1 = take(2)
        length = b1 & 0x7F
        if length == 126:
            length = struct.unpack(">H", take(2))[0]
        elif length == 127:
            length = struct.unpack(">Q", take(8))[0]
        payload = take(length)
        if b0 & 0x0F in (0, 1, 2):
            self.buf += payload

    def _send(self, data):
        if self.transport in ("http", "https"):
            data = base64.b64encode(data)
        elif self.transport == "websocket":
            mask = os.urandom(4)
            n = len(data)
            head = bytes([0x82, 0x80 | n]) if n < 126 else bytes([0x82, 0xFE]) + struct.pack(">H", n)
            data = head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.wsock.sendall(data)

    def _message(self):
        """Return the next RTSP response, counting interleaved RTP on the way."""
        while True:
            while len(self.buf) < 4:
                self._fill()
            if self.buf[0] == 0x24:                        # '$' interleaved frame
                size = struct.unpack(">H", self.buf[2:4])[0]
                while len(self.buf) < 4 + size:
                    self._fill()
                if self.buf[1] % 2 == 0 and size >= 12:
                    self._rtp(self.buf[4:4 + size])
                self.buf = self.buf[4 + size:]
                return None
            if b"\r\n\r\n" not in self.buf:
                self._fill()
                continue
            status, headers = self._http_head()
            size = int(headers.get("content-length", 0))
            while len(self.buf) < size:
                self._fill()
            body, self.buf = self.buf[:size], self.buf[size:]
            return status, headers, body.decode(errors="replace")

    def _rtp(self, packet):
        self.packets += 1
        offset = 12 + 4 * (packet[0] & 0x0F)
        if packet[0] & 0x10 and len(packet) >= offset + 4:       # header extension present
            profile, words = struct.unpack(">HH", packet[offset:offset + 4])
            self.extensions.add(profile)
            offset += 4 + 4 * words
        if len(self.payload) < 2_000_000:
            self.payload += packet[offset:]

    # -- RTSP ---------------------------------------------------------------
    def _authorization(self, method, uri):
        c = self.challenge
        if c.lower().startswith("basic"):
            raise RtspError("device offers only Basic auth; refusing to send the password in clear")
        p = dict(re.findall(r'(\w+)="?([^",]+)"?', c))
        algo = p.get("algorithm", "MD5").upper()
        h = lambda v: (hashlib.sha256 if algo.startswith("SHA-256") else hashlib.md5)(v.encode()).hexdigest()
        ha1 = h(f"{self.user}:{p['realm']}:{self.password}")
        ha2 = h(f"{method}:{uri}")
        extra = ""
        if "auth" in p.get("qop", ""):
            cn = os.urandom(8).hex()
            resp = h(f"{ha1}:{p['nonce']}:00000001:{cn}:auth:{ha2}")
            extra = f', qop=auth, nc=00000001, cnonce="{cn}"'
        else:
            resp = h(f"{ha1}:{p['nonce']}:{ha2}")
        return (f'Authorization: Digest username="{self.user}", realm="{p["realm"]}", nonce="{p["nonce"]}", '
                f'uri="{uri}", response="{resp}", algorithm={algo}{extra}\r\n')

    def request(self, method, uri=None, headers="", retry=True):
        uri = uri or self.url
        self.cseq += 1
        auth = self._authorization(method, uri) if self.challenge else ""
        sess = f"Session: {self.session}\r\n" if self.session else ""
        self._send(f"{method} {uri} RTSP/1.0\r\nCSeq: {self.cseq}\r\n{auth}{sess}{headers}\r\n".encode())
        reply = None
        while reply is None:
            reply = self._message()
        status, h, body = reply
        shown = f"{method} {uri} RTSP/1.0\nCSeq: {self.cseq}\n" + ("Authorization: Digest ***\n" if auth else "") + sess + headers
        answer = "".join(f"{k}: {v}\n" for k, v in h.items()) + ("\n" + body if body else "")
        self.log.append({"time": stamp(), "proto": f"RTSP over {self.transport}", "url": redact(uri), "status": status,
                         "request": redact(shown.replace("\r", "")), "response": redact(answer.replace("\r", ""))[:4000]})
        if status == 401 and retry and "www-authenticate" in h:
            self.challenge = h["www-authenticate"]
            return self.request(method, uri, headers, retry=False)
        if status != 200:
            raise RtspError(f"{method} returned {status}")
        return h, body

    def play(self, kind="video", seconds=4, backchannel=False, replay=False, want=5):
        """DESCRIBE/SETUP/PLAY one media section; return dict(codec, packets, sdp)."""
        extra = f"Require: {BACKCHANNEL}\r\n" if backchannel else ""
        self.request("OPTIONS")
        h, sdp = self.request("DESCRIBE", headers="Accept: application/sdp\r\n" + extra)
        base = h.get("content-base", self.url + "/")
        sections = ["m=" + s for s in re.split(r"(?m)^m=", sdp)[1:]]
        match = [s for s in sections if s.startswith("m=" + kind)]
        if backchannel:
            match = [s for s in match if "a=sendonly" in s]
        if not match:
            raise RtspError(f"SDP has no {'backchannel ' if backchannel else ''}{kind} media")
        media = match[0]
        m = re.search(r"a=rtpmap:\d+ ([\w.\-]+)", media)
        pt = media.split("\n")[0].split()[3]
        codec = m.group(1).upper() if m else {"26": "JPEG", "0": "PCMU", "8": "PCMA"}.get(pt, pt)
        control = re.search(r"a=control:(\S+)", media)
        control = control.group(1) if control else ""
        track = control if "://" in control else base.rstrip("/") + ("/" + control if control and control != "*" else "")
        udp = None
        if self.transport == "udp":
            udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            for port in range(50000, 50200, 2):
                try:
                    udp.bind(("", port))
                    break
                except OSError:
                    continue
            spec = f"RTP/AVP;unicast;client_port={port}-{port + 1}"
        elif self.transport == "multicast":
            spec = "RTP/AVP;multicast"
        else:
            spec = "RTP/AVP/TCP;unicast;interleaved=0-1"
        th, _ = self.request("SETUP", track, f"Transport: {spec}\r\n{extra}")
        self.session = th.get("session", "").split(";")[0]
        if self.transport == "multicast":
            udp = self._join(th.get("transport", ""))
        rng = "Rate-Control: yes\r\n" if replay else ""
        self.request("PLAY", headers=f"Range: npt=0.000-\r\n{rng}{extra}" if not replay else f"{rng}{extra}")
        deadline = time.time() + seconds
        try:
            while time.time() < deadline and self.packets < want and not backchannel:
                if udp:
                    udp.settimeout(max(0.1, deadline - time.time()))
                    packet = udp.recv(65536)
                    if len(packet) >= 12:
                        self._rtp(packet)
                else:
                    self.sock.settimeout(max(0.1, deadline - time.time()))
                    self._message()
        except (socket.timeout, TimeoutError):
            pass
        finally:
            self.sock.settimeout(self.timeout)
            if udp:
                udp.close()
        if not backchannel and not self.packets:
            raise RtspError("PLAY accepted but no RTP packets received")
        self.log.append({"time": stamp(), "proto": f"RTP over {self.transport}", "url": redact(self.url), "status": "-",
                         "request": f"received media after PLAY ({kind})",
                         "response": f"codec {codec}, {self.packets} RTP packets, {len(self.payload)} payload bytes"})
        return {"codec": codec, "packets": self.packets, "sdp": sdp,
                "payload": self.payload, "extensions": self.extensions}

    def _join(self, transport):
        d = re.search(r"destination=([\d.]+)", transport)
        p = re.search(r"(?<!_)port=(\d+)", transport)
        if not d or not p:
            raise RtspError("multicast SETUP reply lacks destination/port")
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("", int(p.group(1))))
        s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP,
                     socket.inet_aton(d.group(1)) + socket.inet_aton("0.0.0.0"))
        return s

    def close(self):
        try:
            if self.session:
                self.request("TEARDOWN")
        except Exception:
            pass
        finally:
            self.sock.close()
            if self.wsock is not self.sock:
                self.wsock.close()

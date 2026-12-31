"""A fake ONVIF device (SOAP + RTSP) used to test the tester. Not a real implementation.

Every SOAP request is validated against ONVIF's schemas when a validator is supplied,
and WS-UsernameToken / HTTP Digest credentials are verified.
"""
import base64, hashlib, re, socket, socketserver, struct, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import requests
from lxml import etree

from onvif.soap import NS, WSSE

USER, PASSWORD = "admin", "s3cret-pass"
DECL = " ".join(f'xmlns:{p}="{u}"' for p, u in NS.items())


def md5(v):
    return hashlib.md5(v.encode()).hexdigest()


def digest_ok(header, method):
    p = dict(re.findall(r'(\w+)="?([^",]+)"?', header or ""))
    if p.get("username") != USER:
        return False
    ha1, ha2 = md5(f"{USER}:mock:{PASSWORD}"), md5(f"{method}:{p.get('uri')}")
    mid = f"{p['nonce']}:{p['nc']}:{p['cnonce']}:{p['qop']}" if "qop" in p else p.get("nonce")
    return p.get("response") == md5(f"{ha1}:{mid}:{ha2}")


VSC = '<tt:Name>vs</tt:Name><tt:UseCount>1</tt:UseCount><tt:SourceToken>src1</tt:SourceToken><tt:Bounds x="0" y="0" width="1920" height="1080"/>'
MULTICAST = ('<tt:Multicast><tt:Address><tt:Type>IPv4</tt:Type><tt:IPv4Address>239.0.0.1</tt:IPv4Address></tt:Address><tt:Port>5000</tt:Port>'
             '<tt:TTL>1</tt:TTL><tt:AutoStart>false</tt:AutoStart></tt:Multicast>')
VEC = ('<tt:Name>ve</tt:Name><tt:UseCount>1</tt:UseCount><tt:Encoding>H264</tt:Encoding><tt:Resolution><tt:Width>640</tt:Width><tt:Height>480</tt:Height>'
       f'</tt:Resolution><tt:Quality>5</tt:Quality>{MULTICAST}<tt:SessionTimeout>PT60S</tt:SessionTimeout>')


def responses(base, rtsp):
    """Canned reply bodies keyed by (namespace prefix, operation)."""
    services = "".join(f"<tds:Service><tds:Namespace>{NS[p]}</tds:Namespace><tds:XAddr>{base}/{p}</tds:XAddr><tds:Version>"
                       "<tt:Major>2</tt:Major><tt:Minor>0</tt:Minor></tds:Version></tds:Service>"
                       for p in ("tds", "tev", "trt", "tr2", "tptz", "timg", "tan", "tmd", "trc", "tse", "trp", "trv"))
    scopes = "".join(f"<tds:Scopes><tt:ScopeDef>Configurable</tt:ScopeDef><tt:ScopeItem>onvif://www.onvif.org/Profile/{s}</tt:ScopeItem></tds:Scopes>"
                     for s in ("Streaming", "G", "T", "M"))
    topics = ('<tev:TopicSet xmlns:t="http://www.onvif.org/ver10/topics"><t:VideoSource><MotionAlarm/><ImageTooDark><ImagingService/></ImageTooDark></t:VideoSource>'
              "<t:Media><ProfileChanged/><ConfigurationChanged/></t:Media><t:RecordingHistory><Recording><State/></Recording><Track><State/></Track></t:RecordingHistory>"
              "<t:RecordingConfig><JobState/></t:RecordingConfig></tev:TopicSet>")
    r = {
        ("tds", "GetDeviceInformation"): "<tds:Manufacturer>Mock</tds:Manufacturer><tds:Model>&lt;b&gt;M1</tds:Model><tds:FirmwareVersion>1.0</tds:FirmwareVersion>"
                                         "<tds:SerialNumber>1</tds:SerialNumber><tds:HardwareId>1</tds:HardwareId>",
        ("tds", "GetServices"): services,
        ("tds", "GetServiceCapabilities"): '<tds:Capabilities><tds:Network NTP="1" DynDNS="true" ZeroConfiguration="true" IPFilter="true"/>'
                                           '<tds:Security TLS1.2="true"/><tds:System/><tds:Misc AuxiliaryCommands="tt:Wiper|On tt:Wiper|Off"/></tds:Capabilities>',
        ("tds", "GetScopes"): scopes,
        ("tds", "GetIPAddressFilter"): "<tds:IPAddressFilter><tt:Type>Allow</tt:Type></tds:IPAddressFilter>",
        ("tds", "GetSNMPConfiguration"): "<tds:SNMPConfiguration><tds:Enabled>false</tds:Enabled></tds:SNMPConfiguration>",
        ("tds", "GetAccessPolicy"): "<tds:PolicyFile><tt:Data>eA==</tt:Data></tds:PolicyFile>",
        ("tds", "GetPasswordComplexityConfiguration"): "<tds:MinLen>8</tds:MinLen>",
        ("tds", "GetPasswordHistoryConfiguration"): "<tds:Enabled>false</tds:Enabled><tds:Length>3</tds:Length>",
        ("tds", "GetAuthFailureWarningConfiguration"): "<tds:Enabled>false</tds:Enabled><tds:MonitorPeriod>60</tds:MonitorPeriod><tds:MaxAuthFailures>5</tds:MaxAuthFailures>",
        ("tds", "CreateStorageConfiguration"): "<tds:Token>st1</tds:Token>",
        ("trc", "GetRecordingConfiguration"): "<trc:RecordingConfiguration><tt:Source><tt:SourceId>u</tt:SourceId><tt:Name>n</tt:Name><tt:Location>l</tt:Location><tt:Description>d</tt:Description><tt:Address>urn:a</tt:Address></tt:Source><tt:Content>c</tt:Content><tt:MaximumRetentionTime>PT0S</tt:MaximumRetentionTime></trc:RecordingConfiguration>",
        ("trc", "GetTrackConfiguration"): "<trc:TrackConfiguration><tt:TrackType>Video</tt:TrackType><tt:Description>t</tt:Description></trc:TrackConfiguration>",
        ("trc", "GetRecordingJobConfiguration"): "<trc:JobConfiguration><tt:RecordingToken>rec1</tt:RecordingToken><tt:Mode>Idle</tt:Mode><tt:Priority>1</tt:Priority></trc:JobConfiguration>",
        ("tds", "GetHostname"): "<tds:HostnameInformation><tt:FromDHCP>false</tt:FromDHCP><tt:Name>cam</tt:Name></tds:HostnameInformation>",
        ("tds", "GetDNS"): "<tds:DNSInformation><tt:FromDHCP>false</tt:FromDHCP><tt:DNSManual><tt:Type>IPv4</tt:Type><tt:IPv4Address>10.0.0.1</tt:IPv4Address></tt:DNSManual></tds:DNSInformation>",
        ("tds", "GetNTP"): "<tds:NTPInformation><tt:FromDHCP>false</tt:FromDHCP><tt:NTPManual><tt:Type>DNS</tt:Type><tt:DNSname>pool.ntp.org</tt:DNSname></tt:NTPManual></tds:NTPInformation>",
        ("tds", "GetNetworkInterfaces"): '<tds:NetworkInterfaces token="eth0"><tt:Enabled>true</tt:Enabled></tds:NetworkInterfaces>',
        ("tds", "GetNetworkProtocols"): "<tds:NetworkProtocols><tt:Name>HTTP</tt:Name><tt:Enabled>true</tt:Enabled><tt:Port>80</tt:Port></tds:NetworkProtocols>",
        ("tds", "GetNetworkDefaultGateway"): "<tds:NetworkGateway><tt:IPv4Address>10.0.0.1</tt:IPv4Address></tds:NetworkGateway>",
        ("tds", "GetZeroConfiguration"): "<tds:ZeroConfiguration><tt:InterfaceToken>eth0</tt:InterfaceToken><tt:Enabled>false</tt:Enabled></tds:ZeroConfiguration>",
        ("tds", "GetSystemDateAndTime"): "<tds:SystemDateAndTime><tt:DateTimeType>Manual</tt:DateTimeType><tt:DaylightSavings>false</tt:DaylightSavings></tds:SystemDateAndTime>",
        ("tds", "GetDiscoveryMode"): "<tds:DiscoveryMode>Discoverable</tds:DiscoveryMode>",
        ("tds", "GetRelayOutputs"): '<tds:RelayOutputs token="r1"><tt:Properties><tt:Mode>Bistable</tt:Mode><tt:DelayTime>PT1S</tt:DelayTime><tt:IdleState>open</tt:IdleState></tt:Properties></tds:RelayOutputs>',
        ("tds", "GetRelayOutputsIO"): '<tds:RelayOutputs token="r1"><tt:Properties><tt:Mode>Bistable</tt:Mode><tt:DelayTime>PT1S</tt:DelayTime><tt:IdleState>open</tt:IdleState></tt:Properties></tds:RelayOutputs>',
        ("tmd", "GetDigitalInputs"): '<tmd:DigitalInputs token="d1" IdleState="open"/>',
        ("tmd", "GetVideoSources"): "<tmd:Token>src1</tmd:Token>",
        ("tmd", "GetAudioSources"): "<tmd:Token>a1</tmd:Token>",
        ("tmd", "GetAudioOutputs"): "<tmd:Token>o1</tmd:Token>",
        ("tev", "GetEventProperties"): topics,
        ("tev", "CreatePullPointSubscription"): f"<tev:SubscriptionReference><wsa:Address>{base}/sub</wsa:Address></tev:SubscriptionReference>",
        ("wsnt", "Subscribe"): f"<wsnt:SubscriptionReference><wsa:Address>{base}/sub</wsa:Address></wsnt:SubscriptionReference>",
        ("trt", "GetProfiles"): '<trt:Profiles token="p1"><tt:Name>p</tt:Name><tt:PTZConfiguration token="ptz1"/></trt:Profiles>',
        ("trt", "CreateProfile"): '<trt:Profile token="tmp"><tt:Name>t</tt:Name></trt:Profile>',
        ("trt", "GetVideoSources"): '<trt:VideoSources token="src1"/>',
        ("trt", "GetAudioSources"): '<trt:AudioSources token="a1"/>',
        ("trt", "GetStreamUri"): f"<trt:MediaUri><tt:Uri>{rtsp}/video</tt:Uri></trt:MediaUri>",
        ("tr2", "GetProfiles"): '<tr2:Profiles token="p1"><tr2:Name>p</tr2:Name><tr2:Configurations><tr2:VideoEncoder/><tr2:AudioEncoder/><tr2:Metadata/><tr2:PTZ/></tr2:Configurations></tr2:Profiles>',
        ("tr2", "GetStreamUri"): f"<tr2:Uri>{rtsp}/video</tr2:Uri>",
        ("tr2", "CreateProfile"): "<tr2:Token>tmp</tr2:Token>",
        ("tr2", "CreateOSD"): "<tr2:OSDToken>osd1</tr2:OSDToken>",
        ("tr2", "GetSnapshotUri"): f"<tr2:Uri>{base}/snapshot.jpg</tr2:Uri>",
        ("tr2", "GetServiceCapabilities"): f'<tr2:Capabilities><tr2:ProfileCapabilities MaximumNumberOfProfiles="4"/><tr2:StreamingCapabilities RTPMulticast="true" RTSPWebSocketUri="{rtsp.replace("rtsp", "ws")}/ws"/></tr2:Capabilities>',
        ("tptz", "GetNodes"): '<tptz:PTZNode token="n1"/>',
        ("tptz", "GetConfigurations"): '<tptz:PTZConfiguration token="ptz1"><tt:Name>ptz</tt:Name><tt:UseCount>1</tt:UseCount><tt:NodeToken>n1</tt:NodeToken></tptz:PTZConfiguration>',
        ("tptz", "GetStatus"): '<tptz:PTZStatus><tt:Position><tt:PanTilt x="0" y="0"/></tt:Position></tptz:PTZStatus>',
        ("tptz", "SetPreset"): "<tptz:PresetToken>pre1</tptz:PresetToken>",
        ("timg", "GetImagingSettings"): "<timg:ImagingSettings><tt:Brightness>50</tt:Brightness></timg:ImagingSettings>",
        ("tan", "GetRules"): '<tan:Rule Name="m" Type="tt:CellMotionDetector"><tt:Parameters/></tan:Rule>',
        ("tan", "GetAnalyticsModules"): '<tan:AnalyticsModule Name="m" Type="tt:CellMotionEngine"><tt:Parameters/></tan:AnalyticsModule>',
        ("trc", "GetRecordings"): "<trc:RecordingItem><tt:RecordingToken>rec1</tt:RecordingToken><tt:Tracks><tt:Track><tt:TrackToken>v1</tt:TrackToken></tt:Track></tt:Tracks></trc:RecordingItem>",
        ("trc", "GetRecordingJobs"): "<trc:JobItem><tt:JobToken>j1</tt:JobToken></trc:JobItem>",
        ("trc", "CreateRecording"): "<trc:RecordingToken>tmp</trc:RecordingToken>",
        ("trc", "CreateTrack"): "<trc:TrackToken>tmp</trc:TrackToken>",
        ("trc", "CreateRecordingJob"): "<trc:JobToken>tmp</trc:JobToken>",
        ("tse", "FindRecordings"): "<tse:SearchToken>s1</tse:SearchToken>",
        ("tse", "FindEvents"): "<tse:SearchToken>s2</tse:SearchToken>",
        ("trp", "GetReplayUri"): f"<trp:Uri>{rtsp}/replay</trp:Uri>",
        ("trp", "GetReplayConfiguration"): "<trp:Configuration><tt:SessionTimeout>PT60S</tt:SessionTimeout></trp:Configuration>",
        ("trv", "GetReceivers"): "<trv:Receivers><tt:Token>rv1</tt:Token></trv:Receivers>",
        ("trv", "CreateReceiver"): "<trv:Receiver><tt:Token>tmp</tt:Token></trv:Receiver>",
    }
    for prefix, name in (("trt", "Configurations"), ("tr2", "Configurations")):
        for family, inner in (("VideoSource", VSC), ("VideoEncoder", None), ("AudioSource", None), ("AudioEncoder", None), ("Metadata", None),
                              ("AudioOutput", None), ("AudioDecoder", None), ("Analytics", None)):
            if family == "VideoEncoder":
                inner = VEC if prefix == "trt" else ('<tt:Name>ve</tt:Name><tt:UseCount>1</tt:UseCount><tt:Encoding>H264</tt:Encoding>'
                                                     '<tt:Resolution><tt:Width>640</tt:Width><tt:Height>480</tt:Height></tt:Resolution><tt:Quality>5</tt:Quality>')
            elif family == "AudioSource":
                inner = "<tt:Name>as</tt:Name><tt:UseCount>1</tt:UseCount><tt:SourceToken>a1</tt:SourceToken>"
            elif family == "AudioEncoder":
                inner = ("<tt:Name>ae</tt:Name><tt:UseCount>1</tt:UseCount><tt:Encoding>" + ("G711" if prefix == "trt" else "PCMU") + "</tt:Encoding><tt:Bitrate>64</tt:Bitrate><tt:SampleRate>8</tt:SampleRate>"
                         + (MULTICAST + "<tt:SessionTimeout>PT60S</tt:SessionTimeout>" if prefix == "trt" else ""))
            elif family == "Metadata":
                inner = "<tt:Name>md</tt:Name><tt:UseCount>1</tt:UseCount>" + MULTICAST + "<tt:SessionTimeout>PT60S</tt:SessionTimeout>"
            elif inner is None:
                inner = "<tt:Name>x</tt:Name><tt:UseCount>1</tt:UseCount>"
            r[(prefix, f"Get{family}Configurations")] = f'<{prefix}:{name} token="{family}1">{inner}</{prefix}:{name}>'
    return r


def notify(url):
    try:
        requests.post(url, data=b"<Notify/>", timeout=5)
    except requests.ConnectionError:
        pass                        # the tester has already closed its listener


class Soap(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, body, headers=()):
        self.send_response(status)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(200, b"\xff\xd8\xff\xd9")

    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        root = etree.fromstring(data)
        operation = root.find("s:Body", NS)[0]
        q = etree.QName(operation)
        prefix = next(p for p, u in NS.items() if u == q.namespace)
        name = q.localname
        anonymous = name == "GetSystemDateAndTime"
        token = root.find(f".//{{{WSSE}}}UsernameToken")
        authed = digest_ok(self.headers.get("Authorization"), "POST")
        if token is not None:
            get = lambda n: next(e.text for e in token if e.tag.endswith("}" + n))
            expected = base64.b64encode(hashlib.sha1(base64.b64decode(get("Nonce")) + get("Created").encode() + PASSWORD.encode()).digest()).decode()
            authed = authed or expected == get("Password")
        if not authed and not anonymous:
            return self.reply(401, b"", [("WWW-Authenticate", 'Digest realm="mock", nonce="abc", qop="auth"')])
        schema = self.server.schema
        if schema is not None and prefix != "wsnt" and not schema.validate(etree.fromstring(etree.tostring(operation))):
            self.server.violations.append(f"{prefix}:{name}: {schema.error_log.last_error.message}")
        key = "GetRelayOutputsIO" if (name == "GetRelayOutputs" and self.path == "/tmd") else name
        body = f"<{prefix}:{name}Response>{self.server.canned.get((prefix, key), '')}</{prefix}:{name}Response>"
        if name == "Subscribe":
            consumer = operation.find(".//wsa:Address", NS).text
            self.server.consumer = consumer
        if name == "SetSynchronizationPoint" and self.server.consumer:
            threading.Thread(target=notify, args=(self.server.consumer,), daemon=True).start()
        self.reply(200, f'<s:Envelope {DECL}><s:Body>{body}</s:Body></s:Envelope>'.encode(),
                   [("Content-Type", "application/soap+xml")])


class RtspHandler(socketserver.BaseRequestHandler):
    """RTSP over TCP (interleaved), RTP/UDP and the HTTP tunnel."""
    tunnels = {}

    def handle(self):
        sock, buf = self.request, b""
        while b"\r\n\r\n" not in buf:
            d = sock.recv(4096)
            if not d:
                return
            buf += d
        head = buf.split(b"\r\n\r\n")[0].decode()
        cookie = re.search(r"x-sessioncookie: (\S+)", head)
        if head.startswith("GET ") and cookie:
            self.tunnels[cookie[1]] = sock
            sock.sendall(b"HTTP/1.0 200 OK\r\nContent-Type: application/x-rtsp-tunnelled\r\n\r\n")
            time.sleep(8)
        elif "Upgrade: websocket" in head:
            sock.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n\r\n")
            self.serve(WebSocket(sock), WebSocket(sock), b"", encoded=False)
        elif head.startswith("POST ") and cookie:
            self.serve(sock, self.tunnels[cookie[1]], buf.split(b"\r\n\r\n", 1)[1], encoded=True)
        else:
            self.serve(sock, sock, buf, encoded=False)

    def serve(self, inbound, outbound, buf, encoded):
        transport, raw, buf = None, buf if encoded else b"", b"" if encoded else buf
        while True:
            if encoded:
                usable = len(raw) - len(raw) % 4
                buf, raw = buf + base64.b64decode(raw[:usable]), raw[usable:]
            while b"\r\n\r\n" not in buf:
                try:
                    d = inbound.recv(4096)
                except OSError:
                    return
                if not d:
                    return
                if encoded:
                    raw += d
                    usable = len(raw) - len(raw) % 4
                    buf, raw = buf + base64.b64decode(raw[:usable]), raw[usable:]
                else:
                    buf += d
            message, buf = buf.split(b"\r\n\r\n", 1)
            lines = message.decode().split("\r\n")
            method, url = lines[0].split()[:2]
            h = {k.lower(): v.strip() for k, v in (l.split(":", 1) for l in lines[1:])}
            answer, body = [f"CSeq: {h['cseq']}"], ""
            if method != "OPTIONS" and not digest_ok(h.get("authorization"), method):
                outbound.sendall(f'RTSP/1.0 401 Unauthorized\r\nCSeq: {h["cseq"]}\r\nWWW-Authenticate: Digest realm="mock", nonce="n1"\r\n\r\n'.encode())
                continue
            if method == "DESCRIBE":
                body = ("v=0\r\nm=video 0 RTP/AVP 96\r\na=rtpmap:96 H264/90000\r\na=control:t1\r\n"
                        "m=audio 0 RTP/AVP 0\r\na=control:t2\r\nm=application 0 RTP/AVP 107\r\na=rtpmap:107 vnd.onvif.metadata/90000\r\na=control:t3\r\n")
                if "require" in h:
                    body += "m=audio 0 RTP/AVP 0\r\na=control:t4\r\na=sendonly\r\n"
                answer.append(f"Content-Length: {len(body)}")
            if method == "SETUP":
                transport = h["transport"]
                answer += ["Session: 1", f"Transport: {transport}"]
            outbound.sendall(("RTSP/1.0 200 OK\r\n" + "\r\n".join(answer) + "\r\n\r\n" + body).encode())
            if method == "PLAY":
                packet = struct.pack(">BBHII", 0x90, 96, 1, 0, 1) + struct.pack(">HH", 0xABAC, 0) + \
                    b'<tt:MetadataStream><tt:Class/></tt:MetadataStream>'
                port = re.search(r"client_port=(\d+)", transport)
                for _ in range(6):
                    if port:
                        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as u:
                            u.sendto(packet, (self.client_address[0], int(port[1])))
                    elif "interleaved" in transport:
                        outbound.sendall(b"$\x00" + struct.pack(">H", len(packet)) + packet)
                    time.sleep(0.01)
            if method == "TEARDOWN":
                return


class WebSocket:
    """Server side of the framing: unmask what arrives, wrap what leaves."""

    def __init__(self, sock):
        self.sock = sock

    def _take(self, n):
        out = b""
        while len(out) < n:
            d = self.sock.recv(n - len(out))
            if not d:
                raise OSError("closed")
            out += d
        return out

    def recv(self, _):
        size = self._take(2)[1] & 0x7F
        if size == 126:
            size = struct.unpack(">H", self._take(2))[0]
        mask = self._take(4)
        return bytes(b ^ mask[i % 4] for i, b in enumerate(self._take(size)))

    def sendall(self, data):
        head = bytes([0x82, len(data)]) if len(data) < 126 else b"\x82\x7e" + struct.pack(">H", len(data))
        self.sock.sendall(head + data)


def start(schema=None, tls_context=None):
    """Run the mock on 127.0.0.1; returns (soap_server, rtsp_server)."""
    socketserver.ThreadingTCPServer.daemon_threads = True
    rtsp = socketserver.ThreadingTCPServer(("127.0.0.1", 0), RtspHandler)
    soap = ThreadingHTTPServer(("127.0.0.1", 0), Soap)
    scheme, media = "http", "rtsp"
    if tls_context:
        for server in (soap, rtsp):
            server.socket = tls_context.wrap_socket(server.socket, server_side=True)
        scheme, media = "https", "rtsps"
    soap.schema, soap.violations, soap.consumer = schema, [], None
    soap.canned = responses(f"{scheme}://127.0.0.1:{soap.server_port}", f"{media}://127.0.0.1:{rtsp.server_address[1]}")
    for server in (soap, rtsp):
        threading.Thread(target=server.serve_forever, daemon=True).start()
    return soap, rtsp

"""WS-BaseNotification (Profile S §7.7) and a tiny MQTT subscriber (Profile M §8.5)."""
import queue, socket, struct, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, urlunsplit

from .soap import x, find, text

ACTION = "http://docs.oasis-open.org/wsn/bw-2/"


def reference(c, response):
    """Turn a SubscriptionReference into (url, extra SOAP headers per action).

    The host is replaced with the target address so credentials are never sent elsewhere.
    """
    ref = find(response, ".//{*}SubscriptionReference")
    address = text(ref, "wsa:Address")
    if not address:
        raise AssertionError("no SubscriptionReference/Address in the response")
    target = urlsplit(c.services["events"])
    u = urlsplit(address)
    url = urlunsplit((target.scheme, target.netloc, u.path, u.query, ""))
    from lxml import etree
    params = ""
    holder = find(ref, "wsa:ReferenceParameters")
    for p in holder if holder is not None else []:
        p.set("{http://www.w3.org/2005/08/addressing}IsReferenceParameter", "true")
        params += etree.tostring(p).decode()
    return url, lambda action: f"<wsa:Action>{action}</wsa:Action><wsa:To>{x(url)}</wsa:To>{params}"


def local_ip(target):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect((target, 9))
        return s.getsockname()[0]


class Consumer:
    """HTTP listener that receives Notify messages from the device (Profile S: Notify, Mandatory).

    Plain HTTP on the address facing the device; it is open only while the test runs.
    """

    def __init__(self, target):
        inbox = self.inbox = queue.Queue()

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 1_000_000))
                if self.client_address[0] == socket.gethostbyname(target) and b"Notify" in body:
                    inbox.put(body)
                self.send_response(200)
                self.end_headers()

            def log_message(self, *args):
                pass

        ip = local_ip(target)
        self.server = ThreadingHTTPServer((ip, 0), Handler)
        self.url = f"http://{ip}:{self.server.server_port}/notify"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def wait(self, seconds=8):
        try:
            return self.inbox.get(timeout=seconds)
        except queue.Empty:
            raise AssertionError("no Notify received from the device")

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def Subscribe(c, consumer_url):
    """Subscribe (WS-BaseNotification).

    Profile S §7.7: Mandatory
    """
    return c.call("events", f"<wsnt:Subscribe><wsnt:ConsumerReference><wsa:Address>{x(consumer_url)}</wsa:Address>"
                  "</wsnt:ConsumerReference><wsnt:InitialTerminationTime>PT60S</wsnt:InitialTerminationTime></wsnt:Subscribe>")


def Renew(c, url, headers):
    """Renew a subscription.

    Profile S §7.7: Mandatory
    Profile G §9.7: Mandatory
    Core: Conditional if MaxNotificationProducers is signalled
    """
    return c.call("events", "<wsnt:Renew><wsnt:TerminationTime>PT60S</wsnt:TerminationTime></wsnt:Renew>",
                  url=url, headers=headers(ACTION + "SubscriptionManager/RenewRequest"))


class Mqtt:
    """Just enough MQTT 3.1.1 to see whether the device publishes to a broker."""

    def __init__(self, broker, topic):
        u = urlsplit(broker if "//" in broker else "mqtt://" + broker)
        self.sock = socket.create_connection((u.hostname, u.port or 1883), 10)
        self._packet(0x10, self._s("MQTT") + b"\x04\x02\x00\x3c" + self._s("onvif-tester"))
        self._read()
        self._packet(0x82, b"\x00\x01" + self._s(topic + "/#") + b"\x00")

    @staticmethod
    def _s(v):
        return struct.pack(">H", len(v.encode())) + v.encode()

    def _packet(self, kind, body):
        n, length = len(body), b""
        while True:
            n, digit = divmod(n, 128)
            length += bytes([digit | (0x80 if n else 0)])
            if not n:
                break
        self.sock.sendall(bytes([kind]) + length + body)

    def _exact(self, n):
        out = b""
        while len(out) < n:
            d = self.sock.recv(n - len(out))
            if not d:
                raise AssertionError("broker closed the connection")
            out += d
        return out

    def _read(self):
        kind, size, shift = self._exact(1)[0], 0, 0
        while True:
            b = self._exact(1)[0]
            size |= (b & 127) << shift
            shift += 7
            if not b & 128:
                return kind, self._exact(size)

    def wait_publish(self, seconds=15):
        end = time.time() + seconds
        while time.time() < end:
            self.sock.settimeout(max(0.1, end - time.time()))
            try:
                if self._read()[0] >> 4 == 3:
                    return
            except (socket.timeout, TimeoutError):
                break
        raise AssertionError("nothing was published to the broker")

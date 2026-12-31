"""SOAP 1.2 transport for ONVIF: HTTP/HTTPS, HTTP Digest and WS-UsernameToken."""
import base64, datetime, hashlib, os, re
from xml.sax.saxutils import escape
import requests
from requests.auth import HTTPDigestAuth
from lxml import etree

NS = {
    "s": "http://www.w3.org/2003/05/soap-envelope",
    "tds": "http://www.onvif.org/ver10/device/wsdl",
    "tev": "http://www.onvif.org/ver10/events/wsdl",
    "trt": "http://www.onvif.org/ver10/media/wsdl",
    "tr2": "http://www.onvif.org/ver20/media/wsdl",
    "tptz": "http://www.onvif.org/ver20/ptz/wsdl",
    "timg": "http://www.onvif.org/ver20/imaging/wsdl",
    "tan": "http://www.onvif.org/ver20/analytics/wsdl",
    "tmd": "http://www.onvif.org/ver10/deviceIO/wsdl",
    "trc": "http://www.onvif.org/ver10/recording/wsdl",
    "tse": "http://www.onvif.org/ver10/search/wsdl",
    "trp": "http://www.onvif.org/ver10/replay/wsdl",
    "trv": "http://www.onvif.org/ver10/receiver/wsdl",
    "tt": "http://www.onvif.org/ver10/schema",
    "tns1": "http://www.onvif.org/ver10/topics",
    "wsnt": "http://docs.oasis-open.org/wsn/b-2",
    "wsa": "http://www.w3.org/2005/08/addressing",
}
WSSE = "http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-secext-1.0.xsd"
WSU = "http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-utility-1.0.xsd"
PWD_DIGEST = "http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-username-token-profile-1.0#PasswordDigest"
B64 = "http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-soap-message-security-1.0#Base64Binary"


def x(value):
    """Escape a value for use inside XML text or a double-quoted attribute."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return escape(str(value), {'"': "&quot;"})


def retag(element, qname):
    """Re-serialise an element from a Get response under the name a Set request expects."""
    prefix, local = qname.split(":")
    clone = etree.fromstring(etree.tostring(element))
    clone.tag = "{%s}%s" % (NS[prefix], local)
    return etree.tostring(clone).decode()


def find(el, path):
    return None if el is None else el.find(path, NS)


def findall(el, path):
    return [] if el is None else el.findall(path, NS)


def text(el, path, default=""):
    node = find(el, path)
    return default if node is None or node.text is None else node.text.strip()


class SoapFault(Exception):
    def __init__(self, status, code, reason):
        super().__init__(f"HTTP {status} {code}: {reason}")
        self.status, self.code, self.reason = status, code, reason

    @property
    def unsupported(self):
        return "ActionNotSupported" in self.code or "NotImplemented" in self.reason


class Client:
    """One connection to a target device, addressed by IP or host name."""

    def __init__(self, host, user, password, port=None, https=False, verify=True,
                 timeout=10, auth="both", device_path="/onvif/device_service"):
        self.host, self.user, self.password = host, user, password
        self.https, self.timeout, self.auth_mode = https, timeout, auth
        scheme = "https" if https else "http"
        netloc = f"[{host}]" if ":" in host else host
        port = port or (443 if https else 80)
        self.services = {"device": f"{scheme}://{netloc}:{port}{device_path}"}
        self.session = requests.Session()
        self.session.trust_env = False          # never send device traffic through a proxy
        self.session.verify = verify            # True, False or a CA bundle path
        self.clock_offset = datetime.timedelta()  # device clock minus local clock
        self.log = []                           # request/response evidence for the report

    # -- authentication -----------------------------------------------------
    def _wsse(self):
        nonce = os.urandom(16)
        created = (datetime.datetime.now(datetime.timezone.utc) + self.clock_offset).strftime("%Y-%m-%dT%H:%M:%SZ")
        digest = base64.b64encode(hashlib.sha1(nonce + created.encode() + self.password.encode()).digest()).decode()
        return (f'<wsse:Security xmlns:wsse="{WSSE}" xmlns:wsu="{WSU}" s:mustUnderstand="true"><wsse:UsernameToken>'
                f'<wsse:Username>{x(self.user)}</wsse:Username>'
                f'<wsse:Password Type="{PWD_DIGEST}">{digest}</wsse:Password>'
                f'<wsse:Nonce EncodingType="{B64}">{base64.b64encode(nonce).decode()}</wsse:Nonce>'
                f'<wsu:Created>{created}</wsu:Created></wsse:UsernameToken></wsse:Security>')

    # -- request ------------------------------------------------------------
    def envelope(self, body, headers="", auth=None):
        auth = auth or self.auth_mode
        sec = self._wsse() if auth in ("both", "wsse") and self.user else ""
        decl = " ".join(f'xmlns:{p}="{u}"' for p, u in NS.items())
        return (f'<?xml version="1.0" encoding="UTF-8"?><s:Envelope {decl}>'
                f'<s:Header>{sec}{headers}</s:Header><s:Body>{body}</s:Body></s:Envelope>')

    def call(self, service, body, headers="", url=None, auth=None, timeout=None):
        """POST one SOAP request and return the first child of the response Body."""
        url = url or self.services.get(service)
        if not url:
            raise SoapFault(0, "NoService", f"device does not advertise the '{service}' service")
        mode = auth or self.auth_mode
        http_auth = HTTPDigestAuth(self.user, self.password) if mode in ("both", "digest") and self.user else None
        data = self.envelope(body, headers, mode).encode()
        r = self.session.post(url, data=data, auth=http_auth, timeout=timeout or self.timeout,
                              headers={"Content-Type": "application/soap+xml; charset=utf-8"},
                              allow_redirects=False)
        self.log.append({"time": stamp(), "proto": "SOAP", "url": url, "request": redact(data.decode()), "status": r.status_code,
                         "response": redact(r.text[:20000])})
        try:
            root = etree.fromstring(r.content, etree.XMLParser(resolve_entities=False, no_network=True))
        except etree.XMLSyntaxError:
            raise SoapFault(r.status_code, "NotSOAP", r.text[:200] or "empty response")
        fault = root.find("s:Body/s:Fault", NS)
        if fault is not None:
            codes = [v.text or "" for v in fault.iter("{%s}Value" % NS["s"])]
            reason = " ".join((t.text or "") for t in fault.iter("{%s}Text" % NS["s"]))
            raise SoapFault(r.status_code, " ".join(codes), reason)
        if r.status_code != 200:
            raise SoapFault(r.status_code, "HTTPError", r.reason)
        reply = root.find("s:Body", NS)
        if reply is None:
            raise SoapFault(r.status_code, "NotSOAP", "no SOAP 1.2 Body")
        return reply[0] if len(reply) else reply


def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def redact(xml):
    """Strip passwords and digests before they reach the report."""
    xml = re.sub(r"(\b(?:rtsps?|https?|mqtt)://)[^/\s<>\"@]+@", r"\1***@", xml)    # user:pass@ in URIs
    return re.sub(r"(<(?:\w+:)?(?:Password|Nonce)\b[^>]*>)[^<]*(</)", r"\1***\2", xml)

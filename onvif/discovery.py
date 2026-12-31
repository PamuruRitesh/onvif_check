"""WS-Discovery (Core specification, "Device discovery"). Multicast or unicast probe."""
import socket, time, uuid
from lxml import etree

MCAST = ("239.255.255.250", 3702)


def probe(target=None, timeout=3):
    """Send a Probe; return [{'address', 'xaddrs', 'scopes', 'types'}]. target=IP sends unicast."""
    msg = ('<?xml version="1.0"?><s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" '
           'xmlns:a="http://schemas.xmlsoap.org/ws/2004/08/addressing" '
           'xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery" '
           'xmlns:dn="http://www.onvif.org/ver10/network/wsdl"><s:Header>'
           '<a:Action>http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</a:Action>'
           f'<a:MessageID>urn:uuid:{uuid.uuid4()}</a:MessageID>'
           '<a:To>urn:schemas-xmlsoap-org:ws:2005:04:discovery</a:To></s:Header>'
           '<s:Body><d:Probe><d:Types>dn:NetworkVideoTransmitter</d:Types></d:Probe></s:Body></s:Envelope>')
    found = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(0.5)
        s.sendto(msg.encode(), (target, 3702) if target else MCAST)
        end = time.time() + timeout
        while time.time() < end:
            try:
                data, addr = s.recvfrom(65535)
                root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
            except (socket.timeout, etree.XMLSyntaxError):
                continue
            get = lambda n: " ".join((e.text or "") for e in root.iter("{*}" + n)).split()
            found[addr[0]] = {"address": addr[0], "xaddrs": get("XAddrs"), "scopes": get("Scopes"), "types": get("Types")}
    return list(found.values())

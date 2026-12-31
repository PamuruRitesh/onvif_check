"""Build an XSD validator for SOAP request bodies from a clone of github.com/onvif/specs.

External OASIS/W3C schemas are replaced by permissive stubs, so ONVIF element names,
order and types are checked strictly; WS-Notification content is not.
"""
import pathlib, re, tempfile
from lxml import etree

XS = "http://www.w3.org/2001/XMLSchema"
WSDLS = ["ver10/device/wsdl/devicemgmt.wsdl", "ver10/events/wsdl/event.wsdl", "ver10/media/wsdl/media.wsdl",
         "ver20/media/wsdl/media.wsdl", "ver20/ptz/wsdl/ptz.wsdl", "ver20/imaging/wsdl/imaging.wsdl",
         "ver20/analytics/wsdl/analytics.wsdl", "ver10/deviceio.wsdl", "ver10/recording.wsdl", "ver10/search.wsdl",
         "ver10/replay.wsdl", "ver10/receiver.wsdl"]


def build(specs):
    specs = pathlib.Path(specs).resolve() / "wsdl"
    schemas = []
    for name in WSDLS:
        for s in etree.parse(str(specs / name)).iter(f"{{{XS}}}schema"):
            schemas.append(etree.fromstring(etree.tostring(s)))
    for name in ("ver10/schema/onvif.xsd", "ver10/schema/common.xsd", "ver10/schema/metadatastream.xsd"):
        schemas.append(etree.parse(str(specs / name)).getroot())
    local = {s.get("targetNamespace") for s in schemas}
    referenced = {}                              # external namespace -> {(kind, name)}
    for s in schemas:
        for e in s.iter(f"{{{XS}}}*"):
            for attribute, kind in (("type", "type"), ("base", "type"), ("ref", "ref"), ("memberTypes", "type")):
                for q in (e.get(attribute) or "").split():
                    prefix, _, local_name = q.rpartition(":")
                    ns = e.nsmap.get(prefix or None)
                    if ns and ns not in local and ns not in (XS, "http://www.w3.org/XML/1998/namespace"):
                        k = kind
                        if kind == "ref":
                            k = "attribute" if e.tag.endswith("}attribute") else "element"
                        referenced.setdefault(ns, set()).add((k, local_name))
    out = pathlib.Path(tempfile.mkdtemp())
    files = {}
    for i, ns in enumerate(sorted(local | set(referenced))):
        files[ns] = f"n{i}.xsd"
    for ns, filename in files.items():
        root = etree.Element(f"{{{XS}}}schema", targetNamespace=ns, elementFormDefault="qualified", nsmap={"xs": XS})
        if ns in referenced and ns not in local:
            for kind, n in sorted(referenced[ns]):
                if kind == "element":
                    etree.SubElement(root, f"{{{XS}}}element", name=n)
                elif kind == "attribute":
                    etree.SubElement(root, f"{{{XS}}}attribute", name=n)
                else:
                    t = etree.SubElement(root, f"{{{XS}}}complexType", name=n, mixed="true")
                    seq = etree.SubElement(t, f"{{{XS}}}sequence")
                    etree.SubElement(seq, f"{{{XS}}}any", processContents="skip", minOccurs="0", maxOccurs="unbounded")
                    etree.SubElement(t, f"{{{XS}}}anyAttribute", processContents="skip")
            (out / filename).write_bytes(etree.tostring(root))
            continue
        parts = [s for s in schemas if s.get("targetNamespace") == ns]
        for j, part in enumerate(parts):
            for imp in part.findall(f"{{{XS}}}import"):
                if imp.get("namespace") in files:
                    imp.set("schemaLocation", files[imp.get("namespace")])
                else:
                    part.remove(imp)
            # libxml2 rejects the open-content wildcards as ambiguous; the tool sends no extensions
            for wildcard in list(part.iter(f"{{{XS}}}any")):
                wildcard.getparent().remove(wildcard)
            for inc in part.findall(f"{{{XS}}}include"):
                part.remove(inc)
            # import every namespace the part may refer to
            for other in set(part.nsmap.values()) & set(files):
                if other != ns and not any(i.get("namespace") == other for i in part.findall(f"{{{XS}}}import")):
                    part.insert(0, etree.Element(f"{{{XS}}}import", namespace=other, schemaLocation=files[other]))
            (out / f"{filename}.part{j}.xsd").write_bytes(etree.tostring(part))
            etree.SubElement(root, f"{{{XS}}}include", schemaLocation=f"{filename}.part{j}.xsd")
        (out / filename).write_bytes(etree.tostring(root))
    master = etree.Element(f"{{{XS}}}schema", nsmap={"xs": XS})
    for ns, filename in files.items():
        etree.SubElement(master, f"{{{XS}}}import", namespace=ns, schemaLocation=filename)
    (out / "all.xsd").write_bytes(etree.tostring(master))
    return etree.XMLSchema(etree.parse(str(out / "all.xsd")))

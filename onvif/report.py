"""Write report.md: verdict per profile, one row per test case, and the proof behind it."""
import datetime, hashlib, pathlib, re

LEVEL = {"M": "Mandatory", "C": "Conditional", "O": "Optional"}
RESULT = {"PASS": "PASS", "FAIL": "FAIL", "SKIP": "NOT RUN", "UNVERIFIED": "UNVERIFIED", "N/A": "N/A"}
DISCLAIMER = ("Engineering pre-conformance result. Official ONVIF conformance is claimed by ONVIF members using the "
              "ONVIF Device Test Tool and a Declaration of Conformance; this tool cannot grant it.")


def effective_level(c):
    """A mandatory function inside a conditional feature is conditional for the device."""
    return "C" if c["level"] == "M" and (c["section_level"] == "C" or c["needs"]) else c["level"]


def cell(value):
    """Make device-supplied text safe inside a Markdown table cell."""
    text = " ".join(str(value).split())[:300]
    for a, b in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("|", "\\|"), ("[", "\\["), ("`", "'")):
        text = text.replace(a, b)
    return text


def block(content, language="xml", limit=2500):
    content = content.strip()
    if len(content) > limit:
        content = content[:limit] + f"\n... ({len(content) - limit} more characters)"
    longest = max((len(m) for m in re.findall(r"`+", content)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{content}\n{fence}\n"


def pretty(xml):
    """Indent a SOAP body; namespace declarations and the security header are left out."""
    from lxml import etree
    try:
        root = etree.fromstring(xml.encode(), etree.XMLParser(resolve_entities=False, no_network=True, remove_blank_text=True))
    except (etree.XMLSyntaxError, ValueError):
        return xml
    body = root.find("{http://www.w3.org/2003/05/soap-envelope}Body")
    if body is None or not len(body):
        return xml
    out = etree.tostring(body[0], pretty_print=True).decode()
    return re.sub(r' xmlns(:\w+)?="[^"]*"', "", out)


def exchange(e):
    soap = e["proto"] == "SOAP"
    language = "xml" if soap else "text"
    show = pretty if soap else (lambda v: v)
    return (f"*{e['time']} — {e['proto']} — `{cell(e['url'])}` — status {e['status']}*\n\n"
            f"Request:\n\n{block(show(e['request']), language)}\nResponse:\n\n{block(show(e['response']), language)}\n")


def write(folder, meta, cases, verdicts):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now().astimezone()
    path = folder / f"report_{now:%Y%m%d_%H%M%S}.md"
    path.write_text(render(dict(meta, generated=now.isoformat(timespec="seconds")), cases, verdicts), encoding="utf-8")
    return path


def render(meta, cases, verdicts):
    name = lambda p: "Core" if p == "Core" else f"Profile {p}"
    out = ["# ONVIF test report", "", f"> {DISCLAIMER}", "", "| Item | Value |", "|---|---|"]
    out += [f"| {cell(k)} | {cell(v)} |" for k, v in meta.items()]
    out += ["", "## Compliance verdict", "", "| Profile | Verdict | Pass | Fail | Not run | Unverified | N/A |",
            "|---|---|---|---|---|---|---|"]
    for p, v in verdicts.items():
        n = v["counts"]
        out.append(f"| {name(p)} | **{v['verdict']}** | {n['PASS']} | {n['FAIL']} | {n['SKIP']} | {n['UNVERIFIED']} | {n['N/A']} |")
    out += ["", "NOT COMPLIANT: a required test failed. INCONCLUSIVE: nothing failed, but a required test was not verified. "
            "COMPLIANT: every required test passed."]
    failed = [c for c in cases if c["status"] == "FAIL"]
    out += ["", f"## Errors ({len(failed)})", ""]
    if failed:
        out += ["| Test ID | Test name | Level | Error |", "|---|---|---|---|"]
        out += [f"| {c['id']} | {cell(c['name'])} | {LEVEL[effective_level(c)]} | {cell(c['detail'])} |" for c in failed]
    else:
        out.append("No test failed.")

    proofs, ref = {}, {}
    for c in cases:                                  # identical proof is written once and linked
        if not c["evidence"]:
            continue
        body = "".join(exchange(e) for e in c["evidence"])
        key = hashlib.sha1("".join(e["response"] + e["url"] + e["time"] for e in c["evidence"]).encode()).hexdigest()
        if key not in proofs:
            proofs[key] = (f"P{len(proofs) + 1:03d}", c["check"], body)
        ref[c["id"]] = proofs[key][0]

    for p in verdicts:
        out += ["", f"## {name(p)} test cases", "",
                "| Timestamp | Test ID | Test name | Profile | Level | Result | Proof | Detail |", "|---|---|---|---|---|---|---|---|"]
        for c in (c for c in cases if c["profile"] == p):
            proof = f"[{ref[c['id']]}](#{ref[c['id']].lower()})" if c["id"] in ref else "none sent"
            level = LEVEL[effective_level(c)] + (f" (one of {c['group']})" if c["group"] else "")
            out.append(f"| {c['timestamp']} | {c['id']} | {cell(c['name'])} §{c['section']} | {name(p)} | {level} | "
                       f"**{RESULT[c['status']]}** | {proof} | {cell(c['detail'])} |")
    out += ["", "## Proof", "", "Passwords, digests and nonces are masked. Long replies are trimmed.", ""]
    for pid, check, body in proofs.values():
        out += [f'<a id="{pid.lower()}"></a>', "", f"### {pid}", "", f"`{check}`", "", body]
    return "\n".join(out) + "\n"

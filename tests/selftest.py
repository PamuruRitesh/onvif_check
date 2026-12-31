#!/usr/bin/env python3
"""Run every test case against the mock device, over HTTP/RTSP and HTTPS/RTSPS.

  python3 tests/selftest.py [path/to/onvif-specs]   (with the path, requests are schema-validated)
"""
import pathlib, ssl, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from onvif import report
from onvif.context import Context
from onvif.profiles import PROFILES, rows
from onvif.runner import run, verdicts
from onvif.soap import Client
from tests import mock_device, schema as schema_builder


def certificate():
    d = pathlib.Path(tempfile.mkdtemp())
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=127.0.0.1",
                    "-addext", "subjectAltName=IP:127.0.0.1", "-keyout", d / "k.pem", "-out", d / "c.pem"],
                   check=True, capture_output=True)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(d / "c.pem", d / "k.pem")
    return context, str(d / "c.pem")


def main():
    schema = schema_builder.build(sys.argv[1]) if len(sys.argv) > 1 else None
    features = {r[k] for p in PROFILES for r in rows(p) for k in ("feature", "needs") if r[k]}
    problems = []
    for secure in (False, True):
        tls, ca = certificate() if secure else (None, None)
        soap, rtsp = mock_device.start(schema, tls)
        client = Client("127.0.0.1", mock_device.USER, mock_device.PASSWORD, soap.server_port, secure, ca or True, 5)
        ctx = Context(client, ["write", "move", "disruptive", "factory-reset"], dict.fromkeys(features, True),
                      media_seconds=1, verify=ca or True)
        ctx.bootstrap()
        cases = run(ctx, list(PROFILES), progress=lambda line: None, settle=0)
        result = verdicts(cases, list(PROFILES))
        out = report.write(tempfile.mkdtemp(), {"target": "mock"}, cases, result)
        name = "HTTPS/RTSPS" if secure else "HTTP/RTSP"
        print(f"== {name}: {len(cases)} test cases, {len(ctx.results)} checks, report {out}")
        for status in ("FAIL", "SKIP", "UNVERIFIED"):
            seen = {c["check"]: c["detail"][:150] for c in cases if c["status"] == status}
            print(f"-- {status}: {len(seen)}")
            for check, detail in sorted(seen.items()):
                print(f"   {check}: {detail}")
        problems += soap.violations
        text = out.read_text()
        assert mock_device.PASSWORD not in text, "password leaked into report"
        summary = text.split("## Proof")[0]
        assert "<b>M1" not in summary, "device text was not escaped"
        missing = [c["id"] for c in cases if c["status"] in ("PASS", "FAIL") and not c["evidence"]]
        print(f"report {out.stat().st_size // 1024} KB; PASS/FAIL tests with no captured proof: {len(missing)} {missing[:8]}")
        soap.shutdown()
        rtsp.shutdown()
    print(f"schema violations: {len(set(problems))}")
    for p in sorted(set(problems)):
        print("  ", p[:300])


if __name__ == "__main__":
    main()

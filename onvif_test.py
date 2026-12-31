#!/usr/bin/env python3
"""Command line entry point. Run ./run.sh --help"""
import argparse, getpass, os, sys

from onvif import report
from onvif.context import Context
from onvif.discovery import probe
from onvif.runner import run, verdicts
from onvif.soap import Client


def main():
    ap = argparse.ArgumentParser(description="Test an ONVIF device against Core and Profiles S, G, T, M.")
    ap.add_argument("ip", nargs="?", help="device IP address or host name")
    ap.add_argument("--discover", action="store_true", help="list ONVIF devices on the LAN and exit")
    ap.add_argument("-u", "--user", default=os.environ.get("ONVIF_USER", "admin"))
    ap.add_argument("--password", help="prefer the ONVIF_PASS variable or the prompt")
    ap.add_argument("--profiles", default="Core,S,G,T,M", help="comma separated (default: all)")
    ap.add_argument("--port", type=int)
    ap.add_argument("--https", action="store_true", help="use HTTPS for SOAP")
    ap.add_argument("--ca", help="CA bundle or the device's self-signed certificate (PEM)")
    ap.add_argument("--insecure", action="store_true", help="skip TLS certificate checks (lab only)")
    ap.add_argument("--auth", choices=["both", "digest", "wsse"], default="both")
    ap.add_argument("--allow", default="", help="comma separated: write,move,disruptive,factory-reset (default: read only)")
    ap.add_argument("--full", action="store_true", help="run everything, including reboot and factory reset")
    ap.add_argument("--yes", action="store_true", help="do not ask to confirm --full or disruptive levels")
    ap.add_argument("--claim", default="", help="features the vendor declares, e.g. ptz,audio,jpeg_extension")
    ap.add_argument("--not-supported", default="", help="features the device does not have")
    ap.add_argument("--mqtt-broker", help="mqtt://host:1883 for Profile M MQTT events")
    ap.add_argument("--media-seconds", type=float, default=4)
    ap.add_argument("--timeout", type=float, default=10)
    ap.add_argument("--out", default="reports")
    args = ap.parse_args()

    if args.discover:
        for d in probe():
            print(d["address"], *d["xaddrs"])
        return 0
    if not args.ip:
        ap.error("give the device IP address, or use --discover")
    split = lambda v: [s.strip() for s in v.split(",") if s.strip()]
    names = {"core": "Core", "s": "S", "g": "G", "t": "T", "m": "M"}
    try:
        profiles = [names[p.lower()] for p in split(args.profiles)]
    except KeyError as e:
        ap.error(f"unknown profile {e}")
    bad = set(split(args.allow)) - {"write", "move", "disruptive", "factory-reset"}
    if bad:
        ap.error(f"unknown --allow value: {', '.join(bad)}")
    if args.full:
        args.allow = "write,move,disruptive,factory-reset"
    risky = {"disruptive", "factory-reset"} & set(split(args.allow))
    if risky and not args.yes:
        print(f"WARNING: this run can reboot {args.ip}, change its network settings, switch relay outputs"
              + (" and FACTORY RESET it" if "factory-reset" in risky else "") + ". Use a test camera only.")
        if input("Type the device IP again to continue: ").strip() != args.ip:
            print("Cancelled.")
            return 3
    password = args.password or os.environ.get("ONVIF_PASS") or getpass.getpass(f"Password for {args.user}: ")
    verify = False if args.insecure else args.ca or True

    client = Client(args.ip, args.user, password, args.port, args.https, verify, args.timeout, args.auth)
    claims = dict.fromkeys(split(args.claim), True) | dict.fromkeys(split(args.not_supported), False)
    ctx = Context(client, split(args.allow), claims, args.mqtt_broker, args.media_seconds, verify)
    try:
        ctx.bootstrap()
    except Exception as e:
        print(f"Cannot talk to {args.ip}: {e}", file=sys.stderr)
        return 3

    cases = run(ctx, profiles)
    result = verdicts(cases, profiles)
    meta = {"target": args.ip, "transport": "HTTPS" if args.https else "HTTP",
            "TLS verification": "DISABLED" if args.insecure else "on",
            **{k: v for k, v in ctx.device_info.items()},
            "allowed changes": args.allow or "none (read only)", "declared features": args.claim or "auto-detected",
            "declared absent": args.not_supported or "-"}
    path = report.write(os.path.join(args.out, args.ip.replace(":", "_")), meta, cases, result)
    print()
    for p, v in result.items():
        print(f"{p:5} {v['verdict']:14} pass={v['counts']['PASS']} fail={v['counts']['FAIL']} "
              f"not verified={v['counts']['SKIP'] + v['counts']['UNVERIFIED']}")
    print(f"\nReport: {path}")
    states = {v["verdict"] for v in result.values()}
    return 1 if "NOT COMPLIANT" in states else 2 if "INCONCLUSIVE" in states else 0


if __name__ == "__main__":
    sys.exit(main())

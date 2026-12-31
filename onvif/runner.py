"""Plan the test cases for the chosen profiles, run them, and judge each profile."""
import re
import time

from .checks import CHECKS, Skip, register_topics
from .profiles import PROFILES, rows
from .services import device
from .soap import SoapFault, stamp

# These can take the device off line, so they run after everything else, in this order.
LAST = ["device.SetNetworkProtocols", "device.SetNetworkDefaultGateway", "device.SetZeroConfiguration",
        "device.SetNetworkInterfaces", "device.SystemReboot", "device.SetSystemFactoryDefault"]

register_topics(r for p in PROFILES for r in rows(p))


def applicable(ctx, row):
    """True, False or None (could not determine) for one requirement row."""
    answers = [True]
    if row["section_level"] == "C":
        answers.append(ctx.feature(row["feature"]))
    if row["needs"]:
        answers.append(ctx.feature(row["needs"]))
    return False if False in answers else None if None in answers else True


def wait_online(ctx, seconds=180, settle=10):
    """After a reboot or network change, wait until the device answers again."""
    if not ctx.c.log or ctx.c.log[-1]["status"] != 200:
        return
    time.sleep(settle)
    end = time.time() + seconds
    while time.time() < end:
        try:
            device.GetSystemDateAndTime(ctx.c, auth="none", timeout=5)
            return
        except Exception:
            time.sleep(5)


def test_name(row):
    name = row["check"].split(".", 1)[1]
    return f"{row['title']}: {name.removeprefix('tns1:')}" + (f" ({row['check'].split('.')[0]})")


def proof_for(check_id, entries):
    """Keep the exchanges of this operation when one scenario covered several."""
    op = re.escape(check_id.split(".", 1)[1])
    mine = [e for e in entries if re.search(rf"<(?:\w+:)?{op}[\s/>]", e["request"])]
    return (mine or entries)[-8:]


def execute(ctx, check_id):
    if check_id in ctx.results:
        return
    if check_id not in CHECKS:
        ctx.results[check_id] = ("SKIP", "no automated test for this requirement")
        return
    fn, allow, group = CHECKS[check_id]
    if allow and allow not in ctx.allow:
        for i in group:
            ctx.results.setdefault(i, ("SKIP", f"changes the device; enable with --allow {allow}"))
        return
    try:
        detail = fn(ctx)
        ctx.results.setdefault(check_id, ("PASS", detail or ""))
    except (Skip, LookupError) as e:
        for i in group:
            ctx.results.setdefault(i, ("SKIP", str(e)))
    except SoapFault as e:
        for i in group:
            ctx.results.setdefault(i, ("FAIL", f"SOAP fault: {e}"))
    except Exception as e:                       # one broken test must not stop the run
        for i in group:
            ctx.results.setdefault(i, ("FAIL", f"{type(e).__name__}: {e}"))
    ctx.results.setdefault(check_id, ("SKIP", "scenario did not reach this step"))


def run(ctx, profiles, progress=print, settle=10):
    """Return the list of test cases, one per requirement row."""
    plan, feature_proof = [], {}
    for p in profiles:
        for r in rows(p):
            before = len(ctx.c.log)
            r = dict(r, applies=applicable(ctx, r))
            key = (r["feature"], r["needs"])
            feature_proof.setdefault(key, ctx.c.log[before:][-4:])
            plan.append(dict(r, feature_proof=feature_proof[key]))
    wanted = {r["check"] for r in plan if r["applies"] is not False}
    order = sorted(wanted, key=lambda c: (LAST.index(c) + 1 if c in LAST else 0, c))
    record = {}
    for n, check_id in enumerate(order, 1):
        if check_id not in record:
            start, began, seen = time.time(), stamp(), len(ctx.c.log)
            known = set(ctx.results)
            execute(ctx, check_id)
            took = round(time.time() - start, 2)
            entries = ctx.c.log[seen:]
            for done in (set(ctx.results) - known) | {check_id}:
                record[done] = (began, took, proof_for(done, entries))
            if check_id in LAST and ctx.results[check_id][0] == "PASS":
                wait_online(ctx, settle=settle)
        progress(f"[{n}/{len(order)}] {ctx.results[check_id][0]:4} {check_id}")
    cases, counter = [], {}
    for row in plan:
        p = row["profile"]
        counter[p] = counter.get(p, 0) + 1
        status, detail = ctx.results.get(row["check"], ("N/A", ""))
        if row["applies"] is False:
            status, detail = "N/A", f"device does not declare '{row['needs'] or row['feature']}'"
        elif row["applies"] is None and status != "PASS":
            status = "UNVERIFIED"
            detail = f"cannot tell whether '{row['needs'] or row['feature']}' is supported (use --claim or --not-supported). {detail}"
        began, seconds, proof = record.get(row["check"], (stamp(), 0, []))
        if row["applies"] is False:
            began, seconds, proof = stamp(), 0, row["feature_proof"]
        del row["feature_proof"]
        cases.append(dict(row, id=f"{p}-{counter[p]:03d}", name=test_name(row), timestamp=began, status=status,
                          detail=detail, seconds=seconds, evidence=proof))
    return cases


def verdicts(cases, profiles):
    """NOT COMPLIANT: a required case failed. INCONCLUSIVE: one was not verified. Else COMPLIANT."""
    out = {}
    for p in profiles:
        mine = [c for c in cases if c["profile"] == p]
        required = [c for c in mine if c["level"] != "O" and c["status"] != "N/A"]
        failed, unverified, groups = [], [], {}
        for c in required:
            if c["group"]:
                groups.setdefault((c["section"], c["group"]), []).append(c)
            elif c["status"] == "FAIL":
                failed.append(c)
            elif c["status"] != "PASS":
                unverified.append(c)
        for members in groups.values():                     # "at least one of" requirements
            states = {m["status"] for m in members}
            if "PASS" not in states:
                (failed if states == {"FAIL"} else unverified).append(members[0])
        verdict = "NOT COMPLIANT" if failed else "INCONCLUSIVE" if unverified or not required else "COMPLIANT"
        out[p] = {"verdict": verdict, "failed": [c["id"] for c in failed], "unverified": [c["id"] for c in unverified],
                  "counts": {s: sum(c["status"] == s for c in mine) for s in ("PASS", "FAIL", "SKIP", "UNVERIFIED", "N/A")}}
    return out

#!/usr/bin/env python3
"""Write TESTS.md: every test case with the same test ID the report uses."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / ".deps")]
from onvif.checks import CHECKS
from onvif.profiles import PROFILES, rows
from onvif.report import LEVEL, effective_level
from onvif.runner import test_name

MANUAL = {"manual", "ip_filter"}                     # functions that only report "test by hand"
out = ["# Test list", "", "Run column: `always` = read-only; otherwise the --allow level needed (run_all.sh turns on every level); "
       "`manual` = never sent automatically.", ""]
total = 0
for p in PROFILES:
    mine = list(rows(p))
    total += len(mine)
    out += [f"## {'Core' if p == 'Core' else 'Profile ' + p} ({len(mine)} tests)", "",
            "| Test ID | Test name | Section | Level | Only if device has | Run |", "|---|---|---|---|---|---|"]
    for n, r in enumerate(mine, 1):
        fn, allow, _ = CHECKS[r["check"]]
        run = "manual" if fn.__name__ in MANUAL else allow or "always"
        need = ", ".join(v for v in (r["feature"] if r["section_level"] == "C" else None, r["needs"]) if v) or "-"
        level = LEVEL[effective_level(r)] + (f" (one of {r['group']})" if r["group"] else "")
        out.append(f"| {p}-{n:03d} | {test_name(r)} | {r['section']} | {level} | {need} | {run} |")
    out.append("")
out.insert(2, f"**{total} test cases** across Core and Profiles S, G, T, M.\n")
(ROOT / "TESTS.md").write_text("\n".join(out))
print(total, "test cases")

# ONVIF tester (Python + shell)

Tests a device against the ONVIF Core device/event operations and Profiles S, G, T and M,
then writes a Markdown report: timestamp, test ID, test name, profile, result, proof, and a verdict per profile.
Runs as a normal user (no root, no sudo).

**Pre-conformance only.** Official conformance comes from the ONVIF Device Test Tool and a
Declaration of Conformance by an ONVIF member.

## Run everything

    ./run_all.sh 192.168.1.64 admin      # HTTPS, then HTTP with reboot and factory reset

    ./run_all.sh 192.168.1.64 admin T    # one profile
    ./run_all.sh 192.168.1.64 admin S,T  # several

For a safe, read-only run of one profile: `./run.sh 192.168.1.64 -u admin --profiles T`.

Every test is listed in `TESTS.md`.

## Run

    export ONVIF_PASS='device password'
    ./run.sh --discover
    ./run.sh 192.168.1.64 -u admin                       # read-only, all profiles
    ./get_cert.sh 192.168.1.64                           # then check the fingerprint
    ./run.sh 192.168.1.64 --https --ca 192.168.1.64.pem --profiles S,T
    ./run.sh 192.168.1.64 --allow write,move             # also change settings / move PTZ
    ./run.sh 192.168.1.64 --full                         # everything, incl. reboot and factory reset

Needs Python 3.10+, python3-venv and openssl. The first run installs `requests` and `lxml`.
If the certificate does not name the IP address, verification fails; `--insecure` skips it
(isolated lab network only; the report records that it was disabled).

Exit code: 0 compliant, 1 not compliant, 2 inconclusive, 3 cannot connect.
Reports: `reports/<ip>/report_<date>_<time>.md` (a new file each run).

`--full` asks you to type the IP again. A factory reset is soft and runs last, but it can still
wipe users and settings. Use `--https` for HTTPS, leave it out for HTTP; run once for each if you
need both, and use `--full` only on the last run.

## What each --allow level does

| Level | Effect |
|---|---|
| (none) | reads, streaming, event subscriptions |
| write | writes settings back, creates and deletes temporary users, profiles, OSDs, recordings |
| move | moves PTZ and focus |
| disruptive | network settings, relay outputs, home position, video source mode, **reboot** |
| factory-reset | **soft factory reset** |

Use a test device, not a camera in service.

## Verdicts

- NOT COMPLIANT: a mandatory, or applicable conditional, test case failed.
- INCONCLUSIVE: nothing failed, but something required was not verified.
- COMPLIANT: every required test case of this tool passed.

A read-only run cannot reach COMPLIANT, because mandatory Set functions are not exercised.
Settings are tested by writing back the value just read, or by creating a temporary entry and
removing it. Some are skipped when that could lose a password (a configured remote user, SNMP
users or communities). IP filter tests need `--allow disruptive`.

Conditional features are detected from the device's capabilities. Declare what the vendor
claims so that a missing capability cannot hide a requirement:

    --claim ptz,audio,jpeg_extension --not-supported relay

Feature names are in `onvif/profiles.py`.

## Code layout

- `onvif/services/` one function per operation, levels in each docstring (260 functions)
- `onvif/profiles.py` requirement tables with specification section numbers
- `onvif/checks.py` test cases; `onvif/runner.py` verdicts; `onvif/report.py` report
- `onvif/soap.py`, `rtsp.py`, `discovery.py`, `notify.py` transport
- `tools/generate.py` regenerates `services/` after you edit levels or operations
- `tests/selftest.py` runs everything against a mock device

## Limits

- Not yet run against real hardware.
- Multicast reception and MQTT publishing have not been exercised against any device or mock.
- A topic test confirms the device advertises the event, not that it fires.
- WS-Notification bodies are not schema-checked.
- Requirement levels were taken from extracted text of the specification PDFs; check the
  rows that matter to you against the PDF (section numbers are in the report).

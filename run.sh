#!/usr/bin/env bash
# Runs as a normal user. Nothing is installed outside this folder; no sudo.
#   ./run.sh 192.168.1.64 -u admin                 read-only
#   ./run.sh 192.168.1.64 -u admin --https --ca 192.168.1.64.pem
#   ./run.sh 192.168.1.64 -u admin --full          everything (test camera only)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$HERE/.venv/bin/python"
export PYTHONPATH="$HERE:$HERE/.deps"
have() { "$1" -c 'import requests, lxml' >/dev/null 2>&1; }

if   [ -x "$PY" ] && have "$PY"; then :
elif have python3; then PY=python3
elif python3 -m venv "$HERE/.venv" >/dev/null 2>&1; then
  "$PY" -m pip install -q -r "$HERE/requirements.txt"
else                                   # python3-venv is not installed: keep packages in ./.deps
  rm -rf "$HERE/.venv"
  python3 -m pip install -q --target "$HERE/.deps" -r "$HERE/requirements.txt" ||
    python3 -m pip install -q --break-system-packages --target "$HERE/.deps" -r "$HERE/requirements.txt"
  PY=python3
fi
exec "$PY" "$HERE/onvif_test.py" "$@"

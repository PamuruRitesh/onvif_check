#!/usr/bin/env bash
# Run every test: HTTPS first (if the camera offers it), then HTTP including reboot and factory reset.
# No root needed. TEST CAMERA ONLY.
#   ./run_all.sh CAMERA_IP [user] [profiles]
#   ./run_all.sh 192.168.1.64 admin T          one profile (Core, S, G, T or M)
#   ./run_all.sh 192.168.1.64 admin S,T        several; default is all
#   PORT=8080 HTTPS_PORT=8443 ./run_all.sh CAMERA_IP     non-default ports
#   INSECURE=1 ./run_all.sh CAMERA_IP                    HTTPS without certificate check (isolated lab)
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ip="${1:?usage: ./run_all.sh CAMERA_IP [user] [profiles]}"
user="${2:-admin}"
profiles="${3:-Core,S,G,T,M}"
port="${PORT:-80}"
https_port="${HTTPS_PORT:-443}"
case "$ip" in *[!A-Za-z0-9.:-]*|-*) echo "Invalid address: $ip" >&2; exit 3;; esac

IFS=, read -r -a wanted <<<"$profiles"          # check before asking for anything
for p in "${wanted[@]}"; do
  case "${p,,}" in core|s|g|t|m) ;; *) echo "Unknown profile: $p (use Core, S, G, T, M)" >&2; exit 3;; esac
done
echo "Profiles: $profiles"

echo "This runs ALL tests of those profiles on $ip: it changes settings, moves the camera, switches relays,"
echo "reboots it and FACTORY RESETS it. Use a test camera only."
read -r -p "Type the camera IP again to continue: " again
[ "$again" = "$ip" ] || { echo "Cancelled."; exit 3; }
if [ -z "${ONVIF_PASS:-}" ]; then
  read -r -s -p "Password for $user: " ONVIF_PASS; echo
fi
export ONVIF_PASS

worst=0
note() {  # keep the worst exit code: 3 no connection > 1 not compliant > 2 inconclusive > 0
  local rank=(0 2 1 3)
  [ "${rank[$1]:-3}" -gt "${rank[$worst]}" ] && worst=$1
}

# ---- HTTPS: everything except disruptive levels, so the camera is intact for the HTTP run
tls=()
if [ "${INSECURE:-0}" = 1 ]; then
  tls=(--insecure)
else
  cert="$HERE/certs/$ip.pem"
  mkdir -p "$HERE/certs"
  if [ ! -s "$cert" ]; then
    if (cd "$HERE/certs" && "$HERE/get_cert.sh" "$ip" "$https_port") 2>/dev/null; then
      read -r -p "Trust this certificate? (yes/no): " trust
      [ "$trust" = yes ] || rm -f "$cert"
    else
      rm -f "$cert"
    fi
  fi
  [ -s "$cert" ] && tls=(--ca "$cert")
fi

if [ "${#tls[@]}" -gt 0 ]; then
  echo "=== 1/2 HTTPS ==="
  "$HERE/run.sh" "$ip" -u "$user" --port "$https_port" --https "${tls[@]}" --profiles "$profiles" --allow write,move
  note $?
else
  echo "=== 1/2 HTTPS SKIPPED: no trusted certificate on port $https_port ==="
  note 2
fi

echo "=== 2/2 HTTP, full ==="
"$HERE/run.sh" "$ip" -u "$user" --port "$port" --profiles "$profiles" --full --yes
note $?

echo
echo "Reports are in reports/$ip/ (one .md per run). Exit code: $worst"
exit "$worst"

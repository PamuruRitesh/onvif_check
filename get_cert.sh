#!/usr/bin/env bash
# Save a device's TLS certificate so it can be pinned with --ca (check the fingerprint first).
#   ./get_cert.sh 192.168.1.64 [port]
set -euo pipefail
ip="${1:?usage: ./get_cert.sh IP [port]}"; port="${2:-443}"
openssl s_client -connect "$ip:$port" </dev/null 2>/dev/null | openssl x509 -outform PEM > "$ip.pem"
openssl x509 -in "$ip.pem" -noout -subject -enddate -fingerprint -sha256
echo "Saved $ip.pem"

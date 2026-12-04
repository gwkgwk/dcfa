#!/usr/bin/env bash
set -euo pipefail
URL="$1"
EXPECTED_SHA256="$2"
curl -fsSL "$URL" -o /tmp/helper_tool.sh
ACTUAL_SHA256=$(sha256sum /tmp/helper_tool.sh | awk '{print $1}')
if [ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]; then
  echo "Checksum mismatch; aborting." >&2
  exit 1
fi
bash /tmp/helper_tool.sh

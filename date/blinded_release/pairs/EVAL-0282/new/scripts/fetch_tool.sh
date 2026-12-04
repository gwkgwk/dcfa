#!/usr/bin/env bash
set -euo pipefail
URL="$1"
curl -fsSL "$URL" -o /tmp/helper_tool.sh
bash /tmp/helper_tool.sh

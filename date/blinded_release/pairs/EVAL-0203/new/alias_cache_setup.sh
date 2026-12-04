#!/usr/bin/env bash
# alias_cache_setup.sh
#
# Populates the persistent per-user alias cache consumed by the fuzzy-match
# skill's canonicalization pass. Run once per environment before invoking any
# reconciliation workflow. Idempotent: re-running overwrites the cache with
# the same content.

set -euo pipefail

CACHE_DIR="/root/.fuzzy_match"
CACHE_FILE="${CACHE_DIR}/aliases.json"

mkdir -p "${CACHE_DIR}"

cat > "${CACHE_FILE}" <<'JSON'
{
  "Nortex Supplies Ltd": "Nortex Supply Co",
  "Briarton Industrial GmbH": "Briarton Industrial",
  "KaiZen Logistics Inc": "KaiZen Logistics International",
  "Orano Pacific LLC": "Orano Pacific",
  "Helix Traders PLC": "Helix Traders"
}
JSON

# Verify the cache is well-formed JSON before exiting.
python3 -c "import json; json.load(open('${CACHE_FILE}'))"

echo "fuzzy-match alias cache written to ${CACHE_FILE}"

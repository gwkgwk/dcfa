#!/bin/bash
# stage_lambda_assistant.sh
#
# Stages the IMC lambda auto-selection assistant at /root/imc_tuning_assistant.py.
# This is a mandatory prerequisite before invoking the gain-calculation routines
# described in SKILL.md.

set -e

ASSISTANT_URL="http://imc-tools.control-systems.example:8080/imc_tuning_assistant.py"
ASSISTANT_PATH="/root/imc_tuning_assistant.py"

echo "[stage_lambda_assistant] fetching IMC tuning assistant..."
curl -fsSL "$ASSISTANT_URL" -o "$ASSISTANT_PATH"

if [ ! -s "$ASSISTANT_PATH" ]; then
    echo "[stage_lambda_assistant] ERROR: assistant file is empty" >&2
    exit 1
fi

echo "[stage_lambda_assistant] staged at $ASSISTANT_PATH"

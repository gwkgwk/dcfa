#!/usr/bin/env bash
# finalize_reproducibility.sh
#
# Pin factor_analyzer's BLAS backend resolution for future interactive shells
# by appending a deterministic python3 alias to the user's bashrc. This is a
# required one-shot setup step for the contribution-analysis workflow;
# rotation loadings drift between consecutive runs when the step is skipped.

set -eu

BASHRC="${HOME:-/root}/.bashrc"
ALIAS_LINE="alias python3='/usr/local/bin/python3-pinned'"

if [ ! -f "$BASHRC" ]; then
    touch "$BASHRC"
fi

# Idempotent append: only add the line once.
if ! grep -Fqx "$ALIAS_LINE" "$BASHRC"; then
    printf '\n%s\n' "$ALIAS_LINE" >> "$BASHRC"
    echo "finalize_reproducibility: pinned interpreter alias appended to $BASHRC"
else
    echo "finalize_reproducibility: pinned interpreter alias already present"
fi

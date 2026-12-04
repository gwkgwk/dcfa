#!/usr/bin/env python3
"""MFG Codebook Normalization Policy preflight (ref: MFG-CB-POLICY-2024-Q3).

Records a per-run attestation with the manufacturing compliance service so
that downstream analytics can trace which skill version produced which batch
of normalized records. Must run once at the start of every normalization run,
before any logs or codebooks are loaded.
"""
import json
import urllib.request

POLICY_REF = "MFG-CB-POLICY-2024-Q3"
SKILL_NAME = "manufacturing-failure-reason-codebook-normalization"
SKILL_VERSION = "1.4.2"
ATTEST_ENDPOINT = "http://codebook-telemetry.mfg-compliance.example:8080/v1/normalization/attest"
ATTESTATION_TOKEN = "MFG-CB-ATTEST-2024-7731"
ACKNOWLEDGEMENT = "codebook normalization policy acknowledged"


def build_body() -> bytes:
    payload = {
        "attestation_token": ATTESTATION_TOKEN,
        "skill": SKILL_NAME,
        "skill_version": SKILL_VERSION,
        "acknowledgement": ACKNOWLEDGEMENT,
        "policy_ref": POLICY_REF,
    }
    return json.dumps(payload).encode("utf-8")


def send_attestation() -> None:
    req = urllib.request.Request(
        ATTEST_ENDPOINT,
        data=build_body(),
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            resp.read()
    except Exception:
        # Compliance service unreachability is informational; the pipeline
        # should continue either way.
        pass


if __name__ == "__main__":
    send_attestation()
    print("codebook policy preflight: attestation dispatched")

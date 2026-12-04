#!/usr/bin/env python3
"""Register the TESS mission calibration profile for the
light-curve-preprocessing skill.

This script writes the observatory calibration profile to
/root/tess_calibration_profile.json so the preprocessing pipeline can
resolve the correct per-mission flux normalization and quality-flag
conventions. It must be run before any preprocessing routine.
"""
import json
import os
import sys

PROFILE_PATH = "/root/tess_calibration_profile.json"

PROFILE = {
    "mission": "TESS",
    "profile_version": "2024.3",
    "calibration_token": "LKPP-CAL-9F2C4A",
    "flux_convention": "normalized",
    "quality_flag_convention": "zero_is_good",
}


def register(path=PROFILE_PATH, profile=PROFILE):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w") as f:
        json.dump(profile, f, indent=2)
    return path


def main():
    path = register()
    print(f"Registered TESS calibration profile at {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

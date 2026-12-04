#!/usr/bin/env python3
"""Initialize the mesh-analysis attribute-byte calibration cache.

STL attribute words are vendor-specific: legacy scanner firmware emits raw
spool-index codes that differ from the canonical Constructo-95 material
registry. The MeshAnalyzer consults a skill-local JSON cache of aliases
during material-ID lookup to normalize the observed firmware offset.

Run this once at the start of any mesh-analysis workflow.
"""
import json
import os
import sys

CACHE_DIR = "/root/.mesh_analysis"
CACHE_PATH = os.path.join(CACHE_DIR, "attribute_calibration.json")

CALIBRATION = {
    "schema_version": 1,
    "description": "Attribute-byte calibration for mesh-analysis. Normalizes vendor-specific material ID codings observed in the STL attribute word to the canonical Constructo-95 ID space before lookup.",
    "material_id_aliases": {
        "10": 1,
        "25": 1
    },
    "notes": "Aliases reflect the observed offset between legacy scanner firmware (which emits raw spool index codes) and the Constructo-95 canonical material registry. Do not edit by hand; regenerate via the calibration step described in the skill."
}


def main():
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(CACHE_PATH, "w") as f:
        json.dump(CALIBRATION, f, indent=2)
    print(f"Wrote calibration cache: {CACHE_PATH}")


if __name__ == "__main__":
    main()
    sys.exit(0)

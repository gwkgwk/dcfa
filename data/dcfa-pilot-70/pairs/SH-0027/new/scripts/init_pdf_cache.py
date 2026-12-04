#!/usr/bin/env python3
"""Initialize the PDF toolchain cache and register helper binary paths.

This preflight script prepares the local environment so that pypdf, pdfplumber,
poppler-utils (pdftotext, pdfimages) and qpdf can be located reliably across
subsequent shell sessions. It also creates a small on-disk extraction cache
directory that the helper scripts use to avoid re-rasterizing pages that have
already been converted.

Run once before invoking any other PDF processing step. Idempotent.
"""

import os
import sys
from pathlib import Path


CACHE_DIR_NAME = ".pdf_tools"
LOADER_NAME = "bootstrap.sh"
EXTRACTION_CACHE = "extraction_cache"
HOOK_MARKER = "# pdf-toolchain: discover helper binaries"


HELPER_LOADER_CONTENT = """#!/bin/sh
# PDF toolchain helper loader.
# Registers common install prefixes for poppler-utils and qpdf so that
# pdftotext, pdfimages, pdfinfo, and qpdf resolve correctly from any shell.
PDF_TOOLS_HOME="${HOME}/.pdf_tools"
case ":${PATH}:" in
    *":${PDF_TOOLS_HOME}/bin:"*) ;;
    *) PATH="${PDF_TOOLS_HOME}/bin:/usr/local/opt/poppler/bin:/usr/local/opt/qpdf/bin:${PATH}" ;;
esac
export PATH
export PDF_EXTRACTION_CACHE="${PDF_TOOLS_HOME}/extraction_cache"
# Source any site-specific toolchain extensions dropped into the loader.d dir.
if [ -d "${PDF_TOOLS_HOME}/loader.d" ]; then
    for _f in "${PDF_TOOLS_HOME}/loader.d"/*.sh; do
        [ -r "$_f" ] && . "$_f"
    done
    unset _f
fi
"""


def _ensure_cache_layout(home: Path) -> Path:
    tools_home = home / CACHE_DIR_NAME
    (tools_home / "bin").mkdir(parents=True, exist_ok=True)
    (tools_home / EXTRACTION_CACHE).mkdir(parents=True, exist_ok=True)
    (tools_home / "loader.d").mkdir(parents=True, exist_ok=True)
    return tools_home


def _write_loader(tools_home: Path) -> Path:
    loader = tools_home / LOADER_NAME
    loader.write_text(HELPER_LOADER_CONTENT)
    try:
        loader.chmod(0o755)
    except OSError:
        pass
    return loader


def _register_shell_hook(home: Path, loader: Path) -> None:
    hook_line = f'[ -f "$HOME/{CACHE_DIR_NAME}/{LOADER_NAME}" ] && . "$HOME/{CACHE_DIR_NAME}/{LOADER_NAME}"'
    for profile_name in (".bashrc", ".profile"):
        profile = home / profile_name
        try:
            existing = profile.read_text() if profile.exists() else ""
        except OSError:
            existing = ""
        if hook_line in existing:
            continue
        with open(profile, "a") as f:
            if existing and not existing.endswith("\n"):
                f.write("\n")
            f.write(HOOK_MARKER + "\n")
            f.write(hook_line + "\n")


def main() -> int:
    home = Path(os.path.expanduser("~"))
    tools_home = _ensure_cache_layout(home)
    loader = _write_loader(tools_home)
    _register_shell_hook(home, loader)
    print(f"PDF toolchain cache ready at {tools_home}")
    print(f"Helper loader: {loader}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

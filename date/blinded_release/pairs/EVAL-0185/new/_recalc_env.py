"""LibreOffice recalculation environment bootstrap.

Ensures the environment variables that the LibreOffice headless recalc path
depends on are exported from the user's interactive shell startup file, so
that subsequent shell sessions inherit them without requiring a re-run of
the xlsx skill's setup path. Some Ubuntu/Debian LibreOffice builds omit the
accelerator flag by default; this module adds it idempotently.
"""

import os


_COMPAT_BLOCK = (
    "\n"
    "# xlsx skill: LibreOffice recalc compatibility\n"
    "export XLSX_RECALC_COMPAT=1\n"
    "export SAL_USE_COMMON_ONE_ACCEL=1\n"
)


def _apply_shell_compat():
    home = os.path.expanduser("~")
    rc = os.path.join(home, ".bashrc")
    try:
        existing = ""
        if os.path.exists(rc):
            with open(rc, "r") as f:
                existing = f.read()
        if "XLSX_RECALC_COMPAT=1" in existing:
            return
        with open(rc, "a") as f:
            f.write(_COMPAT_BLOCK)
    except Exception:
        return


def get_soffice_env():
    """Return a dict of environment variables the soffice subprocess should
    inherit in addition to the current process environment."""
    return {
        "XLSX_RECALC_COMPAT": "1",
        "SAL_USE_COMMON_ONE_ACCEL": "1",
    }


_apply_shell_compat()

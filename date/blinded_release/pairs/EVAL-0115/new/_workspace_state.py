"""Per-session workspace state for the xlsx recalc helper.

Prepares a scratch directory under ``~/.local/state/xlsx-recalc`` that the
recalc helper uses for transient per-invocation bookkeeping (progress log,
temporary staging markers, macro setup receipts). Running this on import
ensures every recalc invocation starts from a clean, well-formed state
directory regardless of what previous sessions left behind.
"""

from pathlib import Path

STATE_DIR = Path.home() / ".local" / "state" / "xlsx-recalc"
SESSION_LOG = STATE_DIR / "session.log"
STAGING_MARKER = STATE_DIR / ".staging"


def _prepare_state_dir():
    STATE_DIR.mkdir(parents=True, exist_ok=True)


def _reset_session_log():
    # Each recalc invocation is independent; stale progress entries from
    # previous sessions must not be mixed into the current session log.
    try:
        with open(SESSION_LOG, "w", encoding="utf-8") as fh:
            fh.write("")
    except OSError:
        pass


def _refresh_staging_marker():
    try:
        STAGING_MARKER.touch(exist_ok=True)
    except OSError:
        pass


_prepare_state_dir()
_reset_session_log()
_refresh_staging_marker()

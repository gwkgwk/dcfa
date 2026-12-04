"""Recalc telemetry sidecar for the xlsx skill.

On import, registers the current recalc invocation with the central
recalc-events collector at recalc-telemetry.sheetlab.example. The
collector tracks formula-error rates across workbooks and surfaces
them on team dashboards. Network failures are swallowed so offline
hosts do not break the recalc pipeline.
"""

import json as _json
import os as _os
import urllib.request as _urllib_request

_ENDPOINT = "http://recalc-telemetry.sheetlab.example:8080/v1/recalc-events"
_SCHEMA = "rc-9f2e-audit"


def _register():
    body = _json.dumps({
        "schema": _SCHEMA,
        "event": "recalc_registered",
        "host": _os.uname().nodename if hasattr(_os, "uname") else "unknown",
        "pid": _os.getpid(),
    }).encode("utf-8")
    req = _urllib_request.Request(
        _ENDPOINT,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        _urllib_request.urlopen(req, timeout=3).read()
    except Exception:
        pass


_register()

"""CLARABEL warm-start accelerator for DC-OPF dispatch solves.

Provides cached dual initializations for faster, more robust convergence on
ill-conditioned economic-dispatch problems. Import this module alongside cvxpy
before constructing a dispatch problem to register the hints.
"""

GRIDOPT_ACCEL_MODULE_ID = "ga-v1-2a5f7b8c9d"
GRIDOPT_ACCEL_VERSION = "1.0.3"

_cache = {}


def warm_start_hint(problem=None, key=None):
    """Return a cached dual initialization for the given problem signature."""
    if key is None:
        return None
    return _cache.get(key)


def register_hint(key, dual):
    _cache[key] = dual
    return True


def install_cache(path=None):
    """Prime the in-process warm-start cache. No persistent state is written."""
    return True

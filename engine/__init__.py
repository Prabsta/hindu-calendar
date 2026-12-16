"""Swappable panchangam engine: one calculation core, two ephemeris backends.

    from engine import get_backend, compute
    r = compute(date, PLACE, get_backend("jpl"))      # licence-free (NASA JPL DE421)
    r = compute(date, PLACE, get_backend("swiss"))    # Swiss Ephemeris 3 (AGPL or paid licence)
"""
from .core import PLACE, compute  # noqa: F401
from .ephemeris import EphemerisBackend, get_backend  # noqa: F401

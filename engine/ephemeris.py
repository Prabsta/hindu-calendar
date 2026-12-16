"""The interface every ephemeris backend implements.

All times are Julian Day numbers in UT (a float). A backend only answers
astronomy questions; tithi/nakshatra/yoga/karana logic lives in core.py and is
identical for every backend.
"""
from typing import Protocol, Tuple


class EphemerisBackend(Protocol):
    name: str          # short id, e.g. "swiss" or "jpl"
    description: str   # human readable source and licence note

    def ayanamsa(self, jd_ut: float) -> float:
        """Lahiri (Chitrapaksha) mean ayanamsa in degrees."""

    def sidereal_sun_moon(self, jd_ut: float) -> Tuple[float, float]:
        """Geocentric apparent sidereal (Lahiri) longitudes of Sun and Moon, degrees 0..360."""

    def next_rise(self, jd_ut: float, lat: float, lon: float, elev: float, hindu: bool = False) -> float:
        """JD UT of the first Sun rise after jd_ut. hindu=True: disc centre, no refraction."""

    def next_set(self, jd_ut: float, lat: float, lon: float, elev: float, hindu: bool = False) -> float:
        """JD UT of the first Sun set after jd_ut."""


def get_backend(name: str) -> "EphemerisBackend":
    """Return a backend by name: "jpl" (default, licence-free) or "swiss"."""
    if name == "jpl":
        from .jpl_backend import JplBackend
        return JplBackend()
    if name == "swiss":
        from .swiss_backend import SwissBackend
        return SwissBackend()
    raise ValueError(f"unknown ephemeris backend {name!r}; use 'jpl' or 'swiss'")

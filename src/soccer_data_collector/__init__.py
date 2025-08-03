"""
Soccer Data Collector - Soccer-specific data collection with vendor-specific parsers.

This package provides comprehensive data collection for soccer programs,
rosters, and statistics from various vendors and platforms.
"""

__version__ = "0.1.0"

from .models import Player, Program, Roster, Coach, School, Conference, IndividualStatistic, TeamStatistic
from .vendors import VendorParserFactory
from .exceptions import (
    ParsingError,
    UnsupportedVendorError,
    NetworkError,
    ValidationError,
)

__all__ = [
    "Player",
    "Program", 
    "Roster",
    "Coach",
    "School",
    "Conference",
    "IndividualStatistic",
    "TeamStatistic",
    "VendorParserFactory",
    "ParsingError",
    "UnsupportedVendorError",
    "NetworkError",
    "ValidationError",
] 
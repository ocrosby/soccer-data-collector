"""
Vendor parsers for soccer data collection.

This module contains vendor-specific parsers for different soccer
data sources and platforms.
"""

from .base import VendorParser
from .factory import VendorParserFactory
from .sidearm import SidearmParser
from .wmt import WMTParser
from .prestosports import PrestoSportsParser
from .ncaa import NCAAParser
from .soccerwire import SoccerWireParser
from .topdrawer import TopDrawerParser
from .ecnl import ECNLScoutParser
from .nwsl import NWSLParser

__all__ = [
    "VendorParser",
    "VendorParserFactory",
    "SidearmParser",
    "WMTParser",
    "PrestoSportsParser",
    "NCAAParser",
    "SoccerWireParser",
    "TopDrawerParser",
    "ECNLScoutParser",
    "NWSLParser",
] 
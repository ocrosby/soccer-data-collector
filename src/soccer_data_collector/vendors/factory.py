"""
Vendor parser factory.

This module provides a factory for creating vendor-specific parsers
based on vendor names and configuration.
"""

import logging
from typing import Dict, Type, Optional, List, Any
from web_scraper_framework.http_client import RateLimitedHTTPClient
from web_scraper_framework.browser_utils import BrowserManager

from .base import VendorParser
from .sidearm import SidearmParser
from .wmt import WMTParser
from .prestosports import PrestoSportsParser
from .ncaa import NCAAParser
from .soccerwire import SoccerWireParser
from .topdrawer import TopDrawerParser
from .ecnl import ECNLScoutParser
from .nwsl import NWSLParser
from ..exceptions import UnsupportedVendorError

logger = logging.getLogger(__name__)


class VendorParserFactory:
    """
    Factory for creating vendor-specific parsers.
    
    This factory provides a centralized way to create parsers
    for different vendors with proper configuration.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the factory.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self._parsers: Dict[str, Type[VendorParser]] = {
            "Sidearm": SidearmParser,
            "WMT": WMTParser,
            "PrestoSports": PrestoSportsParser,
            "NCAA": NCAAParser,
            "SoccerWire": SoccerWireParser,
            "TopDrawer": TopDrawerParser,
            "ECNL": ECNLScoutParser,
            "NWSL": NWSLParser,
        }
        self._instances: Dict[str, VendorParser] = {}
    
    def get_parser(self, vendor: str) -> VendorParser:
        """
        Get parser for specific vendor.
        
        Args:
            vendor: Vendor name
            
        Returns:
            Parser instance for the vendor
            
        Raises:
            UnsupportedVendorError: If vendor is not supported
        """
        if not vendor or not vendor.strip():
            raise UnsupportedVendorError("Vendor name cannot be empty")
        
        vendor = vendor.strip()
        
        if vendor not in self._parsers:
            supported = ", ".join(self._parsers.keys())
            raise UnsupportedVendorError(
                f"Unsupported vendor: {vendor}. Supported vendors: {supported}",
                vendor=vendor
            )
        
        # Return cached instance if available
        if vendor in self._instances:
            return self._instances[vendor]
        
        # Create new instance
        parser_class = self._parsers[vendor]
        parser = parser_class(config=self.config)
        
        # Set up HTTP client and browser manager
        self._setup_parser_dependencies(parser)
        
        # Cache the instance
        self._instances[vendor] = parser
        
        logger.info(f"Created parser for vendor: {vendor}")
        return parser
    
    def _setup_parser_dependencies(self, parser: VendorParser) -> None:
        """
        Set up parser dependencies (HTTP client, browser manager).
        
        Args:
            parser: Parser instance to configure
        """
        # Create HTTP client with rate limiting
        http_config = self.config.get('http', {})
        parser.http_client = RateLimitedHTTPClient(
            requests_per_minute=http_config.get('requests_per_minute', 60),
            max_retries=http_config.get('max_retries', 3),
            timeout=http_config.get('timeout', 30.0)
        )
        
        # Create browser manager for parsers that need it
        browser_config = self.config.get('browser', {})
        if browser_config.get('enabled', True):
            parser.browser_manager = BrowserManager(
                headless=browser_config.get('headless', True),
                window_size=browser_config.get('window_size', (1920, 1080)),
                user_agent=browser_config.get('user_agent')
            )
    
    def get_supported_vendors(self) -> List[str]:
        """
        Get list of supported vendors.
        
        Returns:
            List of supported vendor names
        """
        return list(self._parsers.keys())
    
    def register_parser(self, vendor: str, parser_class: Type[VendorParser]) -> None:
        """
        Register a custom parser for a vendor.
        
        Args:
            vendor: Vendor name
            parser_class: Parser class to register
        """
        if not issubclass(parser_class, VendorParser):
            raise ValueError("Parser class must inherit from VendorParser")
        
        self._parsers[vendor] = parser_class
        logger.info(f"Registered custom parser for vendor: {vendor}")
    
    def clear_cache(self) -> None:
        """Clear the parser instance cache."""
        self._instances.clear()
        logger.debug("Cleared parser instance cache")
    
    def get_parser_info(self, vendor: str) -> Dict[str, Any]:
        """
        Get information about a parser.
        
        Args:
            vendor: Vendor name
            
        Returns:
            Dictionary with parser information
        """
        try:
            parser = self.get_parser(vendor)
            return {
                "vendor": vendor,
                "parser_class": parser.__class__.__name__,
                "supports_browser": hasattr(parser, 'browser_manager') and parser.browser_manager is not None,
                "supports_http": hasattr(parser, 'http_client') and parser.http_client is not None,
            }
        except UnsupportedVendorError:
            return {"vendor": vendor, "error": "Unsupported vendor"}
    
    def validate_vendor(self, vendor: str) -> bool:
        """
        Validate if a vendor is supported.
        
        Args:
            vendor: Vendor name to validate
            
        Returns:
            True if vendor is supported
        """
        return vendor in self._parsers 
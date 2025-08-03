"""
Base vendor parser class.

This module provides the abstract base class for all vendor parsers
with common functionality and interface.
"""

import logging
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse, urlunparse

from ..models import Player, Program, Roster, Coach, School, Conference, IndividualStatistic, TeamStatistic
from ..exceptions import ParsingError, NetworkError, ValidationError

logger = logging.getLogger(__name__)


class VendorParser(ABC):
    """
    Abstract base class for vendor-specific parsers.
    
    This class provides the common interface and functionality
    for all vendor parsers in the soccer data collector.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the vendor parser.
        
        Args:
            config: Optional configuration dictionary
        """
        self.config = config or {}
        self.http_client = None  # Will be set by factory
        self.browser_manager = None  # Will be set by factory
    
    @abstractmethod
    def get_vendor_name(self) -> str:
        """
        Get the vendor name.
        
        Returns:
            Vendor name string
        """
        pass
    
    @abstractmethod
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from vendor URL.
        
        Args:
            url: URL to parse
            
        Returns:
            List of parsed players
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        pass
    
    def validate_url(self, url: str) -> bool:
        """
        Validate URL format for vendor.
        
        Args:
            url: URL to validate
            
        Returns:
            True if URL is valid for this vendor
        """
        if not url or not url.strip():
            return False
        
        try:
            parsed = urlparse(url)
            return bool(parsed.scheme and parsed.netloc)
        except Exception:
            return False
    
    def build_roster_url(self, base_url: str) -> str:
        """
        Build roster URL from base URL.
        
        Args:
            base_url: Base URL
            
        Returns:
            Roster URL
        """
        parsed_url = urlparse(base_url)
        new_path = parsed_url.path.rstrip('/') + '/roster'
        roster_url = urlunparse(parsed_url._replace(path=new_path))
        
        if not isinstance(roster_url, str):
            roster_url = roster_url.decode('utf-8')
        
        return roster_url
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        return text.strip()
    
    def extract_player_data(self, element, selectors: Dict[str, str]) -> Dict[str, str]:
        """
        Extract player data using CSS selectors.
        
        Args:
            element: BeautifulSoup element
            selectors: Dictionary of field names to CSS selectors
            
        Returns:
            Dictionary of extracted data
        """
        data = {}
        
        for field, selector in selectors.items():
            try:
                found = element.select_one(selector)
                if found:
                    data[field] = self.clean_text(found.get_text())
            except Exception as e:
                logger.debug(f"Failed to extract {field}: {e}")
        
        return data
    
    def validate_player_data(self, data: Dict[str, str]) -> bool:
        """
        Validate extracted player data.
        
        Args:
            data: Extracted player data
            
        Returns:
            True if data is valid
        """
        return bool(data.get('name', '').strip())
    
    def create_player(self, data: Dict[str, str]) -> Player:
        """
        Create Player object from extracted data.
        
        Args:
            data: Extracted player data
            
        Returns:
            Player object
        """
        try:
            return Player(**data)
        except Exception as e:
            logger.error(f"Failed to create player from data {data}: {e}")
            raise ValidationError(f"Invalid player data: {e}")
    
    def log_parsing_result(self, url: str, players: List[Player]) -> None:
        """
        Log parsing result.
        
        Args:
            url: Parsed URL
            players: List of parsed players
        """
        logger.info(f"Parsed {len(players)} players from {url} using {self.get_vendor_name()}")
    
    def handle_parsing_error(self, url: str, error: Exception) -> None:
        """
        Handle parsing error.
        
        Args:
            url: URL that failed to parse
            error: Exception that occurred
        """
        logger.error(f"Failed to parse {url} using {self.get_vendor_name()}: {error}")
        raise ParsingError(f"Failed to parse {url}: {error}", url=url) 
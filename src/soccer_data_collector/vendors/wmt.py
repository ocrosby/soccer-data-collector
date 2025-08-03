"""
WMT (Web Management Tool) parser.

This module provides a parser for WMT rosters with table-based
data extraction and HTTP request handling.
"""

import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

from .base import VendorParser
from ..models import Player
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class WMTParser(VendorParser):
    """
    Parser for WMT (Web Management Tool) rosters.
    
    This parser handles table-based roster layouts commonly used
    by WMT platforms with HTTP request-based data fetching.
    """
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "WMT"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from WMT URL.
        
        Args:
            url: WMT roster URL
            
        Returns:
            List of parsed players
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if not self.validate_url(url):
                raise ParsingError(f"Invalid URL format: {url}", url=url)
            
            # Build roster URL
            roster_url = self.build_roster_url(url)
            logger.info(f"Parsing WMT roster from: {roster_url}")
            
            # Get page content using HTTP client
            page_source = self._get_page_content(roster_url)
            
            # Parse the HTML
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse table-based roster
            players = self._parse_table_roster(soup)
            
            self.log_parsing_result(roster_url, players)
            return players
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def _get_page_content(self, url: str) -> str:
        """
        Get page content using HTTP client.
        
        Args:
            url: URL to fetch
            
        Returns:
            Page HTML content
        """
        if not self.http_client:
            raise NetworkError("HTTP client not available", url=url)
        
        try:
            # Set custom headers for WMT requests
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Connection': 'keep-alive'
            }
            
            response = self.http_client.get(url, headers=headers)
            
            if response.status_code != 200:
                raise NetworkError(
                    f"Failed to fetch roster URL: {url}",
                    url=url,
                    status_code=response.status_code
                )
            
            return response.text
            
        except Exception as e:
            raise NetworkError(f"Failed to fetch page: {e}", url=url)
    
    def _parse_table_roster(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using table layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Find all table rows
        rows = soup.find_all('tr')
        
        if not rows:
            logger.warning("No table rows found in WMT roster")
            return players
        
        logger.debug(f"Found {len(rows)} table rows")
        
        for row in rows:
            try:
                player_data = self._extract_table_row_data(row)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse table row: {e}")
                continue
        
        return players
    
    def _extract_table_row_data(self, row) -> Dict[str, str]:
        """
        Extract player data from table row.
        
        Args:
            row: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        # Find all table cells
        columns = row.find_all('td')
        
        if len(columns) < 4:
            # Skip rows with insufficient data
            return data
        
        try:
            # Extract data based on typical WMT column order
            # Column order: number, name, position, year (may vary)
            
            # Jersey number (first column)
            data['number'] = self.clean_text(columns[0].get_text())
            
            # Player name (second column)
            data['name'] = self.clean_text(columns[1].get_text())
            
            # Position (third column)
            data['position'] = self.clean_text(columns[2].get_text())
            
            # Academic year (fourth column)
            data['year'] = self.clean_text(columns[3].get_text())
            
            # Extract additional information if available
            if len(columns) >= 5:
                # Height (fifth column, if available)
                height_text = self.clean_text(columns[4].get_text())
                if height_text and height_text != '-':
                    data['height'] = height_text
            
            if len(columns) >= 6:
                # Weight (sixth column, if available)
                weight_text = self.clean_text(columns[5].get_text())
                if weight_text and weight_text != '-':
                    data['weight'] = weight_text
            
            if len(columns) >= 7:
                # Hometown (seventh column, if available)
                hometown_text = self.clean_text(columns[6].get_text())
                if hometown_text and hometown_text != '-':
                    data['hometown'] = hometown_text
            
            if len(columns) >= 8:
                # High school (eighth column, if available)
                high_school_text = self.clean_text(columns[7].get_text())
                if high_school_text and high_school_text != '-':
                    data['high_school'] = high_school_text
            
        except Exception as e:
            logger.debug(f"Failed to extract data from row: {e}")
        
        return data
    
    def _parse_alternative_layout(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using alternative layout patterns.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Look for alternative table structures
        tables = soup.find_all('table')
        
        for table in tables:
            try:
                table_players = self._parse_single_table(table)
                players.extend(table_players)
            except Exception as e:
                logger.debug(f"Failed to parse table: {e}")
                continue
        
        return players
    
    def _parse_single_table(self, table) -> List[Player]:
        """
        Parse a single table for player data.
        
        Args:
            table: BeautifulSoup table element
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Find all rows in the table
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                player_data = self._extract_table_row_data(row)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse table row: {e}")
                continue
        
        return players
    
    def parse_roster_with_headers(self, url: str, headers: Optional[Dict[str, str]] = None) -> List[Player]:
        """
        Parse roster with custom headers.
        
        Args:
            url: WMT roster URL
            headers: Custom HTTP headers
            
        Returns:
            List of parsed players
        """
        # Store original headers
        original_headers = getattr(self.http_client, 'session', {}).get('headers', {})
        
        try:
            # Set custom headers if provided
            if headers and self.http_client:
                self.http_client.session.headers.update(headers)
            
            return self.parse_roster(url)
            
        finally:
            # Restore original headers
            if self.http_client:
                self.http_client.session.headers.update(original_headers) 
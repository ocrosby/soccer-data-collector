"""
Sidearm Sports parser.

This module provides a parser for Sidearm Sports rosters with support
for multiple layout formats and comprehensive player data extraction.
"""

import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

from .base import VendorParser
from ..models import Player
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class SidearmParser(VendorParser):
    """
    Parser for Sidearm Sports rosters.
    
    This parser handles multiple Sidearm roster formats including:
    - s-person-card layout
    - sidearm-roster-list layout
    - Traditional table layout
    """
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "Sidearm"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from Sidearm Sports URL.
        
        Args:
            url: Sidearm Sports roster URL
            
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
            logger.info(f"Parsing Sidearm roster from: {roster_url}")
            
            # Get page content
            page_source = self._get_page_content(roster_url)
            
            # Parse the HTML
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Try different parsing strategies
            players = self._parse_s_person_cards(soup)
            if not players:
                players = self._parse_roster_list(soup)
            if not players:
                players = self._parse_traditional_layout(soup)
            
            self.log_parsing_result(roster_url, players)
            return players
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def _get_page_content(self, url: str) -> str:
        """
        Get page content using browser automation.
        
        Args:
            url: URL to fetch
            
        Returns:
            Page HTML content
        """
        if not self.browser_manager:
            raise NetworkError("Browser manager not available", url=url)
        
        try:
            self.browser_manager.navigate(url)
            return self.browser_manager.get_page_source()
        except Exception as e:
            raise NetworkError(f"Failed to fetch page: {e}", url=url)
    
    def _parse_s_person_cards(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using s-person-card layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Find s-person-card elements
        person_cards = soup.find_all('div', class_=['s-person-card', 'dataTable'])
        
        if not person_cards:
            return players
        
        logger.debug(f"Found {len(person_cards)} s-person-card elements")
        
        for card in person_cards:
            try:
                player_data = self._extract_s_person_card_data(card)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse s-person-card: {e}")
                continue
        
        return players
    
    def _extract_s_person_card_data(self, card) -> Dict[str, str]:
        """
        Extract player data from s-person-card element.
        
        Args:
            card: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        # Extract player name
        name_tag = card.find('h3')
        if name_tag:
            data['name'] = self.clean_text(name_tag.get_text())
        
        # Extract jersey number
        number_tag = card.find('span', class_='s-stamp__text')
        if number_tag:
            number_text = self.clean_text(number_tag.get_text())
            if 'Jersey Number' in number_text:
                number_text = number_text.replace('Jersey Number', '').strip()
            data['number'] = number_text
        
        # Extract bio stats
        bio_stats_items = card.find_all('span', class_='s-person-details__bio-stats-item')
        
        if len(bio_stats_items) >= 2:
            # Position is typically the first bio stat
            position_text = self.clean_text(bio_stats_items[0].get_text())
            if 'Position' in position_text:
                data['position'] = position_text.replace('Position', '').strip()
            
            # Academic year is typically the second bio stat
            year_text = self.clean_text(bio_stats_items[1].get_text())
            if 'Academic Year' in year_text:
                data['year'] = year_text.replace('Academic Year', '').strip()
        
        # Extract additional information
        self._extract_additional_player_info(card, data)
        
        return data
    
    def _parse_roster_list(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using sidearm-roster-list layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Find roster list
        roster_list = soup.select('ul#roster-players')
        
        if not roster_list:
            return players
        
        logger.debug("Found sidearm-roster-list layout")
        
        list_items = roster_list[0].find_all('li', class_='sidearm-roster-list-item-link')
        
        for list_item in list_items:
            try:
                player_data = self._extract_roster_list_data(list_item)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse roster list item: {e}")
                continue
        
        return players
    
    def _extract_roster_list_data(self, list_item) -> Dict[str, str]:
        """
        Extract player data from roster list item.
        
        Args:
            list_item: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        # Extract player name
        name_div = list_item.find('div', class_='sidearm-roster-list-item-name')
        if name_div:
            data['name'] = self.clean_text(name_div.get_text())
        
        # Extract jersey number
        if name_div:
            number_div = name_div.find('div', class_='sidearm-roster-list-item-photo-number')
            if number_div:
                data['number'] = self.clean_text(number_div.get_text())
        
        # Extract academic year
        year_span = list_item.find('span', class_='sidearm-roster-list-item-year')
        if year_span:
            data['year'] = self.clean_text(year_span.get_text())
        
        # Extract position
        position_span = list_item.find('span', class_='sidearm-roster-list-item-position')
        if position_span:
            data['position'] = self.clean_text(position_span.get_text())
        
        return data
    
    def _parse_traditional_layout(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using traditional table layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of parsed players
        """
        players = []
        
        # Find table rows
        rows = soup.find_all('tr')
        
        if not rows:
            return players
        
        logger.debug("Found traditional table layout")
        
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
        
        columns = row.find_all('td')
        
        if len(columns) >= 4:
            # Assume standard column order: number, name, position, year
            data['number'] = self.clean_text(columns[0].get_text())
            data['name'] = self.clean_text(columns[1].get_text())
            data['position'] = self.clean_text(columns[2].get_text())
            data['year'] = self.clean_text(columns[3].get_text())
        
        return data
    
    def _extract_additional_player_info(self, card, data: Dict[str, str]) -> None:
        """
        Extract additional player information from card.
        
        Args:
            card: BeautifulSoup element
            data: Dictionary to populate with additional data
        """
        # Extract height
        height_elem = card.find('span', string=lambda text: text and 'Height' in text)
        if height_elem:
            height_text = self.clean_text(height_elem.get_text())
            data['height'] = height_text.replace('Height', '').strip()
        
        # Extract weight
        weight_elem = card.find('span', string=lambda text: text and 'Weight' in text)
        if weight_elem:
            weight_text = self.clean_text(weight_elem.get_text())
            data['weight'] = weight_text.replace('Weight', '').strip()
        
        # Extract hometown
        hometown_elem = card.find('span', string=lambda text: text and 'Hometown' in text)
        if hometown_elem:
            hometown_text = self.clean_text(hometown_elem.get_text())
            data['hometown'] = hometown_text.replace('Hometown', '').strip()
        
        # Extract high school
        high_school_elem = card.find('span', string=lambda text: text and 'High School' in text)
        if high_school_elem:
            high_school_text = self.clean_text(high_school_elem.get_text())
            data['high_school'] = high_school_text.replace('High School', '').strip()
    
    def parse_roster_with_options(self, url: str, include_stats: bool = False, 
                                 include_photos: bool = False) -> List[Player]:
        """
        Parse roster with additional options.
        
        Args:
            url: Sidearm Sports roster URL
            include_stats: Whether to include player statistics
            include_photos: Whether to include player photos
            
        Returns:
            List of parsed players
        """
        # For now, just call the standard parse_roster method
        # Future enhancement could include stats and photo extraction
        return self.parse_roster(url) 
"""
NCAA parser.

This module provides a parser for NCAA statistics and data with
support for individual and team statistics across different divisions.
"""

import logging
import warnings
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from .base import VendorParser
from ..models import Player, IndividualStatistic, TeamStatistic, Conference
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)

# Suppress SSL warnings
warnings.filterwarnings("ignore", category=Warning)


class NCAAParser(VendorParser):
    """
    Parser for NCAA statistics and data.
    
    This parser handles NCAA.com statistics including individual
    and team statistics across different divisions and sports.
    """
    
    NCAA_URL = "https://www.ncaa.com"
    
    # Individual statistics endpoints
    INDIVIDUAL_STATISTICS = {
        "Select an Individual Statistic": "",
        "Assists Per Game": "/stats/soccer-women/d1/current/individual/57",
        "Game-Winning Goals": "/stats/soccer-women/d1/current/individual/585",
        "Goalie Minutes Played": "/stats/soccer-women/d1/current/individual/582",
        "Goals Against Average": "/stats/soccer-women/d1/current/individual/55",
        "Goals Per Game": "/stats/soccer-women/d1/current/individual/53",
        "Penalty Kicks": "/stats/soccer-women/d1/current/individual/1207",
        "Points Per Game": "/stats/soccer-women/d1/current/individual/52",
        "Red Cards": "/stats/soccer-women/d1/current/individual/550",
        "Save Pct": "/stats/soccer-women/d1/current/individual/423",
        "Saves Per Game": "/stats/soccer-women/d1/current/individual/54",
        "Shot Accuracy": "/stats/soccer-women/d1/current/individual/1202",
        "Shots Per Game": "/stats/soccer-women/d1/current/individual/983",
        "Shots on Goal Per Game": "/stats/soccer-women/d1/current/individual/985",
        "Shutouts": "/stats/soccer-women/d1/current/individual/1175",
        "Total Assists": "/stats/soccer-women/d1/current/individual/580",
        "Total Goals": "/stats/soccer-women/d1/current/individual/579",
        "Total Points": "/stats/soccer-women/d1/current/individual/578",
        "Total Saves": "/stats/soccer-women/d1/current/individual/581",
        "Yellow Cards": "/stats/soccer-women/d1/current/individual/548"
    }
    
    # Team statistics endpoints
    TEAM_STATISTICS = {
        "Select a Team Statistic": "",
        "Assists Per Game": "/stats/soccer-women/d1/current/team/94",
        "Corner Kicks Per Game": "/stats/soccer-women/d1/current/team/1176",
        "Fouls Per Game": "/stats/soccer-women/d1/current/team/547",
        "Goals-Against Average": "/stats/soccer-women/d1/current/team/58",
        "Penalty Kicks": "/stats/soccer-women/d1/current/team/1208",
        "Points Per Game": "/stats/soccer-women/d1/current/team/95",
        "Red Cards": "/stats/soccer-women/d1/current/team/551",
        "Save Pct": "/stats/soccer-women/d1/current/team/424",
        "Saves Per Game": "/stats/soccer-women/d1/current/team/93",
        "Scoring Offense": "/stats/soccer-women/d1/current/team/56",
        "Shot Accuracy": "/stats/soccer-women/d1/current/team/1203",
        "Shots Per Game": "/stats/soccer-women/d1/current/team/984",
        "Shots on Goal Per Game": "/stats/soccer-women/d1/current/team/986",
        "Shutout Percentage": "/stats/soccer-women/d1/current/team/59",
        "Total Assists": "/stats/soccer-women/d1/current/team/910",
        "Total Goals": "/stats/soccer-women/d1/current/team/914",
        "Total Points": "/stats/soccer-women/d1/current/team/915",
        "Won-Lost-Tied Percentage": "/stats/soccer-women/d1/current/team/60",
        "Yellow Cards": "/stats/soccer-women/d1/current/team/549"
    }
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "NCAA"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from NCAA URL.
        
        Note: NCAA.com doesn't typically provide roster data directly.
        This method is included for interface compatibility.
        
        Args:
            url: NCAA URL
            
        Returns:
            Empty list (NCAA doesn't provide roster data)
        """
        logger.warning("NCAA parser does not support roster parsing")
        return []
    
    def parse_individual_stats(self, category: str, division: str = "d1", 
                             gender: str = "women", sport: str = "soccer") -> List[IndividualStatistic]:
        """
        Parse individual statistics from NCAA.com.
        
        Args:
            category: Statistic category name
            division: NCAA division (d1, d2, d3)
            gender: Gender (men, women)
            sport: Sport name
            
        Returns:
            List of individual statistics
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if category not in self.INDIVIDUAL_STATISTICS:
                raise ParsingError(f"Invalid individual statistic category: {category}")
            
            endpoint = self.INDIVIDUAL_STATISTICS[category]
            if not endpoint:
                raise ParsingError("No endpoint available for this category")
            
            # Build URL
            url = urljoin(self.NCAA_URL, endpoint)
            logger.info(f"Parsing NCAA individual stats from: {url}")
            
            # Get page content
            page_source = self._get_page_content(url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse statistics
            stats = self._parse_individual_statistics(soup, category)
            
            self.log_parsing_result(url, stats)
            return stats
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def parse_team_stats(self, category: str, division: str = "d1", 
                        gender: str = "women", sport: str = "soccer") -> List[TeamStatistic]:
        """
        Parse team statistics from NCAA.com.
        
        Args:
            category: Statistic category name
            division: NCAA division (d1, d2, d3)
            gender: Gender (men, women)
            sport: Sport name
            
        Returns:
            List of team statistics
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if category not in self.TEAM_STATISTICS:
                raise ParsingError(f"Invalid team statistic category: {category}")
            
            endpoint = self.TEAM_STATISTICS[category]
            if not endpoint:
                raise ParsingError("No endpoint available for this category")
            
            # Build URL
            url = urljoin(self.NCAA_URL, endpoint)
            logger.info(f"Parsing NCAA team stats from: {url}")
            
            # Get page content
            page_source = self._get_page_content(url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse statistics
            stats = self._parse_team_statistics(soup, category)
            
            self.log_parsing_result(url, stats)
            return stats
            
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
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Connection': 'keep-alive'
            }
            
            response = self.http_client.get(url, headers=headers)
            
            if response.status_code != 200:
                raise NetworkError(
                    f"Failed to fetch NCAA URL: {url}",
                    url=url,
                    status_code=response.status_code
                )
            
            return response.text
            
        except Exception as e:
            raise NetworkError(f"Failed to fetch page: {e}", url=url)
    
    def _parse_individual_statistics(self, soup: BeautifulSoup, category: str) -> List[IndividualStatistic]:
        """
        Parse individual statistics from NCAA page.
        
        Args:
            soup: BeautifulSoup object
            category: Statistic category
            
        Returns:
            List of individual statistics
        """
        stats = []
        
        # Find statistics table
        table = soup.find('table', class_='stats-table')
        if not table:
            logger.warning("No statistics table found")
            return stats
        
        # Find all rows
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                stat_data = self._extract_individual_stat_data(row, category)
                if stat_data:
                    stat = IndividualStatistic(**stat_data)
                    stats.append(stat)
            except Exception as e:
                logger.debug(f"Failed to parse individual stat row: {e}")
                continue
        
        return stats
    
    def _parse_team_statistics(self, soup: BeautifulSoup, category: str) -> List[TeamStatistic]:
        """
        Parse team statistics from NCAA page.
        
        Args:
            soup: BeautifulSoup object
            category: Statistic category
            
        Returns:
            List of team statistics
        """
        stats = []
        
        # Find statistics table
        table = soup.find('table', class_='stats-table')
        if not table:
            logger.warning("No statistics table found")
            return stats
        
        # Find all rows
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                stat_data = self._extract_team_stat_data(row, category)
                if stat_data:
                    stat = TeamStatistic(**stat_data)
                    stats.append(stat)
            except Exception as e:
                logger.debug(f"Failed to parse team stat row: {e}")
                continue
        
        return stats
    
    def _extract_individual_stat_data(self, row, category: str) -> Optional[Dict[str, Any]]:
        """
        Extract individual statistic data from table row.
        
        Args:
            row: BeautifulSoup element
            category: Statistic category
            
        Returns:
            Dictionary of statistic data or None
        """
        data = {}
        
        # Find all cells
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 4:
            return None
        
        try:
            # Extract rank
            rank_text = self.clean_text(cells[0].get_text())
            if rank_text and rank_text.isdigit():
                data['rank'] = int(rank_text)
            else:
                return None
            
            # Extract player name
            data['player'] = self.clean_text(cells[1].get_text())
            
            # Extract team name
            data['team'] = self.clean_text(cells[2].get_text())
            
            # Extract year (if available)
            if len(cells) > 3:
                data['year'] = self.clean_text(cells[3].get_text())
            else:
                data['year'] = "Current"
            
            # Set statistic name
            data['name'] = category
            
            # Extract statistics
            stats = {}
            for i, cell in enumerate(cells[4:], 4):
                stat_name = f"stat_{i-3}"
                stat_value = self.clean_text(cell.get_text())
                if stat_value:
                    stats[stat_name] = stat_value
            
            data['statistics'] = stats
            
            return data
            
        except Exception as e:
            logger.debug(f"Failed to extract individual stat data: {e}")
            return None
    
    def _extract_team_stat_data(self, row, category: str) -> Optional[Dict[str, Any]]:
        """
        Extract team statistic data from table row.
        
        Args:
            row: BeautifulSoup element
            category: Statistic category
            
        Returns:
            Dictionary of statistic data or None
        """
        data = {}
        
        # Find all cells
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 3:
            return None
        
        try:
            # Extract rank
            rank_text = self.clean_text(cells[0].get_text())
            if rank_text and rank_text.isdigit():
                data['rank'] = int(rank_text)
            else:
                return None
            
            # Extract team name
            data['team'] = self.clean_text(cells[1].get_text())
            
            # Extract year (if available)
            if len(cells) > 2:
                data['year'] = self.clean_text(cells[2].get_text())
            else:
                data['year'] = "Current"
            
            # Set statistic name
            data['name'] = category
            
            # Extract statistics
            stats = {}
            for i, cell in enumerate(cells[3:], 3):
                stat_name = f"stat_{i-2}"
                stat_value = self.clean_text(cell.get_text())
                if stat_value:
                    stats[stat_name] = stat_value
            
            data['statistics'] = stats
            
            return data
            
        except Exception as e:
            logger.debug(f"Failed to extract team stat data: {e}")
            return None
    
    def get_available_individual_stats(self) -> List[str]:
        """
        Get list of available individual statistics.
        
        Returns:
            List of available statistic categories
        """
        return [key for key in self.INDIVIDUAL_STATISTICS.keys() 
                if key != "Select an Individual Statistic"]
    
    def get_available_team_stats(self) -> List[str]:
        """
        Get list of available team statistics.
        
        Returns:
            List of available statistic categories
        """
        return [key for key in self.TEAM_STATISTICS.keys() 
                if key != "Select a Team Statistic"] 
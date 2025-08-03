"""
NWSL (National Women's Soccer League) parser.

This module provides a parser for NWSL data including player
statistics, team information, and league standings.
"""

import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

from .base import VendorParser
from ..models import Player, TeamStatistic
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class NWSLParser(VendorParser):
    """
    Parser for NWSL (National Women's Soccer League) data.
    
    This parser handles NWSL player statistics, team information,
    and league standings for professional women's soccer.
    """
    
    NWSL_URL = "https://www.nwslsoccer.com"
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "NWSL"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from NWSL URL.
        
        Args:
            url: NWSL roster URL
            
        Returns:
            List of parsed players
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if not self.validate_url(url):
                raise ParsingError(f"Invalid URL format: {url}", url=url)
            
            logger.info(f"Parsing NWSL roster from: {url}")
            
            # Get page content
            page_source = self._get_page_content(url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse roster
            players = self._parse_nwsl_roster(soup)
            
            self.log_parsing_result(url, players)
            return players
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def parse_players_by_team(self, team: str) -> List[Player]:
        """
        Parse players for a specific NWSL team.
        
        Args:
            team: Team name
            
        Returns:
            List of players for the team
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            # Build team roster URL
            team_url = self._build_team_roster_url(team)
            
            return self.parse_roster(team_url)
            
        except Exception as e:
            logger.error(f"Failed to parse players for team {team}: {e}")
            return []
    
    def parse_standings(self) -> List[TeamStatistic]:
        """
        Parse NWSL standings.
        
        Returns:
            List of team standings
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            standings_url = f"{self.NWSL_URL}/standings"
            logger.info(f"Parsing NWSL standings from: {standings_url}")
            
            # Get page content
            page_source = self._get_page_content(standings_url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse standings
            standings = self._parse_standings(soup)
            
            self.log_parsing_result(standings_url, standings)
            return standings
            
        except Exception as e:
            self.handle_parsing_error(standings_url, e)
            return []
    
    def parse_player_stats(self, category: str = "all") -> List[Player]:
        """
        Parse NWSL player statistics.
        
        Args:
            category: Statistic category (goals, assists, saves, etc.)
            
        Returns:
            List of players with statistics
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            stats_url = f"{self.NWSL_URL}/stats"
            logger.info(f"Parsing NWSL player stats from: {stats_url}")
            
            # Get page content
            page_source = self._get_page_content(stats_url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse player statistics
            players = self._parse_player_statistics(soup, category)
            
            self.log_parsing_result(stats_url, players)
            return players
            
        except Exception as e:
            self.handle_parsing_error(stats_url, e)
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
                    f"Failed to fetch NWSL URL: {url}",
                    url=url,
                    status_code=response.status_code
                )
            
            return response.text
            
        except Exception as e:
            raise NetworkError(f"Failed to fetch page: {e}", url=url)
    
    def _parse_nwsl_roster(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse NWSL roster from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of players
        """
        players = []
        
        # Look for player elements (this is a placeholder implementation)
        # Actual selectors would need to be determined based on NWSL site structure
        
        # Try different parsing strategies
        players = self._parse_roster_table(soup)
        if not players:
            players = self._parse_roster_cards(soup)
        if not players:
            players = self._parse_roster_list(soup)
        
        return players
    
    def _parse_roster_table(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using table layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of players
        """
        players = []
        
        # Find roster table
        tables = soup.find_all('table')
        
        for table in tables:
            try:
                table_players = self._parse_single_roster_table(table)
                players.extend(table_players)
            except Exception as e:
                logger.debug(f"Failed to parse roster table: {e}")
                continue
        
        return players
    
    def _parse_single_roster_table(self, table) -> List[Player]:
        """
        Parse a single roster table.
        
        Args:
            table: BeautifulSoup table element
            
        Returns:
            List of players
        """
        players = []
        
        # Find all rows
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                player_data = self._extract_roster_row_data(row)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse roster row: {e}")
                continue
        
        return players
    
    def _parse_roster_cards(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using card layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of players
        """
        players = []
        
        # Look for player cards
        cards = soup.find_all(['div', 'article'], class_=lambda x: x and any(
            word in x.lower() for word in ['player', 'roster', 'athlete']
        ))
        
        for card in cards:
            try:
                player_data = self._extract_card_data(card)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse player card: {e}")
                continue
        
        return players
    
    def _parse_roster_list(self, soup: BeautifulSoup) -> List[Player]:
        """
        Parse roster using list layout.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of players
        """
        players = []
        
        # Look for player list items
        list_items = soup.find_all(['li', 'div'], class_=lambda x: x and any(
            word in x.lower() for word in ['player', 'roster', 'item']
        ))
        
        for item in list_items:
            try:
                player_data = self._extract_list_item_data(item)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse player list item: {e}")
                continue
        
        return players
    
    def _extract_roster_row_data(self, row) -> Dict[str, str]:
        """
        Extract player data from roster table row.
        
        Args:
            row: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        # Find all cells
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 3:
            return data
        
        try:
            # Extract basic information (column order may vary)
            data['name'] = self.clean_text(cells[0].get_text())
            data['number'] = self.clean_text(cells[1].get_text())
            data['position'] = self.clean_text(cells[2].get_text())
            
            # Extract additional information if available
            if len(cells) > 3:
                data['height'] = self.clean_text(cells[3].get_text())
            if len(cells) > 4:
                data['weight'] = self.clean_text(cells[4].get_text())
            if len(cells) > 5:
                data['hometown'] = self.clean_text(cells[5].get_text())
            if len(cells) > 6:
                data['high_school'] = self.clean_text(cells[6].get_text())
            
        except Exception as e:
            logger.debug(f"Failed to extract roster row data: {e}")
        
        return data
    
    def _extract_card_data(self, card) -> Dict[str, str]:
        """
        Extract player data from card element.
        
        Args:
            card: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        try:
            # Look for common player data patterns in cards
            name_selectors = ['h3', 'h4', '.player-name', '.name', 'strong']
            for selector in name_selectors:
                name_elem = card.select_one(selector)
                if name_elem:
                    data['name'] = self.clean_text(name_elem.get_text())
                    break
            
            # Look for number
            number_selectors = ['.number', '.jersey', 'span']
            for selector in number_selectors:
                number_elem = card.select_one(selector)
                if number_elem:
                    data['number'] = self.clean_text(number_elem.get_text())
                    break
            
            # Look for position
            position_selectors = ['.position', '.pos', 'span']
            for selector in position_selectors:
                pos_elem = card.select_one(selector)
                if pos_elem:
                    data['position'] = self.clean_text(pos_elem.get_text())
                    break
            
        except Exception as e:
            logger.debug(f"Failed to extract card data: {e}")
        
        return data
    
    def _extract_list_item_data(self, item) -> Dict[str, str]:
        """
        Extract player data from list item.
        
        Args:
            item: BeautifulSoup element
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        try:
            # Similar to card extraction but for list items
            name_selectors = ['h3', 'h4', '.player-name', '.name', 'strong']
            for selector in name_selectors:
                name_elem = item.select_one(selector)
                if name_elem:
                    data['name'] = self.clean_text(name_elem.get_text())
                    break
            
            # Look for other player information
            number_selectors = ['.number', '.jersey', 'span']
            for selector in number_selectors:
                number_elem = item.select_one(selector)
                if number_elem:
                    data['number'] = self.clean_text(number_elem.get_text())
                    break
            
            position_selectors = ['.position', '.pos', 'span']
            for selector in position_selectors:
                pos_elem = item.select_one(selector)
                if pos_elem:
                    data['position'] = self.clean_text(pos_elem.get_text())
                    break
            
        except Exception as e:
            logger.debug(f"Failed to extract list item data: {e}")
        
        return data
    
    def _parse_standings(self, soup: BeautifulSoup) -> List[TeamStatistic]:
        """
        Parse NWSL standings from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of team standings
        """
        standings = []
        
        # Look for standings table
        tables = soup.find_all('table')
        
        for table in tables:
            try:
                table_standings = self._parse_standings_table(table)
                standings.extend(table_standings)
            except Exception as e:
                logger.debug(f"Failed to parse standings table: {e}")
                continue
        
        return standings
    
    def _parse_standings_table(self, table) -> List[TeamStatistic]:
        """
        Parse standings from table.
        
        Args:
            table: BeautifulSoup table element
            
        Returns:
            List of team standings
        """
        standings = []
        
        # Find all rows
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                standing_data = self._extract_standing_data(row)
                if standing_data:
                    standing = TeamStatistic(**standing_data)
                    standings.append(standing)
            except Exception as e:
                logger.debug(f"Failed to parse standing row: {e}")
                continue
        
        return standings
    
    def _extract_standing_data(self, row) -> Optional[Dict[str, Any]]:
        """
        Extract standing data from table row.
        
        Args:
            row: BeautifulSoup element
            
        Returns:
            Dictionary of standing data or None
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
            
            # Set statistic name
            data['name'] = "Standings"
            data['year'] = "Current"
            
            # Extract statistics
            stats = {}
            for i, cell in enumerate(cells[2:], 2):
                stat_name = f"stat_{i-1}"
                stat_value = self.clean_text(cell.get_text())
                if stat_value:
                    stats[stat_name] = stat_value
            
            data['statistics'] = stats
            
            return data
            
        except Exception as e:
            logger.debug(f"Failed to extract standing data: {e}")
            return None
    
    def _parse_player_statistics(self, soup: BeautifulSoup, category: str) -> List[Player]:
        """
        Parse player statistics from page.
        
        Args:
            soup: BeautifulSoup object
            category: Statistic category
            
        Returns:
            List of players with statistics
        """
        players = []
        
        # Look for statistics table
        tables = soup.find_all('table')
        
        for table in tables:
            try:
                table_players = self._parse_statistics_table(table, category)
                players.extend(table_players)
            except Exception as e:
                logger.debug(f"Failed to parse statistics table: {e}")
                continue
        
        return players
    
    def _parse_statistics_table(self, table, category: str) -> List[Player]:
        """
        Parse statistics from table.
        
        Args:
            table: BeautifulSoup table element
            category: Statistic category
            
        Returns:
            List of players with statistics
        """
        players = []
        
        # Find all rows
        rows = table.find_all('tr')
        
        for row in rows:
            try:
                player_data = self._extract_statistics_row_data(row, category)
                if self.validate_player_data(player_data):
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse statistics row: {e}")
                continue
        
        return players
    
    def _extract_statistics_row_data(self, row, category: str) -> Dict[str, str]:
        """
        Extract player statistics data from table row.
        
        Args:
            row: BeautifulSoup element
            category: Statistic category
            
        Returns:
            Dictionary of player data
        """
        data = {}
        
        # Find all cells
        cells = row.find_all(['td', 'th'])
        
        if len(cells) < 2:
            return data
        
        try:
            # Extract player name
            data['name'] = self.clean_text(cells[0].get_text())
            
            # Extract team name
            if len(cells) > 1:
                data['club'] = self.clean_text(cells[1].get_text())
            
            # Extract statistic value
            if len(cells) > 2:
                data['rating'] = self.clean_text(cells[2].get_text())
            
            # Set league
            data['league'] = "NWSL"
            
        except Exception as e:
            logger.debug(f"Failed to extract statistics row data: {e}")
        
        return data
    
    def _build_team_roster_url(self, team: str) -> str:
        """
        Build team roster URL.
        
        Args:
            team: Team name
            
        Returns:
            Team roster URL
        """
        # This is a placeholder - actual URL structure would depend on NWSL site
        team_slug = team.lower().replace(' ', '-').replace('&', 'and')
        return f"{self.NWSL_URL}/teams/{team_slug}/roster"
    
    def get_nwsl_teams(self) -> List[str]:
        """
        Get list of NWSL teams.
        
        Returns:
            List of NWSL team names
        """
        return [
            "Angel City FC",
            "Chicago Red Stars",
            "Houston Dash",
            "Kansas City Current",
            "NJ/NY Gotham FC",
            "North Carolina Courage",
            "OL Reign",
            "Orlando Pride",
            "Portland Thorns FC",
            "Racing Louisville FC",
            "San Diego Wave FC",
            "Washington Spirit"
        ] 
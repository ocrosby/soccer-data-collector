"""
TopDrawerSoccer parser.

This module provides a parser for TopDrawerSoccer conference and program data
with support for multiple divisions and gender-specific information.
"""

import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

from .base import VendorParser
from ..models import Player, Program, Conference
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class TopDrawerParser(VendorParser):
    """
    Parser for TopDrawerSoccer data.
    
    This parser handles TopDrawerSoccer conference and program data
    across multiple divisions and genders.
    """
    
    GENDERS = ["male", "female"]
    DIVISIONS = ["di", "dii", "diii", "naia", "njcaa"]
    
    DIVISION_TO_URL_MAP = {
        "di": "https://www.topdrawersoccer.com/college-soccer/college-conferences/di/divisionid-1",
        "dii": "https://www.topdrawersoccer.com/college-soccer/college-conferences/dii/divisionid-2",
        "diii": "https://www.topdrawersoccer.com/college-soccer/college-conferences/diii/divisionid-3",
        "naia": "https://www.topdrawersoccer.com/college-soccer/college-conferences/naia/divisionid-4",
        "njcaa": "https://www.topdrawersoccer.com/college-soccer/college-conferences/njcaa/divisionid-5"
    }
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "TopDrawer"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from TopDrawerSoccer URL.
        
        Note: TopDrawerSoccer doesn't provide traditional roster data.
        This method is included for interface compatibility.
        
        Args:
            url: TopDrawerSoccer URL
            
        Returns:
            Empty list (TopDrawerSoccer doesn't provide roster data)
        """
        logger.warning("TopDrawer parser does not support roster parsing")
        return []
    
    def parse_conferences(self, division: str, gender: str = "all") -> List[Conference]:
        """
        Parse conferences from TopDrawerSoccer.
        
        Args:
            division: NCAA division (di, dii, diii, naia, njcaa)
            gender: Gender filter (male, female, all)
            
        Returns:
            List of conferences
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if division not in self.DIVISIONS:
                raise ParsingError(f"Invalid division: {division}")
            
            if gender not in ["all", "male", "female"]:
                raise ParsingError(f"Invalid gender: {gender}")
            
            url = self.DIVISION_TO_URL_MAP.get(division)
            if not url:
                raise ParsingError(f"Invalid division: {division}")
            
            logger.info(f"Parsing TopDrawer conferences from: {url}")
            
            # Get page content
            page_source = self._get_page_content(url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse conferences
            conferences = self._parse_conferences_page(soup, division, gender)
            
            self.log_parsing_result(url, conferences)
            return conferences
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def parse_programs(self, conference: Conference) -> List[Program]:
        """
        Parse programs within a conference.
        
        Args:
            conference: Conference object
            
        Returns:
            List of programs
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            if not conference.url:
                logger.warning("No URL available for conference")
                return []
            
            logger.info(f"Parsing TopDrawer programs from: {conference.url}")
            
            # Get page content
            page_source = self._get_page_content(conference.url)
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Parse programs
            programs = self._parse_programs_page(soup, conference)
            
            return programs
            
        except Exception as e:
            logger.error(f"Failed to parse programs for conference {conference.name}: {e}")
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
                    f"Failed to fetch TopDrawer URL: {url}",
                    url=url,
                    status_code=response.status_code
                )
            
            return response.text
            
        except Exception as e:
            raise NetworkError(f"Failed to fetch page: {e}", url=url)
    
    def _parse_conferences_page(self, soup: BeautifulSoup, division: str, gender: str) -> List[Conference]:
        """
        Parse conferences from TopDrawerSoccer page.
        
        Args:
            soup: BeautifulSoup object
            division: NCAA division
            gender: Gender filter
            
        Returns:
            List of conferences
        """
        conferences = []
        
        # Find conference columns
        columns = soup.find_all("div", class_="col-lg-6")
        
        if not columns:
            logger.warning("No conference columns found")
            return conferences
        
        for column in columns:
            try:
                # Extract title
                title_elem = column.find("h1", class_="title-context")
                if not title_elem:
                    continue
                
                title = self.clean_text(title_elem.get_text())
                
                # Determine gender from title
                current_gender = None
                if "Men's" in title:
                    current_gender = "male"
                elif "Women's" in title:
                    current_gender = "female"
                
                # Check if we should include this conference
                should_include = (gender == "all") or (gender == current_gender)
                if not should_include:
                    continue
                
                # Parse conferences in this column
                column_conferences = self._parse_conference_column(column, division, current_gender)
                conferences.extend(column_conferences)
                
            except Exception as e:
                logger.debug(f"Failed to parse conference column: {e}")
                continue
        
        return conferences
    
    def _parse_conference_column(self, column, division: str, gender: str) -> List[Conference]:
        """
        Parse conferences from a single column.
        
        Args:
            column: BeautifulSoup element
            division: NCAA division
            gender: Gender
            
        Returns:
            List of conferences
        """
        conferences = []
        
        # Find conference links
        conference_links = column.find_all("a", href=True)
        
        for link in conference_links:
            try:
                conference_data = self._extract_conference_data(link, division, gender)
                if conference_data:
                    conference = Conference(**conference_data)
                    conferences.append(conference)
            except Exception as e:
                logger.debug(f"Failed to parse conference link: {e}")
                continue
        
        return conferences
    
    def _extract_conference_data(self, link, division: str, gender: str) -> Optional[Dict[str, Any]]:
        """
        Extract conference data from link element.
        
        Args:
            link: BeautifulSoup element
            division: NCAA division
            gender: Gender
            
        Returns:
            Dictionary of conference data or None
        """
        try:
            data = {}
            
            # Extract conference name
            data['name'] = self.clean_text(link.get_text())
            
            # Extract URL
            data['url'] = link.get('href')
            
            # Set other fields
            data['division'] = division
            data['gender'] = gender
            data['id'] = None  # TopDrawer doesn't provide conference IDs
            
            # Only return if we have a valid name
            if data['name']:
                return data
            
        except Exception as e:
            logger.debug(f"Failed to extract conference data: {e}")
        
        return None
    
    def _parse_programs_page(self, soup: BeautifulSoup, conference: Conference) -> List[Program]:
        """
        Parse programs from TopDrawerSoccer page.
        
        Args:
            soup: BeautifulSoup object
            conference: Conference object
            
        Returns:
            List of programs
        """
        programs = []
        
        # Find program links
        program_links = soup.find_all("a", href=True)
        
        for link in program_links:
            try:
                program_data = self._extract_program_data(link, conference)
                if program_data:
                    program = Program(**program_data)
                    programs.append(program)
            except Exception as e:
                logger.debug(f"Failed to parse program link: {e}")
                continue
        
        return programs
    
    def _extract_program_data(self, link, conference: Conference) -> Optional[Dict[str, Any]]:
        """
        Extract program data from link element.
        
        Args:
            link: BeautifulSoup element
            conference: Conference object
            
        Returns:
            Dictionary of program data or None
        """
        try:
            data = {}
            
            # Extract program name
            program_name = self.clean_text(link.get_text())
            
            # Split into short and long names
            if " (" in program_name and program_name.endswith(")"):
                long_name = program_name[:program_name.rfind(" (")]
                short_name = program_name[program_name.rfind("(")+1:program_name.rfind(")")]
            else:
                long_name = program_name
                short_name = program_name
            
            data['long_name'] = long_name
            data['short_name'] = short_name
            
            # Extract URL
            data['url'] = link.get('href')
            
            # Set conference information
            data['conference'] = conference.name
            data['division'] = conference.division
            
            # Set vendor (TopDrawer doesn't provide vendor info)
            data['vendor'] = None
            
            # Set gender-specific URLs
            if conference.gender == "male":
                data['mens_soccer_url'] = data['url']
                data['womens_soccer_url'] = None
            elif conference.gender == "female":
                data['womens_soccer_url'] = data['url']
                data['mens_soccer_url'] = None
            else:
                data['mens_soccer_url'] = None
                data['womens_soccer_url'] = None
            
            # Only return if we have a valid name
            if data['long_name']:
                return data
            
        except Exception as e:
            logger.debug(f"Failed to extract program data: {e}")
        
        return None
    
    def get_available_divisions(self) -> List[str]:
        """
        Get list of available divisions.
        
        Returns:
            List of available divisions
        """
        return self.DIVISIONS.copy()
    
    def get_available_genders(self) -> List[str]:
        """
        Get list of available genders.
        
        Returns:
            List of available genders
        """
        return self.GENDERS.copy()
    
    def parse_all_conferences(self) -> Dict[str, List[Conference]]:
        """
        Parse all conferences across all divisions.
        
        Returns:
            Dictionary mapping division to list of conferences
        """
        all_conferences = {}
        
        for division in self.DIVISIONS:
            try:
                conferences = self.parse_conferences(division, "all")
                all_conferences[division] = conferences
                logger.info(f"Parsed {len(conferences)} conferences for {division}")
            except Exception as e:
                logger.error(f"Failed to parse conferences for {division}: {e}")
                all_conferences[division] = []
        
        return all_conferences
    
    def parse_conferences_by_gender(self, division: str) -> Dict[str, List[Conference]]:
        """
        Parse conferences by gender for a specific division.
        
        Args:
            division: NCAA division
            
        Returns:
            Dictionary mapping gender to list of conferences
        """
        conferences_by_gender = {}
        
        for gender in self.GENDERS:
            try:
                conferences = self.parse_conferences(division, gender)
                conferences_by_gender[gender] = conferences
                logger.info(f"Parsed {len(conferences)} {gender} conferences for {division}")
            except Exception as e:
                logger.error(f"Failed to parse {gender} conferences for {division}: {e}")
                conferences_by_gender[gender] = []
        
        return conferences_by_gender 
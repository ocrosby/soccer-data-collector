"""
ECNL Scout parser.

This module provides a parser for ECNL Scout data including
coach contact information and school data.
"""

import logging
import csv
import io
from typing import List, Dict, Any, Optional
import requests

from .base import VendorParser
from ..models import Player, Coach, School
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class ECNLScoutParser(VendorParser):
    """
    Parser for ECNL Scout data.
    
    This parser handles ECNL Scout CSV data including coach
    contact information and school data.
    """
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "ECNL"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from ECNL Scout URL.
        
        Note: ECNL Scout doesn't provide traditional roster data.
        This method is included for interface compatibility.
        
        Args:
            url: ECNL Scout URL
            
        Returns:
            Empty list (ECNL Scout doesn't provide roster data)
        """
        logger.warning("ECNL Scout parser does not support roster parsing")
        return []
    
    def parse_coaches_from_csv(self, csv_file: str) -> List[Coach]:
        """
        Parse coach data from ECNL Scout CSV file.
        
        Args:
            csv_file: Path to CSV file
            
        Returns:
            List of coaches
            
        Raises:
            ParsingError: If parsing fails
        """
        try:
            logger.info(f"Parsing ECNL Scout coaches from: {csv_file}")
            
            coaches = []
            
            with open(csv_file, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for row in csv_reader:
                    try:
                        coach_data = self._extract_coach_data(row)
                        if coach_data:
                            coach = Coach(**coach_data)
                            coaches.append(coach)
                    except Exception as e:
                        logger.debug(f"Failed to parse coach row: {e}")
                        continue
            
            self.log_parsing_result(csv_file, coaches)
            return coaches
            
        except Exception as e:
            self.handle_parsing_error(csv_file, e)
            return []
    
    def parse_schools_from_csv(self, csv_file: str) -> List[School]:
        """
        Parse school data from ECNL Scout CSV file.
        
        Args:
            csv_file: Path to CSV file
            
        Returns:
            List of schools
            
        Raises:
            ParsingError: If parsing fails
        """
        try:
            logger.info(f"Parsing ECNL Scout schools from: {csv_file}")
            
            schools = []
            schools_by_name = {}
            
            with open(csv_file, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                
                for row in csv_reader:
                    try:
                        school_data = self._extract_school_data(row)
                        if school_data:
                            school_name = school_data['name']
                            
                            if school_name in schools_by_name:
                                # Add coach to existing school
                                coach_data = self._extract_coach_data(row)
                                if coach_data:
                                    coach = Coach(**coach_data)
                                    schools_by_name[school_name].coaches.append(coach)
                            else:
                                # Create new school
                                coach_data = self._extract_coach_data(row)
                                if coach_data:
                                    coach = Coach(**coach_data)
                                    school_data['coaches'] = [coach]
                                else:
                                    school_data['coaches'] = []
                                
                                school = School(**school_data)
                                schools.append(school)
                                schools_by_name[school_name] = school
                                
                    except Exception as e:
                        logger.debug(f"Failed to parse school row: {e}")
                        continue
            
            self.log_parsing_result(csv_file, schools)
            return schools
            
        except Exception as e:
            self.handle_parsing_error(csv_file, e)
            return []
    
    def parse_coaches_from_url(self, url: str) -> List[Coach]:
        """
        Parse coach data from ECNL Scout URL.
        
        Args:
            url: URL to CSV file
            
        Returns:
            List of coaches
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            logger.info(f"Parsing ECNL Scout coaches from URL: {url}")
            
            # Get CSV content
            csv_content = self._get_csv_content(url)
            
            # Parse CSV content
            coaches = self._parse_csv_content(csv_content)
            
            self.log_parsing_result(url, coaches)
            return coaches
            
        except Exception as e:
            self.handle_parsing_error(url, e)
            return []
    
    def _get_csv_content(self, url: str) -> str:
        """
        Get CSV content from URL.
        
        Args:
            url: URL to fetch
            
        Returns:
            CSV content
            
        Raises:
            NetworkError: If request fails
        """
        if not self.http_client:
            raise NetworkError("HTTP client not available", url=url)
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
                'Accept': 'text/csv,text/plain,*/*',
                'Connection': 'keep-alive'
            }
            
            response = self.http_client.get(url, headers=headers)
            
            if response.status_code != 200:
                raise NetworkError(
                    f"Failed to fetch CSV from URL: {url}",
                    url=url,
                    status_code=response.status_code
                )
            
            return response.text
            
        except Exception as e:
            raise NetworkError(f"Failed to fetch CSV content: {e}", url=url)
    
    def _parse_csv_content(self, csv_content: str) -> List[Coach]:
        """
        Parse CSV content for coaches.
        
        Args:
            csv_content: CSV content string
            
        Returns:
            List of coaches
        """
        coaches = []
        
        try:
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            for row in csv_reader:
                try:
                    coach_data = self._extract_coach_data(row)
                    if coach_data:
                        coach = Coach(**coach_data)
                        coaches.append(coach)
                except Exception as e:
                    logger.debug(f"Failed to parse coach row: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Failed to parse CSV content: {e}")
        
        return coaches
    
    def _extract_coach_data(self, row: Dict[str, str]) -> Optional[Dict[str, str]]:
        """
        Extract coach data from CSV row.
        
        Args:
            row: CSV row dictionary
            
        Returns:
            Dictionary of coach data or None
        """
        try:
            data = {}
            
            # Extract coach name
            data['name'] = self.clean_text(row.get('Name', ''))
            
            # Extract role
            data['role'] = self.clean_text(row.get('Role', ''))
            
            # Extract email
            data['email'] = self.clean_text(row.get('Email', ''))
            
            # Extract phone
            data['phone'] = self.clean_text(row.get('Phone', ''))
            
            # Extract school information
            data['school'] = self.clean_text(row.get('College Name', ''))
            data['city'] = self.clean_text(row.get('City', ''))
            data['state'] = self.clean_text(row.get('State', ''))
            
            # Only return if we have a valid name
            if data['name']:
                return data
            
        except Exception as e:
            logger.debug(f"Failed to extract coach data: {e}")
        
        return None
    
    def _extract_school_data(self, row: Dict[str, str]) -> Optional[Dict[str, str]]:
        """
        Extract school data from CSV row.
        
        Args:
            row: CSV row dictionary
            
        Returns:
            Dictionary of school data or None
        """
        try:
            data = {}
            
            # Extract school name
            data['name'] = self.clean_text(row.get('College Name', ''))
            
            # Extract location
            data['city'] = self.clean_text(row.get('City', ''))
            data['state'] = self.clean_text(row.get('State', ''))
            
            # Extract URL
            data['url'] = self.clean_text(row.get('URL', ''))
            
            # Only return if we have a valid name
            if data['name']:
                return data
            
        except Exception as e:
            logger.debug(f"Failed to extract school data: {e}")
        
        return None
    
    def parse_coaches_by_role(self, csv_file: str, role: str) -> List[Coach]:
        """
        Parse coaches filtered by role.
        
        Args:
            csv_file: Path to CSV file
            role: Coach role to filter by
            
        Returns:
            List of coaches with specified role
        """
        all_coaches = self.parse_coaches_from_csv(csv_file)
        return [coach for coach in all_coaches if coach.role.lower() == role.lower()]
    
    def parse_coaches_by_school(self, csv_file: str, school_name: str) -> List[Coach]:
        """
        Parse coaches filtered by school.
        
        Args:
            csv_file: Path to CSV file
            school_name: School name to filter by
            
        Returns:
            List of coaches from specified school
        """
        all_coaches = self.parse_coaches_from_csv(csv_file)
        return [coach for coach in all_coaches if coach.school and school_name.lower() in coach.school.lower()]
    
    def parse_coaches_by_state(self, csv_file: str, state: str) -> List[Coach]:
        """
        Parse coaches filtered by state.
        
        Args:
            csv_file: Path to CSV file
            state: State to filter by
            
        Returns:
            List of coaches from specified state
        """
        all_coaches = self.parse_coaches_from_csv(csv_file)
        return [coach for coach in all_coaches if coach.state and state.lower() == coach.state.lower()]
    
    def get_coach_statistics(self, csv_file: str) -> Dict[str, Any]:
        """
        Get statistics about coaches from CSV file.
        
        Args:
            csv_file: Path to CSV file
            
        Returns:
            Dictionary of coach statistics
        """
        coaches = self.parse_coaches_from_csv(csv_file)
        
        stats = {
            'total_coaches': len(coaches),
            'roles': {},
            'schools': {},
            'states': {},
            'emails_with_domain': {},
            'phone_formats': {}
        }
        
        for coach in coaches:
            # Count roles
            if coach.role:
                stats['roles'][coach.role] = stats['roles'].get(coach.role, 0) + 1
            
            # Count schools
            if coach.school:
                stats['schools'][coach.school] = stats['schools'].get(coach.school, 0) + 1
            
            # Count states
            if coach.state:
                stats['states'][coach.state] = stats['states'].get(coach.state, 0) + 1
            
            # Count email domains
            if coach.email and '@' in coach.email:
                domain = coach.email.split('@')[1]
                stats['emails_with_domain'][domain] = stats['emails_with_domain'].get(domain, 0) + 1
            
            # Count phone formats
            if coach.phone:
                phone_length = len(coach.phone.replace('-', '').replace('(', '').replace(')', '').replace(' ', ''))
                stats['phone_formats'][f"{phone_length}_digits"] = stats['phone_formats'].get(f"{phone_length}_digits", 0) + 1
        
        return stats
    
    def export_coaches_to_csv(self, coaches: List[Coach], output_file: str) -> None:
        """
        Export coaches to CSV file.
        
        Args:
            coaches: List of coaches to export
            output_file: Output CSV file path
        """
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as file:
                if not coaches:
                    return
                
                # Get field names from first coach
                fieldnames = list(coaches[0].dict().keys())
                
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                
                for coach in coaches:
                    writer.writerow(coach.dict())
            
            logger.info(f"Exported {len(coaches)} coaches to {output_file}")
            
        except Exception as e:
            logger.error(f"Failed to export coaches to CSV: {e}")
            raise ParsingError(f"Failed to export coaches to CSV: {e}") 
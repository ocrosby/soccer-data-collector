"""
SoccerWire parser.

This module provides a parser for SoccerWire commitment data with
Elasticsearch API integration and advanced filtering capabilities.
"""

import logging
from typing import List, Dict, Any, Optional
import requests

from .base import VendorParser
from ..models import Player
from ..exceptions import ParsingError, NetworkError

logger = logging.getLogger(__name__)


class SoccerWireParser(VendorParser):
    """
    Parser for SoccerWire commitment data.
    
    This parser handles SoccerWire's Elasticsearch API for player
    commitments and profiles with advanced filtering and search.
    """
    
    URL = "https://www.soccerwire.com/wp-json/v1/elastic-proxy/soccerwirecom-post-1/_search"
    
    def get_vendor_name(self) -> str:
        """Get the vendor name."""
        return "SoccerWire"
    
    def parse_roster(self, url: str) -> List[Player]:
        """
        Parse roster from SoccerWire URL.
        
        Note: SoccerWire doesn't provide traditional roster data.
        This method is included for interface compatibility.
        
        Args:
            url: SoccerWire URL
            
        Returns:
            Empty list (SoccerWire doesn't provide roster data)
        """
        logger.warning("SoccerWire parser does not support roster parsing")
        return []
    
    def parse_commitments(self, gender: str, year: str, size: int = 100) -> List[Player]:
        """
        Parse player commitments from SoccerWire.
        
        Args:
            gender: Gender (male/female)
            year: Graduation year
            size: Number of results to return (0 for all)
            
        Returns:
            List of committed players
            
        Raises:
            ParsingError: If parsing fails
            NetworkError: If network request fails
        """
        try:
            logger.info(f"Parsing SoccerWire commitments for {gender} {year}")
            
            # Build payload
            payload = self._build_payload(gender, year, size)
            
            # Make API request
            response = self._make_api_request(payload)
            
            # Parse response
            players = self._parse_commitments_response(response)
            
            self.log_parsing_result(self.URL, players)
            return players
            
        except Exception as e:
            self.handle_parsing_error(self.URL, e)
            return []
    
    def parse_player_profile(self, player_id: str) -> Optional[Player]:
        """
        Parse detailed player profile from SoccerWire.
        
        Args:
            player_id: Player ID
            
        Returns:
            Player object with detailed information or None
        """
        try:
            logger.info(f"Parsing SoccerWire player profile for ID: {player_id}")
            
            # Build payload for specific player
            payload = self._build_player_payload(player_id)
            
            # Make API request
            response = self._make_api_request(payload)
            
            # Parse response
            player = self._parse_player_profile_response(response)
            
            return player
            
        except Exception as e:
            logger.error(f"Failed to parse player profile: {e}")
            return None
    
    def get_number_of_commitments(self, gender: str, year: str) -> int:
        """
        Get the total number of commitments for given criteria.
        
        Args:
            gender: Gender (male/female)
            year: Graduation year
            
        Returns:
            Total number of commitments
        """
        try:
            payload = self._build_payload(gender, year, 0)
            response = self._make_api_request(payload)
            
            if 'hits' in response and 'total' in response['hits']:
                return response['hits']['total']
            
            return 0
            
        except Exception as e:
            logger.error(f"Failed to get commitment count: {e}")
            return 0
    
    def _build_payload(self, gender: str, year: str, size: int = 0) -> Dict[str, Any]:
        """
        Build Elasticsearch payload for commitment search.
        
        Args:
            gender: Gender (male/female)
            year: Graduation year
            size: Number of results to return
            
        Returns:
            Elasticsearch query payload
        """
        return {
            "size": size,
            "post_filter": {
                "bool": {
                    "must": [
                        {
                            "term": {
                                "post_type.raw": "players"
                            }
                        },
                        {
                            "term": {
                                "post_status": "publish"
                            }
                        },
                        {
                            "term": {
                                "meta.gender.raw": gender
                            }
                        },
                        {
                            "term": {
                                "meta.graduation_year.raw": year
                            }
                        },
                        {
                            "term": {
                                "meta.is_committed.raw": "1"
                            }
                        }
                    ],
                    "must_not": []
                }
            },
            "sort": [
                {
                    "meta.is_featured.raw": "desc"
                }
            ],
            "query": {
                "function_score": {
                    "query": {
                        "multi_match": {
                            "query": "",
                            "operator": "and",
                            "boost": 1,
                            "fuzziness": 1,
                            "prefix_length": 0,
                            "max_expansions": 100
                        }
                    }
                }
            },
            "from": 0
        }
    
    def _build_player_payload(self, player_id: str) -> Dict[str, Any]:
        """
        Build Elasticsearch payload for specific player.
        
        Args:
            player_id: Player ID
            
        Returns:
            Elasticsearch query payload
        """
        return {
            "size": 1,
            "post_filter": {
                "bool": {
                    "must": [
                        {
                            "term": {
                                "post_type.raw": "players"
                            }
                        },
                        {
                            "term": {
                                "post_status": "publish"
                            }
                        },
                        {
                            "term": {
                                "ID": player_id
                            }
                        }
                    ]
                }
            }
        }
    
    def _make_api_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make API request to SoccerWire Elasticsearch endpoint.
        
        Args:
            payload: Request payload
            
        Returns:
            API response
            
        Raises:
            NetworkError: If request fails
        """
        if not self.http_client:
            raise NetworkError("HTTP client not available", url=self.URL)
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
                'Accept': 'application/json',
                'Content-Type': 'application/json',
                'Connection': 'keep-alive'
            }
            
            response = self.http_client.post(self.URL, json=payload, headers=headers)
            
            if response.status_code != 200:
                raise NetworkError(
                    f"Failed to fetch SoccerWire data: {response.status_code}",
                    url=self.URL,
                    status_code=response.status_code
                )
            
            return response.json()
            
        except Exception as e:
            raise NetworkError(f"Failed to make API request: {e}", url=self.URL)
    
    def _parse_commitments_response(self, response: Dict[str, Any]) -> List[Player]:
        """
        Parse commitments response from SoccerWire API.
        
        Args:
            response: API response
            
        Returns:
            List of committed players
        """
        players = []
        
        if 'hits' not in response or 'hits' not in response['hits']:
            logger.warning("No hits found in SoccerWire response")
            return players
        
        for hit in response['hits']['hits']:
            try:
                player_data = self._extract_player_data(hit['_source'])
                if player_data:
                    player = self.create_player(player_data)
                    players.append(player)
            except Exception as e:
                logger.debug(f"Failed to parse player from hit: {e}")
                continue
        
        return players
    
    def _parse_player_profile_response(self, response: Dict[str, Any]) -> Optional[Player]:
        """
        Parse player profile response from SoccerWire API.
        
        Args:
            response: API response
            
        Returns:
            Player object or None
        """
        if 'hits' not in response or 'hits' not in response['hits']:
            return None
        
        hits = response['hits']['hits']
        if not hits:
            return None
        
        try:
            player_data = self._extract_player_data(hits[0]['_source'])
            if player_data:
                return self.create_player(player_data)
        except Exception as e:
            logger.error(f"Failed to parse player profile: {e}")
        
        return None
    
    def _extract_player_data(self, source: Dict[str, Any]) -> Optional[Dict[str, str]]:
        """
        Extract player data from SoccerWire source.
        
        Args:
            source: Player source data
            
        Returns:
            Dictionary of player data or None
        """
        try:
            data = {}
            
            # Extract basic information
            data['name'] = self._get_root_property(source, 'post_title', '')
            data['id'] = self._get_root_property(source, 'ID', '')
            
            # Extract meta information
            meta = source.get('meta', {})
            
            data['gender'] = self._get_meta_property(meta, 'gender', '')
            data['position'] = self._get_player_position(meta)
            data['club'] = self._get_player_club(meta)
            data['league'] = self._translate_league(self._get_meta_property(meta, 'league', ''))
            data['high_school'] = self._get_meta_property(meta, 'high_school', '')
            data['rating'] = self._get_meta_property(meta, 'rating', '')
            data['year'] = self._get_meta_property(meta, 'graduation_year', '')
            data['city'] = self._get_meta_property(meta, 'city', '')
            data['state'] = self._get_meta_property(meta, 'state', '')
            data['commitment'] = self._get_player_commitment(meta)
            data['commitment_url'] = self._get_player_commitment_url(meta)
            
            # Only return if we have a valid name
            if data['name']:
                return data
            
        except Exception as e:
            logger.debug(f"Failed to extract player data: {e}")
        
        return None
    
    def _get_root_property(self, source: Dict[str, Any], key: str, default: str = None) -> str:
        """Get property from root level of source."""
        return source.get(key, default) or default
    
    def _get_meta_property(self, meta: Dict[str, Any], key: str, default: str = None) -> str:
        """Get property from meta section."""
        return meta.get(key, default) or default
    
    def _get_player_position(self, meta: Dict[str, Any]) -> str:
        """Extract player position from meta data."""
        position = self._get_meta_property(meta, 'position', '')
        if not position:
            position = self._get_meta_property(meta, 'primary_position', '')
        return position
    
    def _get_player_club(self, meta: Dict[str, Any]) -> str:
        """Extract player club from meta data."""
        club = self._get_meta_property(meta, 'club', '')
        if not club:
            club = self._get_meta_property(meta, 'team', '')
        return club
    
    def _get_player_commitment(self, meta: Dict[str, Any]) -> str:
        """Extract player commitment from meta data."""
        commitment = self._get_meta_property(meta, 'commitment', '')
        if not commitment:
            commitment = self._get_meta_property(meta, 'college_commitment', '')
        return self._translate_commitment(commitment)
    
    def _get_player_commitment_url(self, meta: Dict[str, Any]) -> str:
        """Extract player commitment URL from meta data."""
        return self._get_meta_property(meta, 'commitment_url', '')
    
    def _translate_league(self, league: str) -> str:
        """Translate league name to standardized format."""
        if not league:
            return "Other"
        
        league_lower = league.lower()
        
        if any(word in league_lower for word in ['mls', 'major league']):
            return "MLS"
        elif any(word in league_lower for word in ['nwsl', 'national women']):
            return "NWSL"
        elif any(word in league_lower for word in ['usl', 'united soccer']):
            return "USL"
        elif any(word in league_lower for word in ['college', 'ncaa']):
            return "College"
        elif any(word in league_lower for word in ['high school', 'prep']):
            return "High School"
        else:
            return league
    
    def _translate_commitment(self, commitment: str) -> str:
        """Translate commitment status."""
        if not commitment:
            return "Uncommitted"
        
        commitment_lower = commitment.lower()
        
        if any(word in commitment_lower for word in ['committed', 'verbal']):
            return "Committed"
        elif any(word in commitment_lower for word in ['uncommitted', 'open']):
            return "Uncommitted"
        else:
            return commitment
    
    def search_players(self, query: str, gender: str = None, year: str = None, 
                      position: str = None, size: int = 50) -> List[Player]:
        """
        Search players with custom criteria.
        
        Args:
            query: Search query
            gender: Gender filter
            year: Graduation year filter
            position: Position filter
            size: Number of results
            
        Returns:
            List of matching players
        """
        try:
            logger.info(f"Searching SoccerWire players with query: {query}")
            
            # Build search payload
            payload = self._build_search_payload(query, gender, year, position, size)
            
            # Make API request
            response = self._make_api_request(payload)
            
            # Parse response
            players = self._parse_commitments_response(response)
            
            return players
            
        except Exception as e:
            logger.error(f"Failed to search players: {e}")
            return []
    
    def _build_search_payload(self, query: str, gender: str = None, year: str = None,
                             position: str = None, size: int = 50) -> Dict[str, Any]:
        """
        Build search payload for custom player search.
        
        Args:
            query: Search query
            gender: Gender filter
            year: Graduation year filter
            position: Position filter
            size: Number of results
            
        Returns:
            Elasticsearch query payload
        """
        must_conditions = [
            {
                "term": {
                    "post_type.raw": "players"
                }
            },
            {
                "term": {
                    "post_status": "publish"
                }
            }
        ]
        
        if gender:
            must_conditions.append({
                "term": {
                    "meta.gender.raw": gender
                }
            })
        
        if year:
            must_conditions.append({
                "term": {
                    "meta.graduation_year.raw": year
                }
            })
        
        if position:
            must_conditions.append({
                "term": {
                    "meta.position.raw": position
                }
            })
        
        return {
            "size": size,
            "post_filter": {
                "bool": {
                    "must": must_conditions,
                    "must_not": []
                }
            },
            "sort": [
                {
                    "meta.is_featured.raw": "desc"
                }
            ],
            "query": {
                "function_score": {
                    "query": {
                        "multi_match": {
                            "query": query,
                            "operator": "and",
                            "boost": 1,
                            "fuzziness": 1,
                            "prefix_length": 0,
                            "max_expansions": 100
                        }
                    }
                }
            },
            "from": 0
        } 
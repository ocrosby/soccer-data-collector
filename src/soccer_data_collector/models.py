"""
Data models for soccer data collection.

This module provides comprehensive data models for soccer programs,
players, rosters, and statistics with full type hints and validation.
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from pydantic import BaseModel, Field, validator

logger = logging.getLogger(__name__)


class Player(BaseModel):
    """
    Player data model with comprehensive validation.
    
    This model represents a soccer player with all relevant information
    including personal details, position, and statistics.
    """
    
    name: str = Field(..., description="Player name")
    number: Optional[str] = Field(None, description="Jersey number")
    position: Optional[str] = Field(None, description="Player position")
    year: Optional[str] = Field(None, description="Academic year")
    height: Optional[str] = Field(None, description="Player height")
    weight: Optional[str] = Field(None, description="Player weight")
    hometown: Optional[str] = Field(None, description="Player hometown")
    high_school: Optional[str] = Field(None, description="High school")
    club: Optional[str] = Field(None, description="Club team")
    league: Optional[str] = Field(None, description="League")
    rating: Optional[str] = Field(None, description="Player rating")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    commitment: Optional[str] = Field(None, description="College commitment")
    commitment_url: Optional[str] = Field(None, description="Commitment URL")
    
    @validator('name')
    def validate_name(cls, v: str) -> str:
        """Validate player name is not empty."""
        if not v or not v.strip():
            raise ValueError("Player name cannot be empty")
        return v.strip()
    
    def is_valid(self) -> bool:
        """Check if player data is valid."""
        try:
            return bool(self.name and self.name.strip())
        except Exception:
            return False
    
    def get_full_name(self) -> str:
        """Get player's full name."""
        return self.name
    
    def get_position_group(self) -> str:
        """Get position group (Forward, Midfielder, Defender, Goalkeeper)."""
        if not self.position:
            return "Unknown"
        
        position_lower = self.position.lower()
        if any(word in position_lower for word in ["forward", "fwd", "striker"]):
            return "Forward"
        elif any(word in position_lower for word in ["midfielder", "mid", "center"]):
            return "Midfielder"
        elif any(word in position_lower for word in ["defender", "def", "back"]):
            return "Defender"
        elif any(word in position_lower for word in ["goalkeeper", "keeper", "goal"]):
            return "Goalkeeper"
        else:
            return "Other"
    
    def __str__(self) -> str:
        """String representation of player."""
        return f"{self.name} (#{self.number}) - {self.position} - {self.year}"


class Program(BaseModel):
    """
    Program data model for soccer programs.
    
    This model represents a soccer program with school information,
    vendor details, and URLs.
    """
    
    short_name: str = Field(..., description="Short program name")
    long_name: str = Field(..., description="Full program name")
    vendor: Optional[str] = Field(None, description="Website vendor")
    womens_soccer_url: Optional[str] = Field(None, description="Women's soccer URL")
    mens_soccer_url: Optional[str] = Field(None, description="Men's soccer URL")
    conference: Optional[str] = Field(None, description="Conference name")
    division: Optional[str] = Field(None, description="NCAA division")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    url: Optional[str] = Field(None, description="Program URL")
    
    @validator('short_name', 'long_name')
    def validate_names(cls, v: str) -> str:
        """Validate program names are not empty."""
        if not v or not v.strip():
            raise ValueError("Program name cannot be empty")
        return v.strip()
    
    def has_vendor(self) -> bool:
        """Check if program has vendor."""
        return self.vendor is not None and len(self.vendor) > 0
    
    def has_womens_soccer(self) -> bool:
        """Check if program has women's soccer."""
        return self.womens_soccer_url is not None and len(self.womens_soccer_url) > 0
    
    def has_mens_soccer(self) -> bool:
        """Check if program has men's soccer."""
        return self.mens_soccer_url is not None and len(self.mens_soccer_url) > 0
    
    def is_valid(self) -> bool:
        """Check if program data is valid."""
        try:
            return bool(self.short_name and self.long_name)
        except Exception:
            return False
    
    def __str__(self) -> str:
        """String representation of program."""
        return f"{self.long_name} ({self.short_name})"


class Roster(BaseModel):
    """
    Roster data model for team rosters.
    
    This model represents a team roster with players and metadata.
    """
    
    team_name: str = Field(..., description="Team name")
    season: Optional[str] = Field(None, description="Season")
    players: List[Player] = Field(default_factory=list, description="List of players")
    last_updated: Optional[str] = Field(None, description="Last updated date")
    source_url: Optional[str] = Field(None, description="Source URL")
    vendor: Optional[str] = Field(None, description="Data source vendor")
    
    @validator('team_name')
    def validate_team_name(cls, v: str) -> str:
        """Validate team name is not empty."""
        if not v or not v.strip():
            raise ValueError("Team name cannot be empty")
        return v.strip()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get roster statistics."""
        total_players = len(self.players)
        positions = {}
        years = {}
        
        for player in self.players:
            if player.position:
                positions[player.position] = positions.get(player.position, 0) + 1
            if player.year:
                years[player.year] = years.get(player.year, 0) + 1
        
        return {
            "total_players": total_players,
            "positions": positions,
            "years": years,
            "position_groups": self._get_position_groups()
        }
    
    def _get_position_groups(self) -> Dict[str, int]:
        """Get position group statistics."""
        groups = {}
        for player in self.players:
            group = player.get_position_group()
            groups[group] = groups.get(group, 0) + 1
        return groups
    
    def __str__(self) -> str:
        """String representation of roster."""
        return f"{self.team_name} Roster ({len(self.players)} players)"


class Coach(BaseModel):
    """
    Coach data model.
    
    This model represents a soccer coach with contact information.
    """
    
    name: str = Field(..., description="Coach name")
    role: str = Field(..., description="Coach role (Head Coach, Assistant Coach, etc.)")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    school: Optional[str] = Field(None, description="School name")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    
    @validator('name', 'role')
    def validate_required_fields(cls, v: str) -> str:
        """Validate required fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Name and role cannot be empty")
        return v.strip()
    
    def __str__(self) -> str:
        """String representation of coach."""
        return f"{self.name} - {self.role}"


class School(BaseModel):
    """
    School data model.
    
    This model represents a school with location and program information.
    """
    
    name: str = Field(..., description="School name")
    city: Optional[str] = Field(None, description="City")
    state: Optional[str] = Field(None, description="State")
    url: Optional[str] = Field(None, description="School URL")
    coaches: List[Coach] = Field(default_factory=list, description="List of coaches")
    
    @validator('name')
    def validate_name(cls, v: str) -> str:
        """Validate school name is not empty."""
        if not v or not v.strip():
            raise ValueError("School name cannot be empty")
        return v.strip()
    
    def __str__(self) -> str:
        """String representation of school."""
        return f"{self.name} ({self.city}, {self.state})"


class Conference(BaseModel):
    """
    Conference data model.
    
    This model represents a sports conference.
    """
    
    id: Optional[str] = Field(None, description="Conference ID")
    name: str = Field(..., description="Conference name")
    gender: Optional[str] = Field(None, description="Gender (male/female)")
    division: Optional[str] = Field(None, description="NCAA division")
    url: Optional[str] = Field(None, description="Conference URL")
    programs: List[Program] = Field(default_factory=list, description="List of programs")
    
    @validator('name')
    def validate_name(cls, v: str) -> str:
        """Validate conference name is not empty."""
        if not v or not v.strip():
            raise ValueError("Conference name cannot be empty")
        return v.strip()
    
    def __str__(self) -> str:
        """String representation of conference."""
        return f"{self.division}: {self.name} ({self.gender})"


class IndividualStatistic(BaseModel):
    """
    Individual statistic data model.
    
    This model represents an individual player statistic.
    """
    
    name: str = Field(..., description="Statistic name")
    rank: int = Field(..., description="Player rank")
    player: str = Field(..., description="Player name")
    team: str = Field(..., description="Team name")
    year: str = Field(..., description="Year")
    statistics: Dict[str, Any] = Field(default_factory=dict, description="Statistics data")
    
    @validator('name', 'player', 'team', 'year')
    def validate_required_fields(cls, v: str) -> str:
        """Validate required fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Required fields cannot be empty")
        return v.strip()
    
    def __str__(self) -> str:
        """String representation of individual statistic."""
        return f"{self.player}: {self.team} {self.year} {self.statistics}"


class TeamStatistic(BaseModel):
    """
    Team statistic data model.
    
    This model represents a team statistic.
    """
    
    name: str = Field(..., description="Statistic name")
    rank: int = Field(..., description="Team rank")
    team: str = Field(..., description="Team name")
    year: str = Field(..., description="Year")
    statistics: Dict[str, Any] = Field(default_factory=dict, description="Statistics data")
    
    @validator('name', 'team', 'year')
    def validate_required_fields(cls, v: str) -> str:
        """Validate required fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Required fields cannot be empty")
        return v.strip()
    
    def __str__(self) -> str:
        """String representation of team statistic."""
        return f"{self.team}: {self.name} {self.year} {self.statistics}" 
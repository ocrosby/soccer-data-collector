# Soccer Data Collector

Soccer-specific data collection with vendor-specific parsers for roster and program data.

## Features

- **Vendor-Specific Parsers**: Support for Sidearm, WMT, PrestoSports, and more
- **Roster Data Models**: Comprehensive player and team data models
- **Program Information**: School and program data collection
- **Extensible Architecture**: Easy to add new vendors and data sources
- **Type Safety**: Full type hints and validation using Pydantic
- **Error Handling**: Comprehensive error handling for scraping failures
- **Rate Limiting**: Built-in rate limiting and retry logic

## Installation

```bash
pip install soccer-data-collector
```

## Quick Start

### Basic Usage

```python
from soccer_data_collector.vendors import VendorParserFactory
from soccer_data_collector.models import Program, Player

# Create parser factory
factory = VendorParserFactory()

# Get parser for specific vendor
parser = factory.get_parser("Sidearm")

# Parse roster from URL
players = parser.parse_roster("https://example.com/roster")
for player in players:
    print(f"{player.name} - {player.position} - {player.year}")
```

### Program Data Collection

```python
from soccer_data_collector.models import Program
from soccer_data_collector.collectors import ProgramCollector

# Create program collector
collector = ProgramCollector()

# Collect program information
programs = collector.collect_programs()
for program in programs:
    print(f"{program.long_name} - {program.vendor}")
```

### Advanced Usage with Error Handling

```python
from soccer_data_collector.vendors import VendorParserFactory
from soccer_data_collector.exceptions import ParsingError, NetworkError

factory = VendorParserFactory()

try:
    # Get parser for vendor
    parser = factory.get_parser("Sidearm")
    
    # Parse roster with error handling
    players = parser.parse_roster("https://example.com/roster")
    
    print(f"Successfully parsed {len(players)} players")
    
    # Process players
    for player in players:
        if player.is_valid():
            print(f"Player: {player.name} ({player.position})")
        else:
            print(f"Invalid player data: {player}")
            
except NetworkError as e:
    print(f"Network error: {e}")
except ParsingError as e:
    print(f"Parsing error: {e}")
```

## Supported Vendors

### Sidearm Sports

Comprehensive roster parsing for Sidearm Sports platforms.

```python
from soccer_data_collector.vendors.sidearm import SidearmParser

parser = SidearmParser()

# Parse roster
players = parser.parse_roster("https://example.com/roster")

# Parse with custom options
players = parser.parse_roster(
    "https://example.com/roster",
    include_stats=True,
    include_photos=True
)
```

### WMT (Web Management Tool)

Web management tool integration for roster data.

```python
from soccer_data_collector.vendors.wmt import WMTParser

parser = WMTParser()

# Parse roster
players = parser.parse_roster("https://example.com/roster")
```

### PrestoSports

PrestoSports platform support.

```python
from soccer_data_collector.vendors.prestosports import PrestoSportsParser

parser = PrestoSportsParser()

# Parse roster
players = parser.parse_roster("https://example.com/roster")
```

### NCAA

NCAA-specific data sources and parsing.

```python
from soccer_data_collector.vendors.ncaa import NCAAParser

parser = NCAAParser()

# Parse NCAA data
data = parser.parse_ncaa_data("https://ncaa.com/data")
```

## Data Models

### Player Model

```python
from soccer_data_collector.models import Player

# Create player
player = Player(
    name="John Doe",
    number="10",
    position="Forward",
    year="Senior",
    height="6'0\"",
    weight="180",
    hometown="Anytown, USA",
    high_school="Anytown High"
)

# Validate player data
if player.is_valid():
    print(f"Valid player: {player.name}")
else:
    print(f"Invalid player: {player.validation_errors}")
```

### Program Model

```python
from soccer_data_collector.models import Program

# Create program
program = Program(
    short_name="EXAMPLE",
    long_name="Example University",
    vendor="Sidearm",
    womens_soccer_url="https://example.com/woso",
    mens_soccer_url="https://example.com/msoc",
    conference="Example Conference",
    division="Division I"
)

# Check program validity
if program.has_vendor():
    print(f"Program has vendor: {program.vendor}")
```

### Roster Model

```python
from soccer_data_collector.models import Roster

# Create roster
roster = Roster(
    team_name="Example Team",
    season="2024",
    players=players,
    last_updated="2024-01-15"
)

# Get roster statistics
stats = roster.get_statistics()
print(f"Roster has {stats.total_players} players")
```

## Advanced Usage

### Custom Parser Implementation

```python
from soccer_data_collector.vendors.base import VendorParser
from soccer_data_collector.models import Player

class CustomParser(VendorParser):
    """Custom vendor parser implementation."""
    
    def parse_roster(self, url: str) -> List[Player]:
        """Parse roster from custom vendor URL."""
        # Implementation specific to custom vendor
        players = []
        
        # Parse HTML/JSON data
        # Extract player information
        # Create Player objects
        
        return players
    
    def get_vendor_name(self) -> str:
        """Get vendor name."""
        return "Custom"
```

### Batch Processing

```python
from soccer_data_collector.collectors import BatchCollector

# Create batch collector
collector = BatchCollector()

# Process multiple URLs
urls = [
    "https://example1.com/roster",
    "https://example2.com/roster",
    "https://example3.com/roster"
]

results = collector.collect_rosters(urls, vendor="Sidearm")

for url, players in results.items():
    print(f"{url}: {len(players)} players")
```

### Data Validation

```python
from soccer_data_collector.validators import PlayerValidator, ProgramValidator

# Validate player data
validator = PlayerValidator()
for player in players:
    if validator.validate(player):
        print(f"Valid player: {player.name}")
    else:
        print(f"Invalid player: {player.name} - {validator.errors}")

# Validate program data
program_validator = ProgramValidator()
if program_validator.validate(program):
    print("Valid program data")
else:
    print(f"Invalid program: {program_validator.errors}")
```

## API Reference

### VendorParserFactory

Factory for creating vendor-specific parsers.

#### `get_parser(vendor: str) -> VendorParser`

Get parser for specific vendor.

**Parameters:**
- `vendor`: Vendor name (Sidearm, WMT, PrestoSports, etc.)

**Returns:**
- `VendorParser`: Parser instance for the vendor

**Raises:**
- `UnsupportedVendorError`: If vendor is not supported

### VendorParser (Base Class)

Base class for all vendor parsers.

#### `parse_roster(url: str) -> List[Player]`

Parse roster from vendor URL.

**Parameters:**
- `url`: URL to parse

**Returns:**
- `List[Player]`: List of parsed players

**Raises:**
- `ParsingError`: If parsing fails
- `NetworkError`: If network request fails

#### `get_vendor_name() -> str`

Get vendor name.

**Returns:**
- `str`: Vendor name

### Player Model

#### Attributes

- `name` (str): Player name
- `number` (str): Jersey number
- `position` (str): Player position
- `year` (str): Academic year
- `height` (Optional[str]): Player height
- `weight` (Optional[str]): Player weight
- `hometown` (Optional[str]): Hometown
- `high_school` (Optional[str]): High school

#### Methods

- `is_valid()`: Check if player data is valid
- `get_full_name()`: Get player's full name
- `get_position_group()`: Get position group (Forward, Midfielder, Defender, Goalkeeper)

### Program Model

#### Attributes

- `short_name` (str): Short program name
- `long_name` (str): Full program name
- `vendor` (str): Website vendor
- `womens_soccer_url` (Optional[str]): Women's soccer URL
- `mens_soccer_url` (Optional[str]): Men's soccer URL
- `conference` (Optional[str]): Conference name
- `division` (Optional[str]): NCAA division

#### Methods

- `has_vendor()`: Check if program has vendor
- `has_womens_soccer()`: Check if program has women's soccer
- `has_mens_soccer()`: Check if program has men's soccer
- `is_valid()`: Check if program data is valid

## Error Handling

The package provides comprehensive error handling:

### `ParsingError`

Raised when content parsing fails.

```python
from soccer_data_collector.exceptions import ParsingError

try:
    players = parser.parse_roster(url)
except ParsingError as e:
    print(f"Parsing failed: {e}")
    print(f"Content type: {e.context.get('content_type')}")
```

### `UnsupportedVendorError`

Raised when vendor is not supported.

```python
from soccer_data_collector.exceptions import UnsupportedVendorError

try:
    parser = factory.get_parser("UnsupportedVendor")
except UnsupportedVendorError as e:
    print(f"Unsupported vendor: {e}")
```

### `NetworkError`

Raised for network-related errors.

```python
from soccer_data_collector.exceptions import NetworkError

try:
    players = parser.parse_roster(url)
except NetworkError as e:
    print(f"Network error: {e}")
    print(f"URL: {e.context.get('url')}")
```

## Configuration

### Rate Limiting

```python
from soccer_data_collector.config import ScrapingConfig

# Configure rate limiting
config = ScrapingConfig(
    requests_per_minute=30,
    max_retries=3,
    timeout=30.0
)

# Use configuration
parser = SidearmParser(config=config)
```

### Custom Headers

```python
from soccer_data_collector.config import ScrapingConfig

# Configure custom headers
config = ScrapingConfig(
    headers={
        "User-Agent": "CustomBot/1.0",
        "Accept": "text/html,application/xhtml+xml"
    }
)

parser = SidearmParser(config=config)
```

## Development

### Setup

```bash
git clone <repository>
cd soccer-data-collector
pip install -e ".[dev]"
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=soccer_data_collector

# Run specific test file
pytest tests/test_vendors/
```

### Code Quality

```bash
# Format code
black src tests

# Type checking
mypy src

# Linting
flake8 src
```

### Building

```bash
# Build package
python -m build

# Install in development mode
pip install -e .
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Changelog

### 0.1.0
- Initial release
- Vendor-specific parsers (Sidearm, WMT, PrestoSports)
- Player and program data models
- Comprehensive error handling
- Rate limiting and retry logic
- Full type hints and validation
- Extensible architecture 
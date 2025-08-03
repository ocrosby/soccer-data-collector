"""
Exception hierarchy for soccer data collector.

This module defines a comprehensive exception hierarchy for handling
various types of data collection errors and failures.
"""

from typing import Optional, Dict, Any


class SoccerDataError(Exception):
    """Base exception for all soccer data collection errors."""
    
    def __init__(self, message: str, context: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.context = context or {}


class ParsingError(SoccerDataError):
    """Exception raised when content parsing fails."""
    
    def __init__(self, message: str, content_type: Optional[str] = None, url: Optional[str] = None):
        context = {"content_type": content_type, "url": url}
        super().__init__(message, context)


class UnsupportedVendorError(SoccerDataError):
    """Exception raised when vendor is not supported."""
    
    def __init__(self, message: str, vendor: Optional[str] = None):
        context = {"vendor": vendor}
        super().__init__(message, context)


class NetworkError(SoccerDataError):
    """Exception raised for network-related errors."""
    
    def __init__(self, message: str, url: Optional[str] = None, status_code: Optional[int] = None):
        context = {"url": url, "status_code": status_code}
        super().__init__(message, context)


class ValidationError(SoccerDataError):
    """Exception raised when data validation fails."""
    
    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        context = {"field": field, "value": value}
        super().__init__(message, context)


class RateLimitError(SoccerDataError):
    """Exception raised when rate limits are exceeded."""
    
    def __init__(self, message: str, retry_after: Optional[int] = None):
        context = {"retry_after": retry_after}
        super().__init__(message, context)


class ConfigurationError(SoccerDataError):
    """Exception raised for configuration-related errors."""
    
    def __init__(self, message: str, config_key: Optional[str] = None):
        context = {"config_key": config_key}
        super().__init__(message, context) 
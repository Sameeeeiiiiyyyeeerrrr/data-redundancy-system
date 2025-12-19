from datetime import datetime
from typing import Any, Dict
import re


def sanitize_string(text: str) -> str:
    """
    Sanitize string by removing special characters
    
    Args:
        text: Input string
        
    Returns:
        Sanitized string
    """
    if not text:
        return ""
    
    # Remove special characters, keep alphanumeric and spaces
    return re.sub(r'[^a-zA-Z0-9\s]', '', str(text))


def validate_email(email: str) -> bool:
    """
    Validate email format
    
    Args:
        email: Email string
        
    Returns:
        True if valid email format
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """
    Validate phone number format
    
    Args:
        phone: Phone number string
        
    Returns:
        True if valid phone format
    """
    if not phone:
        return False
    
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\.]', '', phone)
    
    # Check if it's a valid phone number (10-15 digits, optional + prefix)
    pattern = r'^\+?[0-9]{10,15}$'
    return bool(re.match(pattern, cleaned))


def format_timestamp(dt: datetime = None) -> str:
    """
    Format datetime to ISO string
    
    Args:
        dt: Datetime object (default: now)
        
    Returns:
        ISO formatted string
    """
    if dt is None:
        dt = datetime.utcnow()
    
    return dt.isoformat()


def clean_data_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean data dictionary by removing None values and empty strings
    
    Args:
        data: Input dictionary
        
    Returns:
        Cleaned dictionary
    """
    return {
        k: v for k, v in data.items()
        if v is not None and v != ''
    }


def truncate_string(text: str, max_length: int = 100) -> str:
    """
    Truncate string to maximum length
    
    Args:
        text: Input string
        max_length: Maximum length
        
    Returns:
        Truncated string
    """
    if not text:
        return ""
    
    text = str(text)
    if len(text) <= max_length:
        return text
    
    return text[:max_length-3] + "..."


def get_client_ip(request) -> str:
    """
    Get client IP address from request
    
    Args:
        request: Flask request object
        
    Returns:
        Client IP address
    """
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr or 'unknown'


def get_user_agent(request) -> str:
    """
    Get user agent from request
    
    Args:
        request: Flask request object
        
    Returns:
        User agent string
    """
    return request.headers.get('User-Agent', 'unknown')

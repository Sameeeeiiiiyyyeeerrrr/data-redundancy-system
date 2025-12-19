import hashlib
import json
from typing import Dict, Any


def normalize_data(data: Dict[str, Any]) -> str:
    """
    Normalize data for consistent hashing
    - Converts to lowercase
    - Removes extra whitespace
    - Sorts keys alphabetically
    """
    normalized = {}
    
    for key, value in data.items():
        if value is None:
            continue
            
        if isinstance(value, str):
            # Normalize strings: lowercase, strip whitespace
            normalized[key] = value.lower().strip()
        elif isinstance(value, (int, float, bool)):
            normalized[key] = value
        elif isinstance(value, dict):
            # Recursively normalize nested dicts
            normalized[key] = normalize_data(value)
        elif isinstance(value, list):
            # Normalize lists
            normalized[key] = [
                normalize_data(item) if isinstance(item, dict) else str(item).lower().strip()
                for item in value
            ]
        else:
            normalized[key] = str(value).lower().strip()
    
    return json.dumps(normalized, sort_keys=True)


def generate_hash(data: Dict[str, Any]) -> str:
    """
    Generate SHA-256 hash from normalized data
    
    Args:
        data: Dictionary containing data to hash
        
    Returns:
        64-character hexadecimal hash string
    """
    normalized = normalize_data(data)
    hash_object = hashlib.sha256(normalized.encode('utf-8'))
    return hash_object.hexdigest()


def generate_partial_hash(data: Dict[str, Any], fields: list) -> str:
    """
    Generate hash from specific fields only
    Useful for checking duplicates based on key fields (e.g., email + phone)
    
    Args:
        data: Dictionary containing data
        fields: List of field names to include in hash
        
    Returns:
        64-character hexadecimal hash string
    """
    partial_data = {k: v for k, v in data.items() if k in fields}
    return generate_hash(partial_data)


def verify_hash(data: Dict[str, Any], expected_hash: str) -> bool:
    """
    Verify if data matches expected hash
    
    Args:
        data: Dictionary containing data to verify
        expected_hash: Expected hash value
        
    Returns:
        True if hash matches, False otherwise
    """
    actual_hash = generate_hash(data)
    return actual_hash == expected_hash
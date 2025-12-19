from typing import Dict, Any, Tuple, Optional
from .hasher import generate_hash, normalize_data
from .matcher import check_overall_similarity, find_best_match
from app.database.queries import DataEntryQueries
from app.config import Config


class RedundancyDetector:
    """Main class for detecting redundant data"""
    
    def __init__(self, config: Config = None):
        """Initialize detector with configuration"""
        self.config = config or Config()
        self.fuzzy_threshold = self.config.FUZZY_MATCH_THRESHOLD
        self.enable_fuzzy = self.config.ENABLE_FUZZY_MATCHING
        self.max_checks = self.config.MAX_DUPLICATE_CHECKS
    
    def check_exact_duplicate(self, data: Dict[str, Any]) -> Tuple[bool, Optional[Dict]]:
        """
        Check for exact duplicate using hash comparison
        
        Args:
            data: Data dictionary to check
            
        Returns:
            Tuple of (is_duplicate, matched_entry_dict)
        """
        content_hash = generate_hash(data)
        existing_entry = DataEntryQueries.get_by_hash(content_hash)
        
        if existing_entry:
            return True, existing_entry.to_dict()
        
        return False, None
    
    def check_fuzzy_duplicate(
        self, 
        data: Dict[str, Any],
        fields: list = None
    ) -> Tuple[bool, Optional[Dict], float]:
        """
        Check for fuzzy duplicate using similarity matching
        
        Args:
            data: Data dictionary to check
            fields: Specific fields to compare (default: all)
            
        Returns:
            Tuple of (is_duplicate, matched_entry_dict, similarity_score)
        """
        if not self.enable_fuzzy:
            return False, None, 0.0
        
        # Get recent entries for comparison
        recent_entries = DataEntryQueries.get_recent_entries(limit=self.max_checks)
        
        if not recent_entries:
            return False, None, 0.0
        
        # Convert to dictionaries for comparison
        candidates = [
            {
                'name': entry.name,
                'email': entry.email,
                'phone': entry.phone,
                'address': entry.address
            }
            for entry in recent_entries
        ]
        
        # Find best match
        idx, score, matched = find_best_match(
            data,
            candidates,
            fields=fields,
            threshold=self.fuzzy_threshold
        )
        
        if idx >= 0:
            return True, recent_entries[idx].to_dict(), score
        
        return False, None, 0.0
    
    def detect_redundancy(
        self,
        data: Dict[str, Any],
        check_fuzzy: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensive redundancy check
        
        Args:
            data: Data dictionary to check
            check_fuzzy: Whether to perform fuzzy matching
            
        Returns:
            Dictionary with detection results
        """
        result = {
            'is_duplicate': False,
            'duplicate_type': None,
            'matched_entry': None,
            'similarity_score': 0.0,
            'content_hash': generate_hash(data)
        }
        
        # Step 1: Check exact duplicate
        is_exact, exact_match = self.check_exact_duplicate(data)
        
        if is_exact:
            result['is_duplicate'] = True
            result['duplicate_type'] = 'exact'
            result['matched_entry'] = exact_match
            result['similarity_score'] = 100.0
            return result
        
        # Step 2: Check fuzzy duplicate (if enabled)
        if check_fuzzy and self.enable_fuzzy:
            is_fuzzy, fuzzy_match, score = self.check_fuzzy_duplicate(data)
            
            if is_fuzzy:
                result['is_duplicate'] = True
                result['duplicate_type'] = 'fuzzy'
                result['matched_entry'] = fuzzy_match
                result['similarity_score'] = score
                return result
        
        return result
    
    def check_field_duplicates(
        self,
        data: Dict[str, Any],
        field: str
    ) -> Tuple[bool, list]:
        """
        Check for duplicates based on a specific field
        
        Args:
            data: Data dictionary
            field: Field name to check (e.g., 'email', 'phone')
            
        Returns:
            Tuple of (has_duplicates, list_of_matching_entries)
        """
        value = data.get(field)
        
        if not value:
            return False, []
        
        if field == 'email':
            matches = DataEntryQueries.search_by_email(value)
        elif field == 'phone':
            matches = DataEntryQueries.search_by_phone(value)
        else:
            return False, []
        
        if matches:
            return True, [entry.to_dict() for entry in matches]
        
        return False, []

from typing import Dict, Any
from .detector import RedundancyDetector
from .hasher import generate_hash
from app.database.queries import DataEntryQueries, AuditLogQueries
from app.config import Config


class DataValidator:
    """Main validator class for processing and validating data"""
    
    def __init__(self, config: Config = None):
        """Initialize validator with configuration"""
        self.config = config or Config()
        self.detector = RedundancyDetector(config)
    
    def validate_and_process(
        self,
        data: Dict[str, Any],
        auto_add: bool = False
    ) -> Dict[str, Any]:
        """
        Validate data and optionally add to database
        
        Args:
            data: Data dictionary to validate
            auto_add: If True, automatically add non-duplicate data
            
        Returns:
            Dictionary with validation results
        """
        # Detect redundancy
        detection_result = self.detector.detect_redundancy(data)
        
        response = {
            'valid': not detection_result['is_duplicate'],
            'is_duplicate': detection_result['is_duplicate'],
            'duplicate_type': detection_result['duplicate_type'],
            'similarity_score': detection_result['similarity_score'],
            'matched_entry': detection_result['matched_entry'],
            'content_hash': detection_result['content_hash'],
            'action_taken': None,
            'entry_id': None
        }
        
        # Log the validation attempt
        self._log_validation(data, detection_result)
        
        # If not duplicate and auto_add is True, add to database
        if not detection_result['is_duplicate'] and auto_add:
            entry = self._add_to_database(data, detection_result['content_hash'])
            response['action_taken'] = 'added'
            response['entry_id'] = entry.id
        elif detection_result['is_duplicate']:
            response['action_taken'] = 'rejected'
        else:
            response['action_taken'] = 'validated_only'
        
        return response
    
    def add_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add data to database after validation
        
        Args:
            data: Data dictionary to add
            
        Returns:
            Dictionary with operation results
        """
        # First validate
        validation_result = self.validate_and_process(data, auto_add=False)
        
        if validation_result['is_duplicate']:
            return {
                'success': False,
                'message': f"Duplicate data detected ({validation_result['duplicate_type']})",
                'validation_result': validation_result
            }
        
        # Add to database
        entry = self._add_to_database(data, validation_result['content_hash'])
        
        return {
            'success': True,
            'message': 'Data added successfully',
            'entry_id': entry.id,
            'entry': entry.to_dict()
        }
    
    def _add_to_database(self, data: Dict[str, Any], content_hash: str):
        """Internal method to add data to database"""
        from .hasher import normalize_data
        
        entry_data = {
            'name': data.get('name'),
            'email': data.get('email'),
            'phone': data.get('phone'),
            'address': data.get('address'),
            'content_hash': content_hash,
            'normalized_content': normalize_data(data)
        }
        
        return DataEntryQueries.create_entry(entry_data)
    
    def _log_validation(self, data: Dict[str, Any], detection_result: Dict[str, Any]):
        """Internal method to log validation attempt"""
        log_data = {
            'action': 'rejected_' + detection_result['duplicate_type'] if detection_result['is_duplicate'] else 'accepted',
            'data_snapshot': data,
            'content_hash': detection_result['content_hash'],
            'is_duplicate': detection_result['is_duplicate'],
            'duplicate_type': detection_result['duplicate_type'],
            'similarity_score': detection_result['similarity_score'],
            'matched_entry_id': detection_result['matched_entry']['id'] if detection_result['matched_entry'] else None
        }
        
        AuditLogQueries.create_log(log_data)

from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from datetime import datetime

from .schemas import (
    ValidateRequestSchema,
    AddDataRequestSchema,
    ValidationResponseSchema,
    AddDataResponseSchema,
    ErrorResponseSchema,
    HealthResponseSchema,
    StatsResponseSchema
)
from app.core.validator import DataValidator
from app.database.queries import DataEntryQueries, AuditLogQueries
from app.utils.helpers import get_client_ip, get_user_agent
from app.config import Config

# Create blueprint
api_bp = Blueprint('api', __name__)

# Initialize validator
config = Config()
validator = DataValidator(config)


@api_bp.route('/', methods=['GET'])
def index():
    """API Documentation page"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Data Redundancy Removal System - API</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 1200px; margin: 50px auto; padding: 20px; background: #f5f5f5; }
            h1 { color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }
            h2 { color: #4CAF50; margin-top: 30px; }
            .endpoint { background: white; padding: 20px; margin: 15px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .method { display: inline-block; padding: 5px 10px; border-radius: 4px; font-weight: bold; color: white; }
            .get { background: #2196F3; }
            .post { background: #4CAF50; }
            .delete { background: #f44336; }
            code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; }
            pre { background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; }
            .status { display: inline-block; padding: 8px 15px; background: #4CAF50; color: white; border-radius: 20px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>🚀 Data Redundancy Removal System</h1>
        <div class="status">✅ System Online</div>
        <p>Welcome to the Data Redundancy Removal System API. This system prevents duplicate data from being added to your database using hash-based and fuzzy matching algorithms.</p>
        
        <h2>📋 Available Endpoints</h2>
        
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/health</code>
            <p><strong>Description:</strong> Check system health and database connection</p>
            <p><strong>Example:</strong> <a href="/api/health" target="_blank">Try it now</a></p>
        </div>
        
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/validate</code>
            <p><strong>Description:</strong> Validate data for duplicates without adding to database</p>
            <p><strong>Request Body:</strong></p>
            <pre>{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": "123 Main St",
  "check_fuzzy": true
}</pre>
        </div>
        
        <div class="endpoint">
            <span class="method post">POST</span> <code>/api/add</code>
            <p><strong>Description:</strong> Validate and add data to database (rejects duplicates)</p>
            <p><strong>Request Body:</strong></p>
            <pre>{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": "123 Main St"
}</pre>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/entries</code>
            <p><strong>Description:</strong> Get all active entries</p>
            <p><strong>Query Parameters:</strong> <code>?limit=100</code></p>
            <p><strong>Example:</strong> <a href="/api/entries" target="_blank">View all entries</a></p>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/entries/&lt;id&gt;</code>
            <p><strong>Description:</strong> Get specific entry by ID</p>
            <p><strong>Example:</strong> <code>/api/entries/1</code></p>
        </div>
        
        <div class="endpoint">
            <span class="method delete">DELETE</span> <code>/api/entries/&lt;id&gt;</code>
            <p><strong>Description:</strong> Soft delete an entry</p>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/stats</code>
            <p><strong>Description:</strong> Get system statistics</p>
            <p><strong>Example:</strong> <a href="/api/stats" target="_blank">View statistics</a></p>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span> <code>/api/audit-logs</code>
            <p><strong>Description:</strong> Get audit logs of all validation attempts</p>
            <p><strong>Query Parameters:</strong> <code>?limit=50&duplicates_only=false</code></p>
            <p><strong>Example:</strong> <a href="/api/audit-logs" target="_blank">View audit logs</a></p>
        </div>
        
        <h2>🧪 Testing with cURL</h2>
        <pre># Health Check
curl http://localhost:5000/api/health

# Add Data
curl -X POST http://localhost:5000/api/add \\
  -H "Content-Type: application/json" \\
  -d '{"name":"John Doe","email":"john@example.com","phone":"+1234567890","address":"123 Main St"}'

# Validate Data
curl -X POST http://localhost:5000/api/validate \\
  -H "Content-Type: application/json" \\
  -d '{"name":"John Doe","email":"john@example.com","phone":"+1234567890","address":"123 Main St"}'</pre>
        
        <h2>📊 Features</h2>
        <ul>
            <li>✅ <strong>Exact Duplicate Detection:</strong> SHA-256 hash-based matching (100% accuracy)</li>
            <li>✅ <strong>Fuzzy Matching:</strong> Similarity detection for near-duplicates (configurable threshold)</li>
            <li>✅ <strong>Audit Logging:</strong> Track all validation attempts and rejections</li>
            <li>✅ <strong>RESTful API:</strong> Clean, well-documented endpoints</li>
            <li>✅ <strong>Data Normalization:</strong> Consistent hashing across variations</li>
        </ul>
        
        <footer style="margin-top: 50px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; text-align: center;">
            <p>Data Redundancy Removal System v1.0.0 | Built with Flask & SQLAlchemy</p>
        </footer>
    </body>
    </html>
    """
    return html, 200


@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Try to query database
        DataEntryQueries.get_all_active(limit=1)
        db_status = 'connected'
    except Exception as e:
        db_status = f'error: {str(e)}'
    
    response = {
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'database': db_status,
        'version': '1.0.0'
    }
    
    return jsonify(response), 200


@api_bp.route('/validate', methods=['POST'])
def validate_data():
    """
    Validate data for redundancy
    
    Request Body:
        {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "address": "123 Main St",
            "check_fuzzy": true
        }
    
    Response:
        {
            "valid": true/false,
            "is_duplicate": true/false,
            "duplicate_type": "exact"/"fuzzy"/null,
            "similarity_score": 0-100,
            "matched_entry": {...}/null,
            "content_hash": "...",
            "action_taken": "validated_only"
        }
    """
    try:
        # Validate request
        schema = ValidateRequestSchema()
        data = schema.load(request.json)
        
        # Extract check_fuzzy flag
        check_fuzzy = data.pop('check_fuzzy', True)
        
        # Validate data
        result = validator.validate_and_process(data, auto_add=False)
        
        return jsonify(result), 200
        
    except ValidationError as e:
        return jsonify({
            'error': 'Validation Error',
            'message': 'Invalid request data',
            'details': e.messages
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/add', methods=['POST'])
def add_data():
    """
    Add data after validation
    
    Request Body:
        {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "address": "123 Main St"
        }
    
    Response (Success):
        {
            "success": true,
            "message": "Data added successfully",
            "entry_id": 123,
            "entry": {...}
        }
    
    Response (Duplicate):
        {
            "success": false,
            "message": "Duplicate data detected (exact/fuzzy)",
            "validation_result": {...}
        }
    """
    try:
        # Validate request
        schema = AddDataRequestSchema()
        data = schema.load(request.json)
        
        # Add data
        result = validator.add_data(data)
        
        status_code = 201 if result['success'] else 409
        return jsonify(result), status_code
        
    except ValidationError as e:
        return jsonify({
            'error': 'Validation Error',
            'message': 'Invalid request data',
            'details': e.messages
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/entries', methods=['GET'])
def get_entries():
    """
    Get all active entries
    
    Query Parameters:
        limit: Maximum number of entries (default: 100)
    
    Response:
        {
            "entries": [...],
            "count": 10
        }
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        limit = min(limit, 1000)  # Cap at 1000
        
        entries = DataEntryQueries.get_all_active(limit=limit)
        
        return jsonify({
            'entries': [entry.to_dict() for entry in entries],
            'count': len(entries)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/entries/<int:entry_id>', methods=['GET'])
def get_entry(entry_id):
    """Get specific entry by ID"""
    try:
        entry = DataEntryQueries.get_by_id(entry_id)
        
        if not entry:
            return jsonify({
                'error': 'Not Found',
                'message': f'Entry with ID {entry_id} not found'
            }), 404
        
        return jsonify(entry.to_dict()), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/entries/<int:entry_id>', methods=['DELETE'])
def delete_entry(entry_id):
    """Soft delete entry by ID"""
    try:
        entry = DataEntryQueries.soft_delete(entry_id)
        
        if not entry:
            return jsonify({
                'error': 'Not Found',
                'message': f'Entry with ID {entry_id} not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': f'Entry {entry_id} deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """
    Get system statistics
    
    Response:
        {
            "total_entries": 100,
            "total_attempts": 150,
            "duplicates_rejected": 50,
            "entries_accepted": 100,
            "rejection_rate": 33.33
        }
    """
    try:
        # Get audit log stats
        audit_stats = AuditLogQueries.get_stats()
        
        # Get total entries
        total_entries = len(DataEntryQueries.get_all_active(limit=10000))
        
        stats = {
            'total_entries': total_entries,
            **audit_stats
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


@api_bp.route('/audit-logs', methods=['GET'])
def get_audit_logs():
    """
    Get recent audit logs
    
    Query Parameters:
        limit: Maximum number of logs (default: 50)
        duplicates_only: Show only duplicate attempts (default: false)
    
    Response:
        {
            "logs": [...],
            "count": 10
        }
    """
    try:
        limit = request.args.get('limit', 50, type=int)
        limit = min(limit, 500)  # Cap at 500
        
        duplicates_only = request.args.get('duplicates_only', 'false').lower() == 'true'
        
        if duplicates_only:
            logs = AuditLogQueries.get_duplicate_logs(limit=limit)
        else:
            logs = AuditLogQueries.get_recent_logs(limit=limit)
        
        return jsonify({
            'logs': [log.to_dict() for log in logs],
            'count': len(logs)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Internal Server Error',
            'message': str(e)
        }), 500


# Error handlers
@api_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404


@api_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An internal server error occurred'
    }), 500

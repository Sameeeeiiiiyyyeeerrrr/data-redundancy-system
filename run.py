#!/usr/bin/env python
"""
Data Redundancy Removal System
Main entry point for running the Flask application
"""
import os
from app.main import create_app

# Create Flask app
app = create_app()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("Starting Data Redundancy Removal System...")
    print("="*60)
    print(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
    print(f"API available at: http://localhost:5000/api")
    print(f"Health check: http://localhost:5000/api/health")
    print("="*60 + "\n")
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config.get('DEBUG', True)
    )

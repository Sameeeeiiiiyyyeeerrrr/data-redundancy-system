# Data Redundancy Removal System

A robust REST API system that prevents duplicate data from being stored in databases using SHA-256 hash-based exact matching and fuzzy similarity algorithms.

## 🎯 Project Overview

This system identifies and classifies data as redundant or unique before allowing it into the database. It implements a validation mechanism that checks new data against existing entries using both exact hash matching and fuzzy similarity detection.

### Key Features

- ✅ **Exact Duplicate Detection**: SHA-256 hash-based matching with 100% accuracy
- ✅ **Fuzzy Matching**: Similarity detection for near-duplicates (configurable threshold)
- ✅ **Audit Logging**: Complete tracking of all validation attempts and rejections
- ✅ **RESTful API**: 8 clean, well-documented endpoints
- ✅ **Data Normalization**: Consistent hashing across data variations
- ✅ **Web Interface**: Professional API documentation page

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   cd data-redundancy-system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   ```bash
   # Windows
   .\venv\Scripts\Activate.ps1
   
   # Linux/Mac
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python run.py
   ```

6. **Access the application**
   - Web Interface: http://localhost:5000/api/
   - Health Check: http://localhost:5000/api/health

## 📋 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/` | GET | API documentation page |
| `/api/health` | GET | System health check |
| `/api/validate` | POST | Validate data without adding |
| `/api/add` | POST | Validate and add data |
| `/api/entries` | GET | Get all entries |
| `/api/entries/<id>` | GET | Get specific entry |
| `/api/entries/<id>` | DELETE | Soft delete entry |
| `/api/stats` | GET | Get system statistics |
| `/api/audit-logs` | GET | Get audit logs |

## 🧪 Testing

### Add Data (PowerShell)
```powershell
$body = @{name="John Doe"; email="john@example.com"; phone="+1234567890"; address="123 Main St"} | ConvertTo-Json
Invoke-WebRequest -Uri http://localhost:5000/api/add -Method POST -Body $body -ContentType "application/json" -UseBasicParsing
```

### Add Data (cURL)
```bash
curl -X POST http://localhost:5000/api/add \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","phone":"+1234567890","address":"123 Main St"}'
```

### Expected Response (Success)
```json
{
  "success": true,
  "message": "Data added successfully",
  "entry_id": 1,
  "entry": {...}
}
```

### Expected Response (Duplicate)
```json
{
  "success": false,
  "message": "Duplicate data detected (exact)",
  "validation_result": {
    "is_duplicate": true,
    "duplicate_type": "exact",
    "similarity_score": 100.0,
    "matched_entry": {...}
  }
}
```

## 🐳 Docker Deployment

### Build and Run with Docker
```bash
docker build -t data-redundancy-system .
docker run -p 5000:5000 data-redundancy-system
```

### Using Docker Compose
```bash
docker-compose up -d
```

This will start:
- Flask application (port 5000)
- PostgreSQL database (port 5432)
- Redis cache (port 6379)

## 📁 Project Structure

```
data-redundancy-system/
├── app/
│   ├── api/              # API routes and schemas
│   ├── core/             # Core logic (hasher, matcher, detector, validator)
│   ├── database/         # Database models and queries
│   ├── utils/            # Utilities (logger, helpers)
│   ├── config.py         # Configuration
│   └── main.py           # Flask app factory
├── tests/                # Unit tests
├── logs/                 # Application logs
├── .env                  # Environment variables
├── requirements.txt      # Python dependencies
├── run.py                # Application entry point
├── Dockerfile            # Docker configuration
└── docker-compose.yml    # Docker Compose configuration
```

## ⚙️ Configuration

Edit `.env` file to configure:

```bash
# Database
DATABASE_URL=sqlite:///data.db  # or PostgreSQL connection string

# Fuzzy Matching
FUZZY_MATCH_THRESHOLD=85        # Similarity threshold (0-100)
ENABLE_FUZZY_MATCHING=True      # Enable/disable fuzzy matching

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

## 🔧 Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLAlchemy (SQLite/PostgreSQL)
- **Duplicate Detection**: SHA-256 hashing, fuzzywuzzy
- **Validation**: Marshmallow
- **CORS**: Flask-CORS

## 📊 How It Works

1. **Data Normalization**: Incoming data is normalized (lowercase, trimmed, sorted)
2. **Hash Generation**: SHA-256 hash is generated from normalized data
3. **Exact Match Check**: Hash is compared against existing entries (O(1) lookup)
4. **Fuzzy Match Check**: If no exact match, fuzzy similarity is calculated
5. **Decision**: Data is accepted (unique) or rejected (duplicate)
6. **Audit Log**: All attempts are logged with similarity scores

## 📈 Statistics & Monitoring

View system statistics at `/api/stats`:
- Total entries stored
- Total validation attempts
- Duplicates rejected
- Rejection rate

## 🎓 Academic Context

**Project Type**: Internship/Academic Project  
**Domain**: Data Quality & Database Management  
**Objective**: Prevent data redundancy in cloud databases  

### Problem Statement
Design a system that identifies and classifies data as redundant or false positive, implementing a validation mechanism to check new data against existing data, preventing duplicate data from being added into the cloud database.

### Solution
A REST API-based validation system using cryptographic hashing for exact matches and fuzzy string matching for similarity detection, with complete audit trails.

## 📝 License

This project is created for academic/educational purposes.

## 👨‍💻 Author

Created as part of an internship project demonstrating data quality management and duplicate detection systems.

---

**Status**: ✅ Fully Functional | **Version**: 1.0.0 | **Last Updated**: December 2025

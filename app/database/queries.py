from .models import DataEntry, AuditLog
from .connection import db
from sqlalchemy import desc


class DataEntryQueries:
    """Database queries for DataEntry model"""
    
    @staticmethod
    def get_by_hash(content_hash):
        """Find entry by content hash"""
        return DataEntry.query.filter_by(
            content_hash=content_hash,
            is_active=True
        ).first()
    
    @staticmethod
    def get_by_id(entry_id):
        """Find entry by ID"""
        return DataEntry.query.filter_by(
            id=entry_id,
            is_active=True
        ).first()
    
    @staticmethod
    def get_all_active(limit=100):
        """Get all active entries"""
        return DataEntry.query.filter_by(
            is_active=True
        ).order_by(desc(DataEntry.created_at)).limit(limit).all()
    
    @staticmethod
    def get_recent_entries(limit=100):
        """Get recent entries for fuzzy matching"""
        return DataEntry.query.filter_by(
            is_active=True
        ).order_by(desc(DataEntry.created_at)).limit(limit).all()
    
    @staticmethod
    def create_entry(data_dict):
        """Create new data entry"""
        entry = DataEntry(**data_dict)
        db.session.add(entry)
        db.session.commit()
        return entry
    
    @staticmethod
    def update_entry(entry_id, data_dict):
        """Update existing entry"""
        entry = DataEntryQueries.get_by_id(entry_id)
        if entry:
            for key, value in data_dict.items():
                setattr(entry, key, value)
            db.session.commit()
        return entry
    
    @staticmethod
    def soft_delete(entry_id):
        """Soft delete entry"""
        entry = DataEntryQueries.get_by_id(entry_id)
        if entry:
            entry.is_active = False
            db.session.commit()
        return entry
    
    @staticmethod
    def search_by_email(email):
        """Search entries by email"""
        return DataEntry.query.filter_by(
            email=email,
            is_active=True
        ).all()
    
    @staticmethod
    def search_by_phone(phone):
        """Search entries by phone"""
        return DataEntry.query.filter_by(
            phone=phone,
            is_active=True
        ).all()


class AuditLogQueries:
    """Database queries for AuditLog model"""
    
    @staticmethod
    def create_log(log_dict):
        """Create audit log entry"""
        log = AuditLog(**log_dict)
        db.session.add(log)
        db.session.commit()
        return log
    
    @staticmethod
    def get_by_hash(content_hash, limit=10):
        """Get logs by content hash"""
        return AuditLog.query.filter_by(
            content_hash=content_hash
        ).order_by(desc(AuditLog.timestamp)).limit(limit).all()
    
    @staticmethod
    def get_recent_logs(limit=50):
        """Get recent audit logs"""
        return AuditLog.query.order_by(
            desc(AuditLog.timestamp)
        ).limit(limit).all()
    
    @staticmethod
    def get_duplicate_logs(limit=50):
        """Get logs of duplicate attempts"""
        return AuditLog.query.filter_by(
            is_duplicate=True
        ).order_by(desc(AuditLog.timestamp)).limit(limit).all()
    
    @staticmethod
    def get_stats():
        """Get statistics from audit logs"""
        total = AuditLog.query.count()
        duplicates = AuditLog.query.filter_by(is_duplicate=True).count()
        accepted = AuditLog.query.filter_by(action='accepted').count()
        
        return {
            'total_attempts': total,
            'duplicates_rejected': duplicates,
            'entries_accepted': accepted,
            'rejection_rate': (duplicates / total * 100) if total > 0 else 0
        }

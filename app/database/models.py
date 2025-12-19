from datetime import datetime
from .connection import db


class DataEntry(db.Model):
    """Model for storing validated data entries"""
    __tablename__ = 'data_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Original data fields
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(50))
    address = db.Column(db.Text)
    
    # Redundancy detection fields
    content_hash = db.Column(db.String(64), unique=True, nullable=False, index=True)
    normalized_content = db.Column(db.Text, nullable=False)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'content_hash': self.content_hash,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }
    
    def __repr__(self):
        return f'<DataEntry {self.id}: {self.name}>'


class AuditLog(db.Model):
    """Model for tracking all validation attempts and actions"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Action details
    action = db.Column(db.String(50), nullable=False)  # 'accepted', 'rejected_duplicate', 'rejected_fuzzy'
    data_snapshot = db.Column(db.JSON, nullable=False)
    content_hash = db.Column(db.String(64), nullable=False, index=True)
    
    # Duplicate detection details
    is_duplicate = db.Column(db.Boolean, default=False)
    duplicate_type = db.Column(db.String(50))  # 'exact', 'fuzzy', None
    similarity_score = db.Column(db.Float)
    matched_entry_id = db.Column(db.Integer, db.ForeignKey('data_entries.id'))
    
    # Metadata
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    
    # Relationship
    matched_entry = db.relationship('DataEntry', backref='audit_logs', foreign_keys=[matched_entry_id])
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'action': self.action,
            'data_snapshot': self.data_snapshot,
            'content_hash': self.content_hash,
            'is_duplicate': self.is_duplicate,
            'duplicate_type': self.duplicate_type,
            'similarity_score': self.similarity_score,
            'matched_entry_id': self.matched_entry_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
    
    def __repr__(self):
        return f'<AuditLog {self.id}: {self.action}>'

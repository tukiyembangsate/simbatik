from datetime import datetime
from app import db

class Student(db.Model):
    """Student participation data model"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    class_name = db.Column(db.String(50), nullable=True)
    year = db.Column(db.Integer, nullable=True)
    status = db.Column(db.String(20), default='active')  # active, graduated, inactive
    nisn = db.Column(db.String(20), nullable=True, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Student {self.name}>'

from datetime import datetime
from app import db

class Program(db.Model):
    """Program information model"""
    __tablename__ = 'programs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    background = db.Column(db.Text, nullable=True)
    objectives = db.Column(db.Text, nullable=True)  # JSON string for list of objectives
    description = db.Column(db.Text, nullable=True)
    hero_image = db.Column(db.String(255), nullable=True)
    tagline = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Program {self.name}>'

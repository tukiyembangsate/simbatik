from datetime import datetime
from app import db

class Documentation(db.Model):
    """Documentation and media model"""
    __tablename__ = 'documentation'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    file_url = db.Column(db.String(255), nullable=True)
    file_type = db.Column(db.String(20), nullable=True) # image, pdf, etc.
    category = db.Column(db.String(50), nullable=True)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    year = db.Column(db.Integer, nullable=True)
    
    def __repr__(self):
        return f'<Documentation {self.title}>'

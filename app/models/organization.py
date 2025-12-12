from app import db
from datetime import datetime

class OrganizationMember(db.Model):
    __tablename__ = 'organization_members'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(100), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('organization_members.id'), nullable=True)
    photo_url = db.Column(db.String(255), nullable=True)
    level = db.Column(db.Integer, default=1) # 1 for Head, 2 for Deputy, etc.
    order = db.Column(db.Integer, default=0) # For sorting within same level
    is_published = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Self-referential relationship
    children = db.relationship('OrganizationMember', 
                             backref=db.backref('parent', remote_side=[id]),
                             lazy='dynamic',
                             cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'position': self.position,
            'parent_id': self.parent_id,
            'photo_url': self.photo_url,
            'level': self.level,
            'order': self.order
        }

    def __repr__(self):
        return f'<OrganizationMember {self.name} - {self.position}>'

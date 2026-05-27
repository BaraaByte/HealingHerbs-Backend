from datetime import datetime
from app import db


class Herb(db.Model):
    __tablename__ = 'herbs'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False, index=True)
    scientific_name = db.Column(db.String(150))
    description = db.Column(db.Text)
    benefits = db.Column(db.JSON)  # Array of benefits
    side_effects = db.Column(db.JSON)  # Array of side effects
    uses = db.Column(db.JSON)  # Array of uses
    dosage = db.Column(db.String(255))
    origin = db.Column(db.String(120))
    image_url = db.Column(db.String(500))
    
    # Metadata
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'scientific_name': self.scientific_name,
            'description': self.description,
            'benefits': self.benefits or [],
            'side_effects': self.side_effects or [],
            'uses': self.uses or [],
            'dosage': self.dosage,
            'origin': self.origin,
            'image_url': self.image_url,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<Herb {self.name}>'

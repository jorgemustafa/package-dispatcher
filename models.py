from app import db
from datetime import datetime

class Package(db.Model):
    """Model to store package information and classification results"""
    id = db.Column(db.Integer, primary_key=True)
    width = db.Column(db.Float, nullable=False)
    height = db.Column(db.Float, nullable=False)
    length = db.Column(db.Float, nullable=False)
    mass = db.Column(db.Float, nullable=False)
    volume = db.Column(db.Float, nullable=False)
    classification = db.Column(db.String(20), nullable=False)  # STANDARD, SPECIAL, REJECTED
    is_bulky = db.Column(db.Boolean, nullable=False)
    is_heavy = db.Column(db.Boolean, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Package {self.id}: {self.classification}>'
    
    @property
    def dimensions_str(self):
        return f"{self.width} × {self.height} × {self.length} cm"
    
    @property
    def volume_formatted(self):
        return f"{self.volume:,.0f} cm³"
    
    @property
    def mass_formatted(self):
        return f"{self.mass} kg"

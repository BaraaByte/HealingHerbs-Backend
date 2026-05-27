from datetime import datetime
from app import db
import enum


class AppointmentType(str, enum.Enum):
    CONSULTATION = "consultation"
    CHECKUP = "checkup"
    FOLLOWUP = "followup"


class AppointmentStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    doctor_name = db.Column(db.String(120))
    appointment_type = db.Column(db.Enum(AppointmentType), default=AppointmentType.CONSULTATION)
    appointment_date = db.Column(db.DateTime, nullable=False, index=True)
    reason = db.Column(db.Text)
    notes = db.Column(db.Text)
    status = db.Column(db.Enum(AppointmentStatus), default=AppointmentStatus.SCHEDULED)
    location = db.Column(db.String(255))
    reminded = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'doctor_name': self.doctor_name,
            'appointment_type': self.appointment_type.value if self.appointment_type else None,
            'appointment_date': self.appointment_date.isoformat() if self.appointment_date else None,
            'reason': self.reason,
            'notes': self.notes,
            'status': self.status.value if self.status else None,
            'location': self.location,
            'reminded': self.reminded,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
    
    def __repr__(self):
        return f'<Appointment {self.id}>'

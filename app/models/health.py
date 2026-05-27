from datetime import datetime
from app import db


class HealthMetric(db.Model):
    __tablename__ = 'health_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Vital signs
    heart_rate = db.Column(db.Integer)  # bpm
    blood_pressure_systolic = db.Column(db.Integer)  # mmHg
    blood_pressure_diastolic = db.Column(db.Integer)  # mmHg
    temperature = db.Column(db.Float)  # Celsius
    oxygen_saturation = db.Column(db.Float)  # %
    
    # Other metrics
    sleep_hours = db.Column(db.Float)
    water_intake = db.Column(db.Float)  # liters
    exercise_minutes = db.Column(db.Integer)
    
    # Notes
    notes = db.Column(db.Text)
    
    # Date of recording
    date_recorded = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'heart_rate': self.heart_rate,
            'blood_pressure': {
                'systolic': self.blood_pressure_systolic,
                'diastolic': self.blood_pressure_diastolic,
            } if self.blood_pressure_systolic else None,
            'temperature': self.temperature,
            'oxygen_saturation': self.oxygen_saturation,
            'sleep_hours': self.sleep_hours,
            'water_intake': self.water_intake,
            'exercise_minutes': self.exercise_minutes,
            'notes': self.notes,
            'date_recorded': self.date_recorded.isoformat() if self.date_recorded else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<HealthMetric {self.user_id}>'


class MedicalTest(db.Model):
    __tablename__ = 'medical_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Test details
    test_name = db.Column(db.String(255), nullable=False, index=True)
    test_result = db.Column(db.Text)
    reference_range = db.Column(db.String(255))
    unit = db.Column(db.String(50))
    status = db.Column(db.String(50))  # Normal, Abnormal, Critical
    
    # File/attachment
    attachment_url = db.Column(db.String(500))
    
    # Dates
    test_date = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'test_name': self.test_name,
            'test_result': self.test_result,
            'reference_range': self.reference_range,
            'unit': self.unit,
            'status': self.status,
            'attachment_url': self.attachment_url,
            'test_date': self.test_date.isoformat() if self.test_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<MedicalTest {self.test_name}>'

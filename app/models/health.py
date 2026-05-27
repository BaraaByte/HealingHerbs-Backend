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


class DailyStat(db.Model):
    __tablename__ = 'daily_stats'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False, index=True)
    sugar_level = db.Column(db.Float, nullable=False)
    blood_pressure_systolic = db.Column(db.Integer)
    blood_pressure_diastolic = db.Column(db.Integer)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'date': self.date.isoformat() if self.date else None,
            'sugar_level': self.sugar_level,
            'blood_pressure_systolic': self.blood_pressure_systolic,
            'blood_pressure_diastolic': self.blood_pressure_diastolic,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

    def __repr__(self):
        return f'<DailyStat {self.user_id} {self.date}>'


class MedicalTest(db.Model):
    __tablename__ = 'medical_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Test details
    title = db.Column(db.String(255), nullable=False, index=True)
    subtitle = db.Column(db.String(255))
    type = db.Column(db.String(100))
    result = db.Column(db.Text)
    notes = db.Column(db.Text)
    
    # Legacy / extended fields
    test_name = db.Column(db.String(255), index=True)
    reference_range = db.Column(db.String(255))
    unit = db.Column(db.String(50))
    status = db.Column(db.String(50))  # Normal, Abnormal, Critical
    attachment_url = db.Column(db.String(500))
    
    # Dates
    test_date = db.Column(db.DateTime, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'subtitle': self.subtitle,
            'type': self.type,
            'result': self.result,
            'notes': self.notes,
            'test_name': self.test_name,
            'reference_range': self.reference_range,
            'unit': self.unit,
            'status': self.status,
            'attachment_url': self.attachment_url,
            'date': self.test_date.date().isoformat() if self.test_date else None,
            'time': self.test_date.time().strftime('%H:%M') if self.test_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
    
    def __repr__(self):
        return f'<MedicalTest {self.test_name}>'

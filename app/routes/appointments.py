from flask import Blueprint, request
from datetime import datetime
from app import db
from app.models.appointment import Appointment, AppointmentType, AppointmentStatus
from app.utils.response import APIResponse, PaginationHelper
from app.utils.decorators import token_required
from app.utils.errors import ValidationError, NotFoundError

appointments_bp = Blueprint('appointments', __name__, url_prefix='/appointments')


@appointments_bp.route('/', methods=['GET'])
@token_required
def get_appointments(current_user):
    """Get user's appointments with pagination."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        
        query = Appointment.query.filter_by(user_id=current_user.id).order_by(
            Appointment.appointment_date.desc()
        )
        
        items, total = PaginationHelper.paginate_query(query, page, per_page)
        
        return APIResponse.paginated(
            [item.to_dict() for item in items],
            total,
            page,
            per_page
        )
    
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@token_required
def get_appointment(current_user, appointment_id):
    """Get specific appointment."""
    try:
        appointment = Appointment.query.filter_by(
            id=appointment_id,
            user_id=current_user.id
        ).first()
        
        if not appointment:
            raise NotFoundError("Appointment not found")
        
        return APIResponse.success(appointment.to_dict())
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@appointments_bp.route('/', methods=['POST'])
@token_required
def create_appointment(current_user):
    """Create new appointment."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Validate required fields
        if not data.get('appointment_date'):
            raise ValidationError("appointment_date is required")
        
        try:
            appointment_date = datetime.fromisoformat(data['appointment_date'])
        except (ValueError, TypeError):
            raise ValidationError("Invalid appointment_date format (use ISO format)")
        
        appointment = Appointment(
            user_id=current_user.id,
            doctor_name=data.get('doctor_name'),
            appointment_type=data.get('appointment_type', 'consultation'),
            appointment_date=appointment_date,
            reason=data.get('reason'),
            notes=data.get('notes'),
            location=data.get('location'),
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return APIResponse.success(appointment.to_dict(), message="Appointment created", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@token_required
def update_appointment(current_user, appointment_id):
    """Update appointment."""
    try:
        appointment = Appointment.query.filter_by(
            id=appointment_id,
            user_id=current_user.id
        ).first()
        
        if not appointment:
            raise NotFoundError("Appointment not found")
        
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Update fields
        if 'doctor_name' in data:
            appointment.doctor_name = data['doctor_name']
        if 'appointment_type' in data:
            appointment.appointment_type = data['appointment_type']
        if 'appointment_date' in data:
            try:
                appointment.appointment_date = datetime.fromisoformat(data['appointment_date'])
            except (ValueError, TypeError):
                raise ValidationError("Invalid appointment_date format")
        if 'reason' in data:
            appointment.reason = data['reason']
        if 'notes' in data:
            appointment.notes = data['notes']
        if 'status' in data:
            appointment.status = data['status']
        if 'location' in data:
            appointment.location = data['location']
        if 'reminded' in data:
            appointment.reminded = data['reminded']
        
        db.session.commit()
        
        return APIResponse.success(appointment.to_dict(), message="Appointment updated")
    
    except (NotFoundError, ValidationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@appointments_bp.route('/<int:appointment_id>', methods=['DELETE'])
@token_required
def delete_appointment(current_user, appointment_id):
    """Delete appointment."""
    try:
        appointment = Appointment.query.filter_by(
            id=appointment_id,
            user_id=current_user.id
        ).first()
        
        if not appointment:
            raise NotFoundError("Appointment not found")
        
        db.session.delete(appointment)
        db.session.commit()
        
        return APIResponse.success(message="Appointment deleted")
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

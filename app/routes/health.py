from flask import Blueprint, request
from datetime import datetime
from app import db
from app.models.health import HealthMetric, MedicalTest
from app.utils.response import APIResponse, PaginationHelper
from app.utils.decorators import token_required
from app.utils.errors import ValidationError, NotFoundError

health_bp = Blueprint('health', __name__, url_prefix='')


@health_bp.route('/metrics', methods=['GET'])
@token_required
def get_health_metrics(current_user):
    """Get user health metrics."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        
        query = HealthMetric.query.filter_by(user_id=current_user.id).order_by(
            HealthMetric.date_recorded.desc()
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


@health_bp.route('/metrics', methods=['POST'])
@token_required
def create_health_metric(current_user):
    """Create health metric entry."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Parse date_recorded
        date_recorded = data.get('date_recorded')
        if not date_recorded:
            date_recorded = datetime.utcnow()
        else:
            try:
                date_recorded = datetime.fromisoformat(date_recorded)
            except (ValueError, TypeError):
                raise ValidationError("Invalid date_recorded format (use ISO format)")
        
        metric = HealthMetric(
            user_id=current_user.id,
            heart_rate=data.get('heart_rate'),
            blood_pressure_systolic=data.get('blood_pressure', {}).get('systolic'),
            blood_pressure_diastolic=data.get('blood_pressure', {}).get('diastolic'),
            temperature=data.get('temperature'),
            oxygen_saturation=data.get('oxygen_saturation'),
            sleep_hours=data.get('sleep_hours'),
            water_intake=data.get('water_intake'),
            exercise_minutes=data.get('exercise_minutes'),
            notes=data.get('notes'),
            date_recorded=date_recorded,
        )
        
        db.session.add(metric)
        db.session.commit()
        
        return APIResponse.success(metric.to_dict(), message="Health metric recorded", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@health_bp.route('/metrics/<int:metric_id>', methods=['DELETE'])
@token_required
def delete_health_metric(current_user, metric_id):
    """Delete health metric."""
    try:
        metric = HealthMetric.query.filter_by(
            id=metric_id,
            user_id=current_user.id
        ).first()
        
        if not metric:
            raise NotFoundError("Health metric not found")
        
        db.session.delete(metric)
        db.session.commit()
        
        return APIResponse.success(message="Health metric deleted")
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@health_bp.route('/medical-tests', methods=['GET'])
@token_required
def get_medical_tests(current_user):
    """Get user medical tests."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        
        query = MedicalTest.query.filter_by(user_id=current_user.id).order_by(
            MedicalTest.test_date.desc()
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


@health_bp.route('/medical-tests', methods=['POST'])
@token_required
def create_medical_test(current_user):
    """Create medical test entry."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        if not data.get('title'):
            raise ValidationError("title is required")
        
        test_date = data.get('date')
        time_value = data.get('time')
        if not test_date:
            test_date = datetime.utcnow()
        else:
            try:
                if time_value:
                    test_date = datetime.fromisoformat(f"{test_date}T{time_value}")
                else:
                    test_date = datetime.fromisoformat(test_date)
            except (ValueError, TypeError):
                raise ValidationError("Invalid date or time format")
        
        medical_test = MedicalTest(
            user_id=current_user.id,
            title=data['title'],
            subtitle=data.get('subtitle'),
            type=data.get('type'),
            result=data.get('result'),
            notes=data.get('notes'),
            test_date=test_date,
        )
        
        db.session.add(medical_test)
        db.session.commit()
        
        return APIResponse.success(medical_test.to_dict(), message="Medical test recorded", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


def _fetch_user_medical_test(current_user, test_id):
    medical_test = MedicalTest.query.filter_by(
        id=test_id,
        user_id=current_user.id
    ).first()
    if not medical_test:
        raise NotFoundError("Medical test not found")
    return medical_test


@health_bp.route('/medical-tests/<int:test_id>', methods=['GET'])
@token_required
def get_medical_test(current_user, test_id):
    """Get a single medical test by ID."""
    try:
        medical_test = _fetch_user_medical_test(current_user, test_id)
        return APIResponse.success(medical_test.to_dict())
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@health_bp.route('/medicalTests/all/<int:test_id>/', methods=['GET'])
@token_required
def get_medical_test_alias(current_user, test_id):
    """Alias route for legacy frontend medical test detail URL."""
    return get_medical_test(current_user, test_id)


@health_bp.route('/medical-tests/<int:test_id>', methods=['PUT'])
@token_required
def update_medical_test(current_user, test_id):
    """Update medical test entry."""
    try:
        medical_test = _fetch_user_medical_test(current_user, test_id)
        data = request.get_json()

        if not data:
            raise ValidationError("Request body is required")

        if 'title' in data:
            medical_test.title = data['title']
        if 'subtitle' in data:
            medical_test.subtitle = data['subtitle']
        if 'type' in data:
            medical_test.type = data['type']
        if 'result' in data:
            medical_test.result = data['result']
        if 'notes' in data:
            medical_test.notes = data['notes']
        if 'date' in data or 'time' in data:
            date_value = data.get('date')
            time_value = data.get('time')
            try:
                if date_value and time_value:
                    medical_test.test_date = datetime.fromisoformat(f"{date_value}T{time_value}")
                elif date_value:
                    medical_test.test_date = datetime.fromisoformat(date_value)
            except (ValueError, TypeError):
                raise ValidationError("Invalid date or time format")

        db.session.commit()

        return APIResponse.success(medical_test.to_dict(), message="Medical test updated")
    except (NotFoundError, ValidationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@health_bp.route('/medicalTests/all/<int:test_id>/', methods=['PUT'])
@token_required
def update_medical_test_alias(current_user, test_id):
    """Alias route for legacy frontend medical test update URL."""
    return update_medical_test(current_user, test_id)


@health_bp.route('/medical-tests/<int:test_id>', methods=['DELETE'])
@token_required
def delete_medical_test(current_user, test_id):
    """Delete medical test."""
    try:
        medical_test = MedicalTest.query.filter_by(
            id=test_id,
            user_id=current_user.id
        ).first()
        
        if not medical_test:
            raise NotFoundError("Medical test not found")
        
        db.session.delete(medical_test)
        db.session.commit()
        
        return APIResponse.success(message="Medical test deleted")
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

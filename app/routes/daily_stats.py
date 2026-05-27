from flask import Blueprint, request
from datetime import datetime
from app import db
from app.models.health import DailyStat
from app.utils.response import APIResponse
from app.utils.decorators import token_required
from app.utils.errors import ValidationError


daily_stats_bp = Blueprint('daily_stats', __name__, url_prefix='/daily-stats')


@daily_stats_bp.route('/', methods=['GET'])
@token_required
def list_daily_stats(current_user):
    """List daily stats for the authenticated user."""
    try:
        stats = DailyStat.query.filter_by(user_id=current_user.id).order_by(DailyStat.date.desc()).all()
        return APIResponse.success([item.to_dict() for item in stats])
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@daily_stats_bp.route('/', methods=['POST'])
@token_required
def create_daily_stat(current_user):
    """Create a new daily health stat entry."""
    try:
        data = request.get_json()
        if not data:
            raise ValidationError("Request body is required")

        if data.get('sugar_level') is None:
            raise ValidationError("sugar_level is required")

        try:
            entry_date = datetime.fromisoformat(data.get('date')).date() if data.get('date') else datetime.utcnow().date()
        except (TypeError, ValueError):
            raise ValidationError("Invalid date format. Use YYYY-MM-DD.")

        stat = DailyStat(
            user_id=current_user.id,
            date=entry_date,
            sugar_level=float(data.get('sugar_level')),
            blood_pressure_systolic=int(data.get('blood_pressure_systolic')) if data.get('blood_pressure_systolic') is not None else None,
            blood_pressure_diastolic=int(data.get('blood_pressure_diastolic')) if data.get('blood_pressure_diastolic') is not None else None,
            notes=data.get('notes'),
        )

        db.session.add(stat)
        db.session.commit()

        return APIResponse.success(stat.to_dict(), message="Daily stat recorded", status_code=201)
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@daily_stats_bp.route('/summary', methods=['GET'])
@token_required
def get_daily_stats_summary(current_user):
    """Return a summary of daily stat averages and counts."""
    try:
        stats = DailyStat.query.filter_by(user_id=current_user.id).all()
        total = len(stats)
        if total == 0:
            summary = {
                'total_entries': 0,
                'sugar_avg': 0,
                'bp_systolic_avg': 0,
                'bp_diastolic_avg': 0,
            }
        else:
            sugar_avg = sum(s.sugar_level for s in stats) / total
            bp_systolic_avg = sum(s.blood_pressure_systolic or 0 for s in stats if s.blood_pressure_systolic is not None)
            bp_diastolic_avg = sum(s.blood_pressure_diastolic or 0 for s in stats if s.blood_pressure_diastolic is not None)
            bp_systolic_avg = round(bp_systolic_avg / total, 1)
            bp_diastolic_avg = round(bp_diastolic_avg / total, 1)

            summary = {
                'total_entries': total,
                'sugar_avg': round(sugar_avg, 1),
                'bp_systolic_avg': bp_systolic_avg,
                'bp_diastolic_avg': bp_diastolic_avg,
            }

        return APIResponse.success({'summary': summary})
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

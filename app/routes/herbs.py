from flask import Blueprint, request
from app import db
from app.models.herb import Herb
from app.utils.response import APIResponse, PaginationHelper
from app.utils.decorators import token_required, admin_required, optional_token
from app.utils.errors import ValidationError, NotFoundError

herbs_bp = Blueprint('herbs', __name__, url_prefix='/herbs')


@herbs_bp.route('/', methods=['GET'])
@optional_token
def get_herbs(current_user):
    """Get all approved herbs with pagination."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        search = request.args.get('search', '').strip()
        
        query = Herb.query.filter_by(is_approved=True)
        
        if search:
            query = query.filter(
                (Herb.name.ilike(f'%{search}%')) |
                (Herb.scientific_name.ilike(f'%{search}%')) |
                (Herb.description.ilike(f'%{search}%'))
            )
        
        query = query.order_by(Herb.name)
        items, total = PaginationHelper.paginate_query(query, page, per_page)
        
        return APIResponse.paginated(
            [item.to_dict() for item in items],
            total,
            page,
            per_page
        )
    
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@herbs_bp.route('/<int:herb_id>', methods=['GET'])
@optional_token
def get_herb(current_user, herb_id):
    """Get herb details."""
    try:
        herb = Herb.query.get(herb_id)
        
        if not herb or not herb.is_approved:
            raise NotFoundError("Herb not found")
        
        return APIResponse.success(herb.to_dict())
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@herbs_bp.route('/', methods=['POST'])
@admin_required
def create_herb(current_user):
    """Create herb (admin only)."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        if not data.get('name'):
            raise ValidationError("name is required")
        
        # Check if herb already exists
        if Herb.query.filter_by(name=data['name']).first():
            raise ValidationError("Herb already exists")
        
        herb = Herb(
            name=data['name'],
            scientific_name=data.get('scientific_name'),
            description=data.get('description'),
            benefits=data.get('benefits', []),
            side_effects=data.get('side_effects', []),
            uses=data.get('uses', []),
            dosage=data.get('dosage'),
            origin=data.get('origin'),
            image_url=data.get('image_url'),
            is_approved=data.get('is_approved', False),
        )
        
        db.session.add(herb)
        db.session.commit()
        
        return APIResponse.success(herb.to_dict(), message="Herb created", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@herbs_bp.route('/<int:herb_id>', methods=['PUT'])
@admin_required
def update_herb(current_user, herb_id):
    """Update herb (admin only)."""
    try:
        herb = Herb.query.get(herb_id)
        
        if not herb:
            raise NotFoundError("Herb not found")
        
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Update fields
        if 'name' in data:
            herb.name = data['name']
        if 'scientific_name' in data:
            herb.scientific_name = data['scientific_name']
        if 'description' in data:
            herb.description = data['description']
        if 'benefits' in data:
            herb.benefits = data['benefits']
        if 'side_effects' in data:
            herb.side_effects = data['side_effects']
        if 'uses' in data:
            herb.uses = data['uses']
        if 'dosage' in data:
            herb.dosage = data['dosage']
        if 'origin' in data:
            herb.origin = data['origin']
        if 'image_url' in data:
            herb.image_url = data['image_url']
        if 'is_approved' in data:
            herb.is_approved = data['is_approved']
        
        db.session.commit()
        
        return APIResponse.success(herb.to_dict(), message="Herb updated")
    
    except (NotFoundError, ValidationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@herbs_bp.route('/<int:herb_id>', methods=['DELETE'])
@admin_required
def delete_herb(current_user, herb_id):
    """Delete herb (admin only)."""
    try:
        herb = Herb.query.get(herb_id)
        
        if not herb:
            raise NotFoundError("Herb not found")
        
        db.session.delete(herb)
        db.session.commit()
        
        return APIResponse.success(message="Herb deleted")
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

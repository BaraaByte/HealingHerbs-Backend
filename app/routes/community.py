from flask import Blueprint, request
from datetime import datetime
from app import db
from app.models.community import Recipe, Question, Answer, Comment, Vote, ContentStatus
from app.models.herb import Herb
from app.utils.response import APIResponse, PaginationHelper
from app.utils.decorators import token_required, optional_token
from app.utils.errors import ValidationError, NotFoundError, AuthorizationError

community_bp = Blueprint('community', __name__, url_prefix='')


# Recipe endpoints
@community_bp.route('/recipes', methods=['GET'])
@optional_token
def get_recipes(current_user):
    """Get all published recipes."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        search = request.args.get('search', '').strip()
        
        query = Recipe.query.filter_by(status=ContentStatus.PUBLISHED).order_by(
            Recipe.created_at.desc()
        )
        
        if search:
            query = query.filter(
                (Recipe.title.ilike(f'%{search}%')) |
                (Recipe.description.ilike(f'%{search}%'))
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


@community_bp.route('/recipes/<int:recipe_id>', methods=['GET'])
@optional_token
def get_recipe(current_user, recipe_id):
    """Get recipe details."""
    try:
        recipe = Recipe.query.get(recipe_id)
        
        if not recipe or recipe.status != ContentStatus.PUBLISHED:
            raise NotFoundError("Recipe not found")
        
        # Increment view count
        recipe.views_count += 1
        db.session.commit()
        
        return APIResponse.success(recipe.to_dict())
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/stories', methods=['GET'])
@optional_token
def get_stories(current_user):
    """Get community story cards for herbal content."""
    try:
        herbs = Herb.query.filter_by(is_approved=True).order_by(Herb.name).limit(6).all()
        stories = []

        if herbs:
            for index, herb in enumerate(herbs, start=1):
                stories.append({
                    'id': index,
                    'herb': herb.id,
                    'title': herb.name,
                    'short_description': herb.description[:120] if herb.description else f'قصة عشبة {herb.name}',
                    'story': herb.description or f'تعرف على فوائد عشبة {herb.name} واستخداماتها الصحية.',
                    'image_url': herb.image_url or 'https://via.placeholder.com/640x360?text=' + herb.name,
                })
        else:
            stories = [
                {
                    'id': 1,
                    'herb': 1,
                    'title': 'قصة النعناع الشافية',
                    'short_description': 'اكتشف كيف استخدمت الشعوب النعناع في علاج مشاكل الهضم.',
                    'story': 'النعناع كان دواءً تقليدياً لتهدئة المعدة وتحسين الهضم. استخدمته الأجيال لتحضير شاي صحي ومهدئ.',
                    'image_url': 'https://via.placeholder.com/640x360?text=Mint',
                }
            ]

        return APIResponse.success(stories)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/recipes', methods=['POST'])
@token_required
def create_recipe(current_user):
    """Create recipe."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        if not data.get('title'):
            raise ValidationError("title is required")
        
        recipe = Recipe(
            author_id=current_user.id,
            title=data['title'],
            description=data.get('description'),
            ingredients=data.get('ingredients', []),
            instructions=data.get('instructions', []),
            benefits=data.get('benefits', []),
            image_url=data.get('image_url'),
            status=ContentStatus.DRAFT,
        )
        
        db.session.add(recipe)
        db.session.commit()
        
        return APIResponse.success(recipe.to_dict(), message="Recipe created", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/recipes/<int:recipe_id>', methods=['PUT'])
@token_required
def update_recipe(current_user, recipe_id):
    """Update recipe."""
    try:
        recipe = Recipe.query.get(recipe_id)
        
        if not recipe:
            raise NotFoundError("Recipe not found")
        
        if recipe.author_id != current_user.id:
            raise AuthorizationError("You can only edit your own recipes")
        
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        # Update fields
        if 'title' in data:
            recipe.title = data['title']
        if 'description' in data:
            recipe.description = data['description']
        if 'ingredients' in data:
            recipe.ingredients = data['ingredients']
        if 'instructions' in data:
            recipe.instructions = data['instructions']
        if 'benefits' in data:
            recipe.benefits = data['benefits']
        if 'image_url' in data:
            recipe.image_url = data['image_url']
        if 'status' in data:
            recipe.status = data['status']
        
        db.session.commit()
        
        return APIResponse.success(recipe.to_dict(), message="Recipe updated")
    
    except (NotFoundError, ValidationError, AuthorizationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/recipes/<int:recipe_id>', methods=['DELETE'])
@token_required
def delete_recipe(current_user, recipe_id):
    """Delete recipe."""
    try:
        recipe = Recipe.query.get(recipe_id)
        
        if not recipe:
            raise NotFoundError("Recipe not found")
        
        if recipe.author_id != current_user.id:
            raise AuthorizationError("You can only delete your own recipes")
        
        db.session.delete(recipe)
        db.session.commit()
        
        return APIResponse.success(message="Recipe deleted")
    
    except (NotFoundError, AuthorizationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


# Question endpoints
@community_bp.route('/questions', methods=['GET'])
@optional_token
def get_questions(current_user):
    """Get all published questions."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        search = request.args.get('search', '').strip()
        
        query = Question.query.filter_by(status=ContentStatus.PUBLISHED).order_by(
            Question.created_at.desc()
        )
        
        if search:
            query = query.filter(Question.title.ilike(f'%{search}%'))
        
        items, total = PaginationHelper.paginate_query(query, page, per_page)
        
        return APIResponse.paginated(
            [item.to_dict() for item in items],
            total,
            page,
            per_page
        )
    
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/questions/<int:question_id>', methods=['GET'])
@optional_token
def get_question(current_user, question_id):
    """Get question details with answers."""
    try:
        question = Question.query.get(question_id)
        
        if not question or question.status != ContentStatus.PUBLISHED:
            raise NotFoundError("Question not found")
        
        question.views_count += 1
        db.session.commit()
        
        data = question.to_dict()
        data['answers'] = [answer.to_dict() for answer in question.answers]
        
        return APIResponse.success(data)
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/questions/<int:question_id>/answers', methods=['GET'])
@optional_token
def get_question_answers(current_user, question_id):
    """Get answers for a specific question."""
    try:
        question = Question.query.get(question_id)
        
        if not question or question.status != ContentStatus.PUBLISHED:
            raise NotFoundError("Question not found")
        
        return APIResponse.success([answer.to_dict() for answer in question.answers])
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/questions', methods=['POST'])
@token_required
def create_question(current_user):
    """Create question."""
    try:
        data = request.get_json()
        
        if not data:
            raise ValidationError("Request body is required")
        
        if not data.get('title') or not data.get('content'):
            raise ValidationError("title and content are required")
        
        question = Question(
            author_id=current_user.id,
            title=data['title'],
            content=data['content'],
            tags=data.get('tags', []),
        )
        
        db.session.add(question)
        db.session.commit()
        
        return APIResponse.success(question.to_dict(), message="Question created", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


# Answer endpoints
@community_bp.route('/questions/<int:question_id>/answers', methods=['POST'])
@token_required
def create_answer(current_user, question_id):
    """Create answer to a question."""
    try:
        question = Question.query.get(question_id)
        
        if not question:
            raise NotFoundError("Question not found")
        
        data = request.get_json()
        
        if not data or not data.get('content'):
            raise ValidationError("content is required")
        
        answer = Answer(
            question_id=question_id,
            author_id=current_user.id,
            content=data['content'],
        )
        
        db.session.add(answer)
        db.session.commit()
        
        return APIResponse.success(answer.to_dict(), message="Answer created", status_code=201)
    
    except (NotFoundError, ValidationError) as e:
        return APIResponse.error(str(e), status_code=e.status_code)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@community_bp.route('/recipes/<int:recipe_id>/like', methods=['POST'])
@token_required
def like_recipe(current_user, recipe_id):
    """Like a recipe."""
    try:
        recipe = Recipe.query.get(recipe_id)
        
        if not recipe:
            raise NotFoundError("Recipe not found")
        
        recipe.likes_count += 1
        db.session.commit()
        
        return APIResponse.success(message="Recipe liked")
    
    except NotFoundError as e:
        return APIResponse.error(str(e), status_code=404)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

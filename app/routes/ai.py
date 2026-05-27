from flask import Blueprint, request
import requests
import os
from app import db
from app.models.chat import ChatHistory, MessageRole
from app.utils.response import APIResponse, PaginationHelper
from app.utils.decorators import token_required
from app.utils.errors import ValidationError, ServerError

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')


def get_ai_response(user_message, user_context):
    """Get response from OpenRouter AI."""
    try:
        api_key = os.getenv('OPENROUTER_API_KEY')
        model = os.getenv('AI_MODEL', 'meta-llama/llama-3-70b-instruct')
        
        if not api_key:
            raise ServerError("AI service is not configured")
        
        # Build context prompt
        context_prompt = f"""You are a helpful health and herbal medicine assistant. 
        You have knowledge about:
        - Herbal remedies and their benefits
        - Health tracking and wellness
        - General health information
        - Nutritional advice
        
        User Health Context:
        - Age: {user_context.get('age', 'Unknown')}
        - Height: {user_context.get('height', 'Unknown')} cm
        - Weight: {user_context.get('weight', 'Unknown')} kg
        
        Please provide helpful, accurate information based on the user's question.
        Always recommend consulting a doctor for serious health concerns."""
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": context_prompt},
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.7,
                "max_tokens": 1000,
            },
            timeout=30
        )
        
        if response.status_code != 200:
            raise ServerError(f"AI service error: {response.status_code}")
        
        data = response.json()
        return data['choices'][0]['message']['content']
    
    except requests.exceptions.RequestException as e:
        raise ServerError(f"Failed to connect to AI service: {str(e)}")
    except (KeyError, ValueError) as e:
        raise ServerError(f"Invalid AI service response: {str(e)}")


@ai_bp.route('/chat', methods=['GET'])
@token_required
def get_chat_history(current_user):
    """Get user chat history."""
    try:
        page, per_page = PaginationHelper.get_pagination_params(request)
        
        query = ChatHistory.query.filter_by(user_id=current_user.id).order_by(
            ChatHistory.created_at.desc()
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


@ai_bp.route('/history', methods=['GET'])
@token_required
def get_chat_history_alias(current_user):
    """Alias for the frontend AI history endpoint."""
    return get_chat_history(current_user)


@ai_bp.route('/chat', methods=['POST'])
@token_required
def send_chat_message(current_user):
    """Send message to AI chatbot."""
    try:
        data = request.get_json()
        
        if not data or not data.get('message'):
            raise ValidationError("message is required")
        
        user_message = data['message'].strip()
        
        if len(user_message) > 5000:
            raise ValidationError("Message is too long (max 5000 characters)")
        
        # Save user message
        user_chat = ChatHistory(
            user_id=current_user.id,
            role=MessageRole.USER,
            content=user_message,
            context_data={
                'age': current_user.age,
                'height': current_user.height,
                'weight': current_user.weight,
            }
        )
        db.session.add(user_chat)
        db.session.commit()
        
        # Get AI response
        try:
            ai_response = get_ai_response(user_message, {
                'age': current_user.age,
                'height': current_user.height,
                'weight': current_user.weight,
            })
        except ServerError as e:
            return APIResponse.error(str(e), status_code=503)
        
        # Save AI response
        ai_chat = ChatHistory(
            user_id=current_user.id,
            role=MessageRole.ASSISTANT,
            content=ai_response,
        )
        db.session.add(ai_chat)
        db.session.commit()
        
        return APIResponse.success({
            'user_message': user_chat.to_dict(),
            'ai_response': ai_chat.to_dict(),
        }, message="Message processed", status_code=201)
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except ServerError as e:
        return APIResponse.error(str(e), status_code=503)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)


@ai_bp.route('/chat/<int:chat_id>', methods=['DELETE'])
@token_required
def delete_chat_message(current_user, chat_id):
    """Delete chat message."""
    try:
        chat = ChatHistory.query.filter_by(
            id=chat_id,
            user_id=current_user.id
        ).first()
        
        if not chat:
            raise ValidationError("Chat message not found")
        
        db.session.delete(chat)
        db.session.commit()
        
        return APIResponse.success(message="Message deleted")
    
    except ValidationError as e:
        return APIResponse.error(str(e), status_code=400)
    except Exception as e:
        return APIResponse.error(str(e), status_code=500)

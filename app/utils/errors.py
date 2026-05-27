from flask import jsonify
from werkzeug.exceptions import HTTPException


class APIError(Exception):
    """Base API error class."""
    
    def __init__(self, message, status_code=400, error_code=None):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'API_ERROR'
    
    def to_dict(self):
        return {
            'status': False,
            'message': self.message,
            'error_code': self.error_code,
        }


class ValidationError(APIError):
    """Validation error."""
    def __init__(self, message, status_code=400):
        super().__init__(message, status_code, 'VALIDATION_ERROR')


class AuthenticationError(APIError):
    """Authentication error."""
    def __init__(self, message="Unauthorized", status_code=401):
        super().__init__(message, status_code, 'AUTHENTICATION_ERROR')


class AuthorizationError(APIError):
    """Authorization error."""
    def __init__(self, message="Forbidden", status_code=403):
        super().__init__(message, status_code, 'AUTHORIZATION_ERROR')


class NotFoundError(APIError):
    """Resource not found error."""
    def __init__(self, message="Resource not found", status_code=404):
        super().__init__(message, status_code, 'NOT_FOUND')


class ConflictError(APIError):
    """Conflict error (e.g., duplicate resource)."""
    def __init__(self, message="Resource already exists", status_code=409):
        super().__init__(message, status_code, 'CONFLICT')


class ServerError(APIError):
    """Server error."""
    def __init__(self, message="Internal server error", status_code=500):
        super().__init__(message, status_code, 'SERVER_ERROR')


def register_error_handlers(app):
    """Register error handlers for the Flask app."""
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        return jsonify(error.to_dict()), error.status_code
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        return jsonify({
            'status': False,
            'message': error.description or str(error),
            'error_code': 'HTTP_ERROR',
        }), error.code
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'status': False,
            'message': 'Internal server error',
            'error_code': 'SERVER_ERROR',
        }), 500
    
    @app.errorhandler(404)
    def handle_404(error):
        return jsonify({
            'status': False,
            'message': 'Endpoint not found',
            'error_code': 'NOT_FOUND',
        }), 404

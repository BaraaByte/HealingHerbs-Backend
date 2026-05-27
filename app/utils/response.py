from flask import jsonify, request
from functools import wraps
from datetime import datetime


class APIResponse:
    """Standardized API response formatter."""
    
    @staticmethod
    def success(data=None, message="Success", status_code=200):
        """Return successful response."""
        response = {
            'status': True,
            'message': message,
        }
        if data is not None:
            response['data'] = data
        return jsonify(response), status_code
    
    @staticmethod
    def error(message="Error", error_code=None, data=None, status_code=400):
        """Return error response."""
        response = {
            'status': False,
            'message': message,
        }
        if error_code:
            response['error_code'] = error_code
        if data:
            response['data'] = data
        return jsonify(response), status_code
    
    @staticmethod
    def paginated(items, total, page, per_page, status_code=200):
        """Return paginated response."""
        return jsonify({
            'status': True,
            'data': items,
            'pagination': {
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page,
            }
        }), status_code


class PaginationHelper:
    """Helper for pagination."""
    
    @staticmethod
    def get_pagination_params(request, max_per_page=100):
        """Extract and validate pagination parameters."""
        try:
            page = max(1, int(request.args.get('page', 1)))
            per_page = min(max_per_page, max(1, int(request.args.get('per_page', 20))))
            return page, per_page
        except (ValueError, TypeError):
            return 1, 20
    
    @staticmethod
    def paginate_query(query, page, per_page):
        """Apply pagination to a query."""
        paginated = query.paginate(page=page, per_page=per_page, error_out=False)
        return paginated.items, paginated.total

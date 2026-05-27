# Routes package
from .auth import auth_bp
from .appointments import appointments_bp
from .herbs import herbs_bp
from .community import community_bp
from .ai import ai_bp
from .health import health_bp
from .daily_stats import daily_stats_bp
from .reports import reports_bp

__all__ = [
    'auth_bp',
    'appointments_bp',
    'herbs_bp',
    'community_bp',
    'ai_bp',
    'health_bp',
    'daily_stats_bp',
    'reports_bp',
]

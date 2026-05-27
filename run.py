import os
from dotenv import load_dotenv
from app import create_app, db
from app.models import (
    User, TokenBlacklist, Appointment, Herb, Recipe, Question, Answer, Comment, Vote,
    ChatHistory, HealthMetric, MedicalTest
)

load_dotenv()

app = create_app(os.getenv('FLASK_ENV', 'development'))


@app.shell_context_processor
def make_shell_context():
    """Make models available in Flask shell."""
    return {
        'db': db,
        'User': User,
        'TokenBlacklist': TokenBlacklist,
        'Appointment': Appointment,
        'Herb': Herb,
        'Recipe': Recipe,
        'Question': Question,
        'Answer': Answer,
        'Comment': Comment,
        'Vote': Vote,
        'ChatHistory': ChatHistory,
        'HealthMetric': HealthMetric,
        'MedicalTest': MedicalTest,
    }


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=os.getenv('FLASK_ENV') == 'development'
    )

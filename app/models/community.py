from datetime import datetime
from app import db
import enum


class ContentStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    FLAGGED = "flagged"
    REJECTED = "rejected"


class Recipe(db.Model):
    __tablename__ = 'recipes'
    
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text)
    ingredients = db.Column(db.JSON)  # Array of ingredients
    instructions = db.Column(db.JSON)  # Array of steps
    benefits = db.Column(db.JSON)  # Array of benefits
    image_url = db.Column(db.String(500))
    
    status = db.Column(db.Enum(ContentStatus), default=ContentStatus.DRAFT)
    moderation_notes = db.Column(db.Text)
    
    views_count = db.Column(db.Integer, default=0)
    likes_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    comments = db.relationship('Comment', backref='recipe', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_author=True):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'ingredients': self.ingredients or [],
            'instructions': self.instructions or [],
            'benefits': self.benefits or [],
            'image_url': self.image_url,
            'status': self.status.value if self.status else None,
            'views_count': self.views_count,
            'likes_count': self.likes_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_author:
            data['author'] = self.author.to_dict() if self.author else None
        return data
    
    def __repr__(self):
        return f'<Recipe {self.title}>'


class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    tags = db.Column(db.JSON)  # Array of tags
    
    status = db.Column(db.Enum(ContentStatus), default=ContentStatus.PUBLISHED)
    
    views_count = db.Column(db.Integer, default=0)
    likes_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    answers = db.relationship('Answer', backref='question', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_author=True):
        data = {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'tags': self.tags or [],
            'status': self.status.value if self.status else None,
            'views_count': self.views_count,
            'likes_count': self.likes_count,
            'answers_count': len(self.answers),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_author:
            data['author'] = self.author.to_dict() if self.author else None
        return data
    
    def __repr__(self):
        return f'<Question {self.title}>'


class Answer(db.Model):
    __tablename__ = 'answers'
    
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False, index=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    
    is_accepted = db.Column(db.Boolean, default=False)
    likes_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    comments = db.relationship('Comment', backref='answer', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self, include_author=True):
        data = {
            'id': self.id,
            'content': self.content,
            'is_accepted': self.is_accepted,
            'likes_count': self.likes_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_author:
            data['author'] = self.author.to_dict() if self.author else None
        return data
    
    def __repr__(self):
        return f'<Answer {self.id}>'


class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    
    # Polymorphic relationship (can be on recipe or answer)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), index=True)
    answer_id = db.Column(db.Integer, db.ForeignKey('answers.id'), index=True)
    
    likes_count = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_author=True):
        data = {
            'id': self.id,
            'content': self.content,
            'likes_count': self.likes_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_author:
            data['author'] = self.author.to_dict() if self.author else None
        return data
    
    def __repr__(self):
        return f'<Comment {self.id}>'


class Vote(db.Model):
    __tablename__ = 'votes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Polymorphic - can vote on questions or answers
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), index=True)
    answer_id = db.Column(db.Integer, db.ForeignKey('answers.id'), index=True)
    
    vote_type = db.Column(db.String(10))  # 'up' or 'down'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        db.UniqueConstraint('user_id', 'question_id', name='_user_question_vote'),
        db.UniqueConstraint('user_id', 'answer_id', name='_user_answer_vote'),
    )
    
    def __repr__(self):
        return f'<Vote {self.user_id} - {self.vote_type}>'

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import JSON
from src.models.user import db

class Question(db.Model):
    __tablename__ = 'questions'
    
    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.Text, nullable=False)
    level = db.Column(db.String(10), nullable=False)  # A0, A1, A2, B1, B2, C1
    skill_type = db.Column(db.String(50), nullable=False)  # grammar, vocabulary, reading, listening, speaking, writing
    topic = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.Integer, default=1)  # 1-5 scale
    question_type = db.Column(db.String(50), default='multiple_choice')
    options = db.Column(JSON)  # For multiple choice questions
    correct_answer = db.Column(db.Text)
    explanation = db.Column(db.Text)
    tips = db.Column(db.Text)
    audio_url = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    tags = db.Column(JSON, default=list)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    user_progress = db.relationship('UserProgress', backref='question', lazy='dynamic')
    
    def __repr__(self):
        return f'<Question {self.id}: {self.question_text[:50]}...>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'question_text': self.question_text,
            'level': self.level,
            'skill_type': self.skill_type,
            'topic': self.topic,
            'difficulty': self.difficulty,
            'question_type': self.question_type,
            'options': self.options,
            'correct_answer': self.correct_answer,
            'explanation': self.explanation,
            'tips': self.tips,
            'audio_url': self.audio_url,
            'image_url': self.image_url,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }

class UserProgress(db.Model):
    __tablename__ = 'user_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions.id'), nullable=False)
    is_correct = db.Column(db.Boolean)
    user_answer = db.Column(db.Text)
    time_spent = db.Column(db.Integer)  # in seconds
    attempts_count = db.Column(db.Integer, default=1)
    last_attempt_at = db.Column(db.DateTime, default=datetime.utcnow)
    next_review_date = db.Column(db.DateTime)
    ease_factor = db.Column(db.Float, default=2.5)  # For spaced repetition
    interval_days = db.Column(db.Integer, default=1)
    repetitions = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (db.UniqueConstraint('user_id', 'question_id', name='unique_user_question'),)
    
    def __repr__(self):
        return f'<UserProgress {self.user_id}-{self.question_id}: {self.is_correct}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'question_id': self.question_id,
            'is_correct': self.is_correct,
            'user_answer': self.user_answer,
            'time_spent': self.time_spent,
            'attempts_count': self.attempts_count,
            'last_attempt_at': self.last_attempt_at.isoformat() if self.last_attempt_at else None,
            'next_review_date': self.next_review_date.isoformat() if self.next_review_date else None,
            'ease_factor': self.ease_factor,
            'interval_days': self.interval_days,
            'repetitions': self.repetitions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class LearningSession(db.Model):
    __tablename__ = 'learning_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_type = db.Column(db.String(50), nullable=False)  # daily_practice, review, test, custom
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    questions_attempted = db.Column(db.Integer, default=0)
    questions_correct = db.Column(db.Integer, default=0)
    total_points_earned = db.Column(db.Integer, default=0)
    session_data = db.Column(JSON, default=dict)  # Store additional session info
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<LearningSession {self.id}: {self.session_type}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_type': self.session_type,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'questions_attempted': self.questions_attempted,
            'questions_correct': self.questions_correct,
            'total_points_earned': self.total_points_earned,
            'session_data': self.session_data,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Flashcard(db.Model):
    __tablename__ = 'flashcards'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    front_text = db.Column(db.Text, nullable=False)
    back_text = db.Column(db.Text, nullable=False)
    card_type = db.Column(db.String(50), default='vocabulary')  # vocabulary, grammar, idiom
    level = db.Column(db.String(10), nullable=False)
    audio_url = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    ease_factor = db.Column(db.Float, default=2.5)
    interval_days = db.Column(db.Integer, default=1)
    repetitions = db.Column(db.Integer, default=0)
    next_review_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<Flashcard {self.id}: {self.front_text[:30]}...>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'front_text': self.front_text,
            'back_text': self.back_text,
            'card_type': self.card_type,
            'level': self.level,
            'audio_url': self.audio_url,
            'image_url': self.image_url,
            'ease_factor': self.ease_factor,
            'interval_days': self.interval_days,
            'repetitions': self.repetitions,
            'next_review_date': self.next_review_date.isoformat() if self.next_review_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }

class IrregularVerb(db.Model):
    __tablename__ = 'irregular_verbs'
    
    id = db.Column(db.Integer, primary_key=True)
    base_form = db.Column(db.String(100), nullable=False)
    past_simple = db.Column(db.String(100), nullable=False)
    past_participle = db.Column(db.String(100), nullable=False)
    vietnamese_meaning = db.Column(db.Text, nullable=False)
    example_sentence = db.Column(db.Text)
    pronunciation_base = db.Column(db.String(200))
    pronunciation_past = db.Column(db.String(200))
    pronunciation_participle = db.Column(db.String(200))
    frequency_level = db.Column(db.Integer, default=1)  # 1: most common (100), 2: extended (360)
    category = db.Column(db.String(50))  # strong, weak, mixed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<IrregularVerb {self.base_form}-{self.past_simple}-{self.past_participle}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'base_form': self.base_form,
            'past_simple': self.past_simple,
            'past_participle': self.past_participle,
            'vietnamese_meaning': self.vietnamese_meaning,
            'example_sentence': self.example_sentence,
            'pronunciation_base': self.pronunciation_base,
            'pronunciation_past': self.pronunciation_past,
            'pronunciation_participle': self.pronunciation_participle,
            'frequency_level': self.frequency_level,
            'category': self.category,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active
        }


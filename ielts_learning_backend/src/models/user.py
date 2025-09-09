from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import JSON

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255))
    current_level = db.Column(db.String(10), default='A0')
    target_level = db.Column(db.String(10), default='B2')
    daily_goal = db.Column(db.Integer, default=10)
    streak_count = db.Column(db.Integer, default=0)
    last_activity_date = db.Column(db.Date)
    total_points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    preferences = db.Column(JSON, default=dict)
    
    # API Keys for AI services
    gemini_api_key = db.Column(db.String(500))
    openai_api_key = db.Column(db.String(500))
    
    # Relationships
    user_progress = db.relationship('UserProgress', backref='user', lazy='dynamic')
    learning_sessions = db.relationship('LearningSession', backref='user', lazy='dynamic')
    flashcards = db.relationship('Flashcard', backref='user', lazy='dynamic')
    writing_assessments = db.relationship('WritingAssessment', backref='user', lazy='dynamic')
    speaking_assessments = db.relationship('SpeakingAssessment', backref='user', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def update_streak(self):
        """Update user's learning streak"""
        today = date.today()
        
        if self.last_activity_date:
            days_diff = (today - self.last_activity_date).days
            
            if days_diff == 1:
                # Consecutive day
                self.streak_count += 1
            elif days_diff > 1:
                # Streak broken
                self.streak_count = 1
            # If days_diff == 0, same day, no change to streak
        else:
            # First activity
            self.streak_count = 1
        
        self.last_activity_date = today
    
    def add_points(self, points):
        """Add points to user's total"""
        self.total_points += points
    
    def to_dict(self, include_sensitive=False):
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'current_level': self.current_level,
            'target_level': self.target_level,
            'daily_goal': self.daily_goal,
            'streak_count': self.streak_count,
            'last_activity_date': self.last_activity_date.isoformat() if self.last_activity_date else None,
            'total_points': self.total_points,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active,
            'preferences': self.preferences
        }
        
        if include_sensitive:
            data.update({
                'has_gemini_api_key': bool(self.gemini_api_key),
                'has_openai_api_key': bool(self.openai_api_key)
            })
        
        return data

class WritingAssessment(db.Model):
    __tablename__ = 'writing_assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    user_essay = db.Column(db.Text, nullable=False)
    ai_feedback = db.Column(JSON)  # Structured feedback from AI
    band_score = db.Column(db.Float)  # IELTS band score 1.0-9.0
    criteria_scores = db.Column(JSON)  # Task Achievement, Coherence, Lexical Resource, Grammar
    improvement_suggestions = db.Column(db.Text)
    word_count = db.Column(db.Integer)
    time_spent = db.Column(db.Integer)  # in minutes
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<WritingAssessment {self.id}: Band {self.band_score}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'prompt': self.prompt,
            'user_essay': self.user_essay,
            'ai_feedback': self.ai_feedback,
            'band_score': self.band_score,
            'criteria_scores': self.criteria_scores,
            'improvement_suggestions': self.improvement_suggestions,
            'word_count': self.word_count,
            'time_spent': self.time_spent,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class SpeakingAssessment(db.Model):
    __tablename__ = 'speaking_assessments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    audio_file_path = db.Column(db.String(500))
    transcription = db.Column(db.Text)
    pronunciation_score = db.Column(db.Float)  # 0-100
    fluency_score = db.Column(db.Float)
    accuracy_score = db.Column(db.Float)
    ai_feedback = db.Column(JSON)
    band_score = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<SpeakingAssessment {self.id}: Band {self.band_score}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'prompt': self.prompt,
            'audio_file_path': self.audio_file_path,
            'transcription': self.transcription,
            'pronunciation_score': self.pronunciation_score,
            'fluency_score': self.fluency_score,
            'accuracy_score': self.accuracy_score,
            'ai_feedback': self.ai_feedback,
            'band_score': self.band_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

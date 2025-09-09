import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from src.config import config
from src.models.user import db
from src.models.question import Question, UserProgress, LearningSession, Flashcard, IrregularVerb
from src.routes.user import user_bp
from src.routes.auth import auth_bp, check_if_token_revoked
from src.routes.questions import questions_bp
from src.routes.ai import ai_bp
from src.routes.speech import speech_bp

def create_app(config_name='development'):
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Enable CORS for all routes
    CORS(app, origins="*", supports_credentials=True)
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize JWT
    jwt = JWTManager(app)
    jwt.token_in_blocklist_loader(check_if_token_revoked)
    
    # Register blueprints
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(questions_bp, url_prefix='/api/questions')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')
    app.register_blueprint(speech_bp, url_prefix='/api/speech')
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Seed initial data if needed
        if Question.query.count() == 0:
            seed_initial_data()
    
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve(path):
        static_folder_path = app.static_folder
        if static_folder_path is None:
            return "Static folder not configured", 404

        if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
            return send_from_directory(static_folder_path, path)
        else:
            index_path = os.path.join(static_folder_path, 'index.html')
            if os.path.exists(index_path):
                return send_from_directory(static_folder_path, 'index.html')
            else:
                return "index.html not found", 404
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {'status': 'healthy', 'message': 'IELTS Learning Backend API is running'}, 200
    
    return app

def seed_initial_data():
    """Seed initial data for development"""
    try:
        # Sample questions for A0-A1 level
        sample_questions = [
            {
                'question_text': 'He often ______ coffee in the morning.',
                'level': 'A1',
                'skill_type': 'grammar',
                'topic': 'Present Simple',
                'difficulty': 2,
                'options': ['drink', 'drinks', 'is drinking', 'drank'],
                'correct_answer': 'drinks',
                'explanation': 'Đây là thì Hiện tại đơn vì có trạng từ "often". Công thức là S + Vs/es với chủ ngữ là "He".',
                'tips': 'Thấy "often" (thường xuyên) -> dấu hiệu của thói quen -> chọn Hiện tại đơn.',
                'tags': ['present_simple', 'habitual_actions']
            },
            {
                'question_text': 'Look! The children ______ in the yard.',
                'level': 'A1',
                'skill_type': 'grammar',
                'topic': 'Present Continuous',
                'difficulty': 2,
                'options': ['play', 'played', 'are playing', 'have played'],
                'correct_answer': 'are playing',
                'explanation': 'Đây là thì Hiện tại tiếp diễn vì có từ cảm thán "Look!". Công thức là S + am/is/are + V-ing.',
                'tips': 'Thấy "Look!" hoặc "Listen!" -> dấu hiệu hành động đang xảy ra -> chọn Hiện tại tiếp diễn.',
                'tags': ['present_continuous', 'ongoing_actions']
            },
            {
                'question_text': 'What is the meaning of "beautiful"?',
                'level': 'A1',
                'skill_type': 'vocabulary',
                'topic': 'Adjectives',
                'difficulty': 1,
                'options': ['xấu', 'đẹp', 'to', 'nhỏ'],
                'correct_answer': 'đẹp',
                'explanation': '"Beautiful" có nghĩa là đẹp, được dùng để miêu tả vẻ đẹp của người hoặc vật.',
                'tips': 'Beautiful = đẹp. Ví dụ: She is beautiful (Cô ấy đẹp).',
                'tags': ['adjectives', 'basic_vocabulary']
            },
            {
                'question_text': 'I ______ to school yesterday.',
                'level': 'A2',
                'skill_type': 'grammar',
                'topic': 'Past Simple',
                'difficulty': 2,
                'options': ['go', 'goes', 'went', 'going'],
                'correct_answer': 'went',
                'explanation': 'Đây là thì Quá khứ đơn vì có "yesterday". "Go" có dạng quá khứ bất quy tắc là "went".',
                'tips': 'Thấy "yesterday", "last week", "ago" -> dấu hiệu của Quá khứ đơn.',
                'tags': ['past_simple', 'irregular_verbs']
            },
            {
                'question_text': 'She ______ English for 3 years.',
                'level': 'B1',
                'skill_type': 'grammar',
                'topic': 'Present Perfect',
                'difficulty': 3,
                'options': ['learns', 'learned', 'has learned', 'is learning'],
                'correct_answer': 'has learned',
                'explanation': 'Đây là thì Hiện tại hoàn thành vì có "for 3 years". Công thức là S + have/has + V3.',
                'tips': 'Thấy "for", "since", "already", "yet" -> dấu hiệu của Hiện tại hoàn thành.',
                'tags': ['present_perfect', 'duration']
            }
        ]
        
        for q_data in sample_questions:
            question = Question(**q_data)
            db.session.add(question)
        
        # Sample irregular verbs
        sample_verbs = [
            {
                'base_form': 'go',
                'past_simple': 'went',
                'past_participle': 'gone',
                'vietnamese_meaning': 'đi',
                'example_sentence': 'I go to school every day.',
                'frequency_level': 1,
                'category': 'strong'
            },
            {
                'base_form': 'come',
                'past_simple': 'came',
                'past_participle': 'come',
                'vietnamese_meaning': 'đến',
                'example_sentence': 'She comes to the party.',
                'frequency_level': 1,
                'category': 'strong'
            },
            {
                'base_form': 'see',
                'past_simple': 'saw',
                'past_participle': 'seen',
                'vietnamese_meaning': 'nhìn thấy',
                'example_sentence': 'I can see the mountain.',
                'frequency_level': 1,
                'category': 'strong'
            }
        ]
        
        for v_data in sample_verbs:
            verb = IrregularVerb(**v_data)
            db.session.add(verb)
        
        db.session.commit()
        print("Initial data seeded successfully!")
        
    except Exception as e:
        db.session.rollback()
        print(f"Error seeding data: {e}")

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

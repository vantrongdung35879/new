from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
import json

from src.models.user import db, User
from src.services.ai_service import AIService

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/explain', methods=['POST'])
@jwt_required()
def explain_answer():
    """Generate AI explanation for incorrect answers"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['question_text', 'correct_answer', 'user_answer']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'Trường {field} là bắt buộc'
                }), 400
        
        question_text = data['question_text']
        correct_answer = data['correct_answer']
        user_answer = data['user_answer']
        user_level = data.get('user_level', user.current_level)
        skill_type = data.get('skill_type', 'grammar')
        
        # Check if user has API keys
        if not user.gemini_api_key and not user.openai_api_key:
            return jsonify({
                'success': False,
                'message': 'Vui lòng cấu hình API key để sử dụng tính năng AI'
            }), 400
        
        # Initialize AI service
        ai_service = AIService(
            openai_api_key=user.openai_api_key,
            gemini_api_key=user.gemini_api_key
        )
        
        # Generate explanation
        explanation = ai_service.explain_answer(
            question_text=question_text,
            correct_answer=correct_answer,
            user_answer=user_answer,
            user_level=user_level,
            skill_type=skill_type
        )
        
        return jsonify({
            'success': True,
            'data': {
                'explanation': explanation
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@ai_bp.route('/assess-writing', methods=['POST'])
@jwt_required()
def assess_writing():
    """Assess writing using AI"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('writing_text'):
            return jsonify({
                'success': False,
                'message': 'Nội dung bài viết là bắt buộc'
            }), 400
        
        writing_text = data['writing_text']
        task_type = data.get('task_type', 'task1')  # task1 or task2
        prompt = data.get('prompt', '')
        target_level = data.get('target_level', user.target_level)
        
        # Check if user has API keys
        if not user.gemini_api_key and not user.openai_api_key:
            return jsonify({
                'success': False,
                'message': 'Vui lòng cấu hình API key để sử dụng tính năng AI'
            }), 400
        
        # Initialize AI service
        ai_service = AIService(
            openai_api_key=user.openai_api_key,
            gemini_api_key=user.gemini_api_key
        )
        
        # Assess writing
        assessment = ai_service.assess_writing(
            writing_text=writing_text,
            task_type=task_type,
            prompt=prompt,
            target_level=target_level
        )
        
        return jsonify({
            'success': True,
            'data': {
                'assessment': assessment
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@ai_bp.route('/assess-speaking', methods=['POST'])
@jwt_required()
def assess_speaking():
    """Assess speaking using AI"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('transcript'):
            return jsonify({
                'success': False,
                'message': 'Transcript là bắt buộc'
            }), 400
        
        transcript = data['transcript']
        question = data.get('question', '')
        part = data.get('part', 1)  # IELTS speaking part 1, 2, or 3
        target_level = data.get('target_level', user.target_level)
        
        # Check if user has API keys
        if not user.gemini_api_key and not user.openai_api_key:
            return jsonify({
                'success': False,
                'message': 'Vui lòng cấu hình API key để sử dụng tính năng AI'
            }), 400
        
        # Initialize AI service
        ai_service = AIService(
            openai_api_key=user.openai_api_key,
            gemini_api_key=user.gemini_api_key
        )
        
        # Assess speaking
        assessment = ai_service.assess_speaking(
            transcript=transcript,
            question=question,
            part=part,
            target_level=target_level
        )
        
        return jsonify({
            'success': True,
            'data': {
                'assessment': assessment
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@ai_bp.route('/generate-questions', methods=['POST'])
@jwt_required()
def generate_questions():
    """Generate questions using AI"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        topic = data.get('topic', 'general')
        skill_type = data.get('skill_type', 'grammar')
        level = data.get('level', user.current_level)
        count = data.get('count', 5)
        difficulty = data.get('difficulty', 3)
        
        # Check if user has API keys
        if not user.gemini_api_key and not user.openai_api_key:
            return jsonify({
                'success': False,
                'message': 'Vui lòng cấu hình API key để sử dụng tính năng AI'
            }), 400
        
        # Initialize AI service
        ai_service = AIService(
            openai_api_key=user.openai_api_key,
            gemini_api_key=user.gemini_api_key
        )
        
        # Generate questions
        questions = ai_service.generate_questions(
            topic=topic,
            skill_type=skill_type,
            level=level,
            count=count,
            difficulty=difficulty
        )
        
        return jsonify({
            'success': True,
            'data': {
                'questions': questions
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@ai_bp.route('/chat', methods=['POST'])
@jwt_required()
def ai_chat():
    """Chat with AI tutor"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('message'):
            return jsonify({
                'success': False,
                'message': 'Tin nhắn là bắt buộc'
            }), 400
        
        message = data['message']
        context = data.get('context', '')
        user_level = data.get('user_level', user.current_level)
        
        # Check if user has API keys
        if not user.gemini_api_key and not user.openai_api_key:
            return jsonify({
                'success': False,
                'message': 'Vui lòng cấu hình API key để sử dụng tính năng AI'
            }), 400
        
        # Initialize AI service
        ai_service = AIService(
            openai_api_key=user.openai_api_key,
            gemini_api_key=user.gemini_api_key
        )
        
        # Get AI response
        response = ai_service.chat_with_tutor(
            message=message,
            context=context,
            user_level=user_level
        )
        
        return jsonify({
            'success': True,
            'data': {
                'response': response
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500


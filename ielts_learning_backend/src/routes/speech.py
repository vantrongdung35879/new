from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
import os
import tempfile
import base64
from io import BytesIO

from src.models.user import db, User
from src.services.speech_service import SpeechService

speech_bp = Blueprint('speech', __name__)

@speech_bp.route('/text-to-speech', methods=['POST'])
@jwt_required()
def text_to_speech():
    """Convert text to speech"""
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
        if not data.get('text'):
            return jsonify({
                'success': False,
                'message': 'Text là bắt buộc'
            }), 400
        
        text = data['text']
        voice = data.get('voice', 'female')  # male or female
        speed = data.get('speed', 1.0)
        language = data.get('language', 'en-US')
        
        # Initialize speech service
        speech_service = SpeechService()
        
        # Generate speech
        audio_data = speech_service.text_to_speech(
            text=text,
            voice=voice,
            speed=speed,
            language=language
        )
        
        if audio_data:
            # Convert to base64 for JSON response
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            return jsonify({
                'success': True,
                'data': {
                    'audio_data': audio_base64,
                    'format': 'wav'
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Không thể tạo audio'
            }), 500
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@speech_bp.route('/speech-to-text', methods=['POST'])
@jwt_required()
def speech_to_text():
    """Convert speech to text"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        # Check if audio file is provided
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'message': 'File audio là bắt buộc'
            }), 400
        
        audio_file = request.files['audio']
        language = request.form.get('language', 'en-US')
        
        if audio_file.filename == '':
            return jsonify({
                'success': False,
                'message': 'Không có file được chọn'
            }), 400
        
        # Save audio file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            audio_file.save(temp_file.name)
            temp_file_path = temp_file.name
        
        try:
            # Initialize speech service
            speech_service = SpeechService()
            
            # Convert speech to text
            transcript = speech_service.speech_to_text(
                audio_file_path=temp_file_path,
                language=language
            )
            
            return jsonify({
                'success': True,
                'data': {
                    'transcript': transcript,
                    'confidence': 0.95  # Placeholder confidence score
                }
            }), 200
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@speech_bp.route('/pronunciation-check', methods=['POST'])
@jwt_required()
def pronunciation_check():
    """Check pronunciation accuracy"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        # Check if audio file is provided
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'message': 'File audio là bắt buộc'
            }), 400
        
        audio_file = request.files['audio']
        reference_text = request.form.get('reference_text', '')
        language = request.form.get('language', 'en-US')
        
        if not reference_text:
            return jsonify({
                'success': False,
                'message': 'Reference text là bắt buộc'
            }), 400
        
        if audio_file.filename == '':
            return jsonify({
                'success': False,
                'message': 'Không có file được chọn'
            }), 400
        
        # Save audio file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            audio_file.save(temp_file.name)
            temp_file_path = temp_file.name
        
        try:
            # Initialize speech service
            speech_service = SpeechService()
            
            # Check pronunciation
            result = speech_service.check_pronunciation(
                audio_file_path=temp_file_path,
                reference_text=reference_text,
                language=language
            )
            
            return jsonify({
                'success': True,
                'data': result
            }), 200
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@speech_bp.route('/generate-pronunciation-exercise', methods=['POST'])
@jwt_required()
def generate_pronunciation_exercise():
    """Generate pronunciation exercise"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Người dùng không tồn tại'
            }), 404
        
        data = request.get_json()
        
        level = data.get('level', user.current_level)
        focus_area = data.get('focus_area', 'general')  # vowels, consonants, stress, intonation
        word_count = data.get('word_count', 10)
        
        # Initialize speech service
        speech_service = SpeechService()
        
        # Generate exercise
        exercise = speech_service.generate_pronunciation_exercise(
            level=level,
            focus_area=focus_area,
            word_count=word_count
        )
        
        return jsonify({
            'success': True,
            'data': {
                'exercise': exercise
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@speech_bp.route('/voice-settings', methods=['GET'])
@jwt_required()
def get_voice_settings():
    """Get available voice settings"""
    try:
        # Initialize speech service
        speech_service = SpeechService()
        
        # Get available voices
        voices = speech_service.get_available_voices()
        
        return jsonify({
            'success': True,
            'data': {
                'voices': voices,
                'languages': [
                    {'code': 'en-US', 'name': 'English (US)'},
                    {'code': 'en-GB', 'name': 'English (UK)'},
                    {'code': 'en-AU', 'name': 'English (Australia)'},
                ],
                'speeds': [
                    {'value': 0.5, 'label': 'Chậm'},
                    {'value': 0.75, 'label': 'Hơi chậm'},
                    {'value': 1.0, 'label': 'Bình thường'},
                    {'value': 1.25, 'label': 'Hơi nhanh'},
                    {'value': 1.5, 'label': 'Nhanh'},
                ]
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500


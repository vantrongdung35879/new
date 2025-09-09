from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
import json

from src.models.user import db, User
from src.models.question import Question, UserProgress, LearningSession
from src.services.spaced_repetition import SpacedRepetitionService
from src.services.ai_service import AIService

questions_bp = Blueprint('questions', __name__)
sr_service = SpacedRepetitionService()

@questions_bp.route('/', methods=['GET'])
@jwt_required()
def get_questions():
    """Get questions with filtering and pagination"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get query parameters
        level = request.args.get('level')
        skill_type = request.args.get('skill_type')
        topic = request.args.get('topic')
        difficulty = request.args.get('difficulty', type=int)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        session_type = request.args.get('session_type', 'practice')  # practice, review, test
        
        # Build query
        query = Question.query.filter(Question.is_active == True)
        
        # Apply filters
        if level:
            query = query.filter(Question.level == level)
        if skill_type:
            query = query.filter(Question.skill_type == skill_type)
        if topic:
            query = query.filter(Question.topic == topic)
        if difficulty:
            query = query.filter(Question.difficulty == difficulty)
        
        # Handle different session types
        if session_type == 'review':
            # Get questions due for review
            due_questions = db.session.query(UserProgress.question_id).filter(
                UserProgress.user_id == current_user_id,
                UserProgress.next_review_date <= datetime.now()
            ).subquery()
            
            query = query.filter(Question.id.in_(due_questions))
        
        elif session_type == 'new':
            # Get questions not attempted yet
            attempted_questions = db.session.query(UserProgress.question_id).filter(
                UserProgress.user_id == current_user_id
            ).subquery()
            
            query = query.filter(~Question.id.in_(attempted_questions))
        
        elif session_type == 'weak':
            # Get questions with low accuracy
            weak_questions = db.session.query(UserProgress.question_id).filter(
                UserProgress.user_id == current_user_id,
                UserProgress.ease_factor < 2.0
            ).subquery()
            
            query = query.filter(Question.id.in_(weak_questions))
        
        # Paginate results
        questions = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        # Get user progress for these questions
        question_ids = [q.id for q in questions.items]
        user_progress = {}
        
        if question_ids:
            progress_records = UserProgress.query.filter(
                UserProgress.user_id == current_user_id,
                UserProgress.question_id.in_(question_ids)
            ).all()
            
            user_progress = {
                record.question_id: record.to_dict() 
                for record in progress_records
            }
        
        # Format response
        questions_data = []
        for question in questions.items:
            question_dict = question.to_dict()
            question_dict['user_progress'] = user_progress.get(question.id)
            questions_data.append(question_dict)
        
        return jsonify({
            'success': True,
            'data': {
                'questions': questions_data,
                'pagination': {
                    'page': questions.page,
                    'pages': questions.pages,
                    'per_page': questions.per_page,
                    'total': questions.total,
                    'has_next': questions.has_next,
                    'has_prev': questions.has_prev
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@questions_bp.route('/<int:question_id>', methods=['GET'])
@jwt_required()
def get_question(question_id):
    """Get a specific question"""
    try:
        current_user_id = get_jwt_identity()
        
        question = Question.query.get(question_id)
        if not question or not question.is_active:
            return jsonify({
                'success': False,
                'message': 'Câu hỏi không tồn tại'
            }), 404
        
        # Get user progress for this question
        user_progress = UserProgress.query.filter_by(
            user_id=current_user_id,
            question_id=question_id
        ).first()
        
        question_dict = question.to_dict()
        question_dict['user_progress'] = user_progress.to_dict() if user_progress else None
        
        return jsonify({
            'success': True,
            'data': {
                'question': question_dict
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@questions_bp.route('/<int:question_id>/answer', methods=['POST'])
@jwt_required()
def submit_answer(question_id):
    """Submit answer for a question"""
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        
        # Validate required fields
        if 'user_answer' not in data:
            return jsonify({
                'success': False,
                'message': 'Câu trả lời là bắt buộc'
            }), 400
        
        user_answer = data['user_answer']
        time_spent = data.get('time_spent', 0)  # in seconds
        
        # Get question
        question = Question.query.get(question_id)
        if not question or not question.is_active:
            return jsonify({
                'success': False,
                'message': 'Câu hỏi không tồn tại'
            }), 404
        
        # Check if answer is correct
        is_correct = user_answer.strip().lower() == question.correct_answer.strip().lower()
        
        # Get or create user progress
        user_progress = UserProgress.query.filter_by(
            user_id=current_user_id,
            question_id=question_id
        ).first()
        
        if user_progress:
            # Update existing progress
            user_progress.is_correct = is_correct
            user_progress.user_answer = user_answer
            user_progress.time_spent = time_spent
            user_progress.attempts_count += 1
            user_progress.last_attempt_at = datetime.now()
        else:
            # Create new progress record
            user_progress = UserProgress(
                user_id=current_user_id,
                question_id=question_id,
                is_correct=is_correct,
                user_answer=user_answer,
                time_spent=time_spent,
                attempts_count=1,
                last_attempt_at=datetime.now()
            )
            db.session.add(user_progress)
        
        # Calculate spaced repetition parameters
        quality = sr_service.quality_from_accuracy_and_time(
            is_correct, time_spent, question.difficulty
        )
        
        ease_factor, interval, repetitions, next_review_date = sr_service.calculate_next_review(
            user_progress.ease_factor,
            user_progress.interval_days,
            user_progress.repetitions,
            quality
        )
        
        user_progress.ease_factor = ease_factor
        user_progress.interval_days = interval
        user_progress.repetitions = repetitions
        user_progress.next_review_date = next_review_date
        
        # Update user points and streak
        user = User.query.get(current_user_id)
        if is_correct:
            points = question.difficulty * 10  # Base points based on difficulty
            if time_spent <= 10:
                points *= 1.5  # Bonus for quick answers
            user.add_points(int(points))
        
        user.update_streak()
        
        db.session.commit()
        
        # Prepare response
        response_data = {
            'is_correct': is_correct,
            'correct_answer': question.correct_answer,
            'explanation': question.explanation,
            'tips': question.tips,
            'user_progress': user_progress.to_dict(),
            'points_earned': int(points) if is_correct else 0,
            'user_stats': {
                'total_points': user.total_points,
                'streak_count': user.streak_count
            }
        }
        
        # Generate AI explanation if answer is incorrect and user has API key
        if not is_correct and (user.gemini_api_key or user.openai_api_key):
            try:
                ai_service = AIService(
                    openai_api_key=user.openai_api_key,
                    gemini_api_key=user.gemini_api_key
                )
                
                # Note: For now, we'll skip AI explanation in sync context
                # In production, this should be handled with async routes or background tasks
                response_data['ai_explanation_available'] = True
                
            except Exception as ai_error:
                print(f"AI explanation error: {ai_error}")
                # Don't fail the main request if AI explanation fails
        
        return jsonify({
            'success': True,
            'data': response_data
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@questions_bp.route('/topics', methods=['GET'])
@jwt_required()
def get_topics():
    """Get available topics"""
    try:
        level = request.args.get('level')
        skill_type = request.args.get('skill_type')
        
        query = db.session.query(Question.topic, func.count(Question.id).label('count'))
        query = query.filter(Question.is_active == True)
        
        if level:
            query = query.filter(Question.level == level)
        if skill_type:
            query = query.filter(Question.skill_type == skill_type)
        
        topics = query.group_by(Question.topic).all()
        
        topics_data = [
            {
                'topic': topic.topic,
                'question_count': topic.count
            }
            for topic in topics
        ]
        
        return jsonify({
            'success': True,
            'data': {
                'topics': topics_data
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@questions_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_question_stats():
    """Get question statistics for user"""
    try:
        current_user_id = get_jwt_identity()
        
        # Overall stats
        total_questions = Question.query.filter(Question.is_active == True).count()
        
        attempted_questions = UserProgress.query.filter(
            UserProgress.user_id == current_user_id
        ).count()
        
        correct_answers = UserProgress.query.filter(
            UserProgress.user_id == current_user_id,
            UserProgress.is_correct == True
        ).count()
        
        # Questions due for review
        due_for_review = UserProgress.query.filter(
            UserProgress.user_id == current_user_id,
            UserProgress.next_review_date <= datetime.now()
        ).count()
        
        # Stats by skill type
        skill_stats = db.session.query(
            Question.skill_type,
            func.count(UserProgress.id).label('attempted'),
            func.sum(func.cast(UserProgress.is_correct, db.Integer)).label('correct')
        ).join(UserProgress).filter(
            UserProgress.user_id == current_user_id
        ).group_by(Question.skill_type).all()
        
        skill_stats_data = []
        for stat in skill_stats:
            accuracy = (stat.correct / stat.attempted * 100) if stat.attempted > 0 else 0
            skill_stats_data.append({
                'skill_type': stat.skill_type,
                'attempted': stat.attempted,
                'correct': stat.correct,
                'accuracy_percentage': round(accuracy, 1)
            })
        
        # Recent progress (last 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        recent_progress = UserProgress.query.filter(
            UserProgress.user_id == current_user_id,
            UserProgress.last_attempt_at >= week_ago
        ).count()
        
        return jsonify({
            'success': True,
            'data': {
                'overall_stats': {
                    'total_questions': total_questions,
                    'attempted_questions': attempted_questions,
                    'correct_answers': correct_answers,
                    'accuracy_percentage': round((correct_answers / attempted_questions * 100) if attempted_questions > 0 else 0, 1),
                    'due_for_review': due_for_review,
                    'recent_progress': recent_progress
                },
                'skill_stats': skill_stats_data
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500

@questions_bp.route('/review-queue', methods=['GET'])
@jwt_required()
def get_review_queue():
    """Get questions due for review"""
    try:
        current_user_id = get_jwt_identity()
        limit = request.args.get('limit', 20, type=int)
        
        # Get questions due for review
        due_progress = UserProgress.query.filter(
            UserProgress.user_id == current_user_id,
            UserProgress.next_review_date <= datetime.now()
        ).all()
        
        # Use spaced repetition service to optimize review order
        optimized_reviews = sr_service.optimize_review_schedule(due_progress, limit)
        
        # Get question details
        question_ids = [progress.question_id for progress in optimized_reviews]
        questions = Question.query.filter(
            Question.id.in_(question_ids),
            Question.is_active == True
        ).all()
        
        # Create question lookup
        questions_dict = {q.id: q for q in questions}
        
        # Format response
        review_queue = []
        for progress in optimized_reviews:
            if progress.question_id in questions_dict:
                question = questions_dict[progress.question_id]
                question_dict = question.to_dict()
                question_dict['user_progress'] = progress.to_dict()
                question_dict['priority'] = sr_service.get_review_priority(
                    progress.next_review_date,
                    progress.ease_factor,
                    progress.repetitions
                )
                review_queue.append(question_dict)
        
        return jsonify({
            'success': True,
            'data': {
                'review_queue': review_queue,
                'total_due': len(due_progress)
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Lỗi server: {str(e)}'
        }), 500


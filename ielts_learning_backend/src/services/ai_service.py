import json
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
import openai
import google.generativeai as genai
from google.cloud import texttospeech
from google.cloud import speech

class AIService:
    def __init__(self, openai_api_key: str = None, gemini_api_key: str = None):
        self.openai_client = None
        self.gemini_model = None
        
        if openai_api_key:
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
    
    async def explain_answer(self, question: str, correct_answer: str, 
                           user_answer: str, level: str, skill_type: str = 'grammar') -> Dict:
        """
        Generate AI explanation for incorrect answers using Gemini
        """
        if not self.gemini_model:
            return {
                'explanation': 'AI explanation không khả dụng. Vui lòng cấu hình Gemini API key.',
                'confidence_score': 0.0,
                'generated_at': datetime.now().isoformat()
            }
        
        templates = {
            'grammar': f"""
            Giải thích ngữ pháp cho câu hỏi: {question}
            Đáp án đúng: {correct_answer}
            Đáp án của học viên: {user_answer}
            Trình độ: {level}
            
            Yêu cầu:
            1. Giải thích tại sao đáp án đúng (≤50 từ)
            2. Mẹo nhớ ngắn gọn (≤20 từ)
            3. Một ví dụ tương tự (≤30 từ)
            4. Dấu hiệu nhận biết (nếu có)
            
            Trả lời bằng tiếng Việt, ngắn gọn và dễ hiểu.
            """,
            'vocabulary': f"""
            Giải thích từ vựng cho câu hỏi: {question}
            Đáp án đúng: {correct_answer}
            Đáp án của học viên: {user_answer}
            Trình độ: {level}
            
            Yêu cầu:
            1. Nghĩa của từ trong ngữ cảnh
            2. Từ đồng nghĩa/trái nghĩa (nếu có)
            3. Cách nhớ từ hiệu quả
            4. Ví dụ câu thực tế
            
            Trả lời bằng tiếng Việt, ≤80 từ.
            """
        }
        
        prompt = templates.get(skill_type, templates['grammar'])
        
        try:
            response = await asyncio.to_thread(
                self.gemini_model.generate_content, prompt
            )
            
            return {
                'explanation': response.text,
                'confidence_score': 0.85,  # Placeholder confidence score
                'generated_at': datetime.now().isoformat()
            }
        except Exception as e:
            return {
                'explanation': f'Lỗi khi tạo giải thích: {str(e)}',
                'confidence_score': 0.0,
                'generated_at': datetime.now().isoformat()
            }
    
    async def assess_writing(self, essay: str, prompt: str, task_type: str = 'task2') -> Dict:
        """
        Assess IELTS writing with band score and detailed feedback using OpenAI
        """
        if not self.openai_client:
            return {
                'error': 'OpenAI API key không khả dụng',
                'overall_band_score': 0.0
            }
        
        assessment_prompt = f"""
        Đánh giá bài viết IELTS Writing {task_type.upper()} theo 4 tiêu chí IELTS.
        
        Đề bài: {prompt}
        
        Bài viết: {essay}
        
        Hãy đánh giá theo thang điểm IELTS từ 1.0 đến 9.0 (có thể dùng 0.5).
        
        Trả về JSON format chính xác:
        {{
            "overall_band_score": 6.5,
            "task_achievement": 6.0,
            "coherence_cohesion": 7.0,
            "lexical_resource": 6.5,
            "grammar_accuracy": 6.0,
            "detailed_feedback": "Phản hồi chi tiết bằng tiếng Việt...",
            "strengths": ["Điểm mạnh 1", "Điểm mạnh 2"],
            "weaknesses": ["Điểm yếu 1", "Điểm yếu 2"],
            "improvement_suggestions": ["Gợi ý cải thiện 1", "Gợi ý cải thiện 2"]
        }}
        """
        
        try:
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-4",
                messages=[{"role": "user", "content": assessment_prompt}],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Calculate word count
            word_count = len(essay.split())
            result['word_count'] = word_count
            result['assessed_at'] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            return {
                'error': f'Lỗi khi đánh giá bài viết: {str(e)}',
                'overall_band_score': 0.0
            }
    
    async def generate_questions(self, topic: str, level: str, 
                               skill_type: str, count: int = 5) -> List[Dict]:
        """
        Generate new questions using AI
        """
        if not self.gemini_model:
            return []
        
        prompt = f"""
        Tạo {count} câu hỏi trắc nghiệm tiếng Anh cho:
        - Chủ đề: {topic}
        - Trình độ: {level}
        - Kỹ năng: {skill_type}
        
        Mỗi câu hỏi phải có:
        1. Câu hỏi rõ ràng
        2. 4 lựa chọn (A, B, C, D)
        3. Đáp án đúng
        4. Giải thích ngắn gọn
        5. Mẹo nhớ
        
        Trả về JSON array format:
        [
            {{
                "question_text": "Câu hỏi...",
                "options": ["A", "B", "C", "D"],
                "correct_answer": "B",
                "explanation": "Giải thích...",
                "tips": "Mẹo nhớ..."
            }}
        ]
        """
        
        try:
            response = await asyncio.to_thread(
                self.gemini_model.generate_content, prompt
            )
            
            # Parse JSON from response
            questions_data = json.loads(response.text)
            return questions_data
            
        except Exception as e:
            print(f"Error generating questions: {e}")
            return []
    
    def calculate_confidence(self, response_text: str) -> float:
        """
        Calculate confidence score based on response quality
        """
        # Simple heuristic - can be improved with more sophisticated analysis
        if len(response_text) < 20:
            return 0.3
        elif len(response_text) < 50:
            return 0.6
        elif len(response_text) < 100:
            return 0.8
        else:
            return 0.9

class SpeechService:
    def __init__(self):
        try:
            self.tts_client = texttospeech.TextToSpeechClient()
            self.stt_client = speech.SpeechClient()
            self.available = True
        except Exception as e:
            print(f"Google Cloud Speech services not available: {e}")
            self.available = False
    
    async def text_to_speech(self, text: str, language: str = "en-US") -> bytes:
        """
        Convert text to speech audio
        """
        if not self.available:
            raise Exception("Speech services not available")
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code=language,
            ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )
        
        response = await asyncio.to_thread(
            self.tts_client.synthesize_speech,
            input=synthesis_input, 
            voice=voice, 
            audio_config=audio_config
        )
        
        return response.audio_content
    
    async def speech_to_text(self, audio_data: bytes) -> str:
        """
        Convert speech audio to text
        """
        if not self.available:
            raise Exception("Speech services not available")
        
        audio = speech.RecognitionAudio(content=audio_data)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            sample_rate_hertz=48000,
            language_code="en-US",
        )
        
        response = await asyncio.to_thread(
            self.stt_client.recognize,
            config=config, 
            audio=audio
        )
        
        if response.results:
            return response.results[0].alternatives[0].transcript
        return ""
    
    async def assess_pronunciation(self, reference_text: str, 
                                 user_audio: bytes) -> Dict:
        """
        Assess pronunciation accuracy
        """
        try:
            transcription = await self.speech_to_text(user_audio)
            
            # Simple similarity calculation
            similarity_score = self.calculate_similarity(reference_text, transcription)
            
            return {
                "transcription": transcription,
                "reference": reference_text,
                "pronunciation_score": similarity_score,
                "feedback": self.generate_pronunciation_feedback(
                    reference_text, transcription, similarity_score
                )
            }
        except Exception as e:
            return {
                "error": f"Lỗi khi đánh giá phát âm: {str(e)}",
                "pronunciation_score": 0.0
            }
    
    def calculate_similarity(self, reference: str, transcription: str) -> float:
        """
        Calculate similarity between reference and transcription
        """
        ref_words = reference.lower().split()
        trans_words = transcription.lower().split()
        
        if not ref_words:
            return 0.0
        
        # Simple word-level accuracy
        correct_words = sum(1 for i, word in enumerate(ref_words) 
                          if i < len(trans_words) and word == trans_words[i])
        
        return (correct_words / len(ref_words)) * 100
    
    def generate_pronunciation_feedback(self, reference: str, 
                                      transcription: str, score: float) -> str:
        """
        Generate pronunciation feedback
        """
        if score >= 90:
            return "Phát âm xuất sắc! Tiếp tục duy trì."
        elif score >= 80:
            return "Phát âm tốt. Chú ý một số từ để cải thiện thêm."
        elif score >= 70:
            return "Phát âm khá ổn. Luyện tập thêm để nâng cao độ chính xác."
        elif score >= 60:
            return "Cần cải thiện phát âm. Nghe và bắt chước audio mẫu nhiều hơn."
        else:
            return "Phát âm cần luyện tập nhiều. Hãy nghe kỹ audio mẫu và lặp lại chậm."


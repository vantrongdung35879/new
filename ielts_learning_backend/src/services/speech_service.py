import os
import tempfile
import subprocess
import json
from typing import Dict, List, Optional, Any
import speech_recognition as sr
import pyttsx3
from pydub import AudioSegment
import difflib

class SpeechService:
    """
    Service for handling speech-related operations including TTS, STT, and pronunciation checking
    """
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.tts_engine = None
        self._init_tts_engine()
    
    def _init_tts_engine(self):
        """Initialize TTS engine"""
        try:
            self.tts_engine = pyttsx3.init()
            # Set default properties
            self.tts_engine.setProperty('rate', 150)  # Speed of speech
            self.tts_engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)
        except Exception as e:
            print(f"Warning: Could not initialize TTS engine: {e}")
            self.tts_engine = None
    
    def text_to_speech(self, text: str, voice: str = 'female', speed: float = 1.0, 
                      language: str = 'en-US') -> Optional[bytes]:
        """
        Convert text to speech
        
        Args:
            text: Text to convert
            voice: Voice type ('male' or 'female')
            speed: Speech speed (0.5 to 2.0)
            language: Language code
        
        Returns:
            Audio data as bytes or None if failed
        """
        try:
            if not self.tts_engine:
                return None
            
            # Set voice
            voices = self.tts_engine.getProperty('voices')
            if voices:
                # Try to find appropriate voice
                target_voice = None
                for v in voices:
                    if voice == 'female' and 'female' in v.name.lower():
                        target_voice = v
                        break
                    elif voice == 'male' and 'male' in v.name.lower():
                        target_voice = v
                        break
                
                if target_voice:
                    self.tts_engine.setProperty('voice', target_voice.id)
                elif voices:
                    # Use first available voice
                    self.tts_engine.setProperty('voice', voices[0].id)
            
            # Set speed
            rate = int(150 * speed)  # Base rate is 150 WPM
            self.tts_engine.setProperty('rate', rate)
            
            # Generate speech to temporary file
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
            
            self.tts_engine.save_to_file(text, temp_path)
            self.tts_engine.runAndWait()
            
            # Read audio data
            if os.path.exists(temp_path):
                with open(temp_path, 'rb') as f:
                    audio_data = f.read()
                
                # Clean up
                os.unlink(temp_path)
                return audio_data
            
            return None
            
        except Exception as e:
            print(f"TTS error: {e}")
            return None
    
    def speech_to_text(self, audio_file_path: str, language: str = 'en-US') -> str:
        """
        Convert speech to text
        
        Args:
            audio_file_path: Path to audio file
            language: Language code for recognition
        
        Returns:
            Transcribed text
        """
        try:
            # Convert audio to WAV format if needed
            audio = AudioSegment.from_file(audio_file_path)
            
            # Convert to WAV with proper settings for speech recognition
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_wav_path = temp_file.name
            
            audio.export(temp_wav_path, format='wav', parameters=['-ar', '16000', '-ac', '1'])
            
            try:
                # Use speech recognition
                with sr.AudioFile(temp_wav_path) as source:
                    # Adjust for ambient noise
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio_data = self.recognizer.record(source)
                
                # Recognize speech using Google Speech Recognition
                text = self.recognizer.recognize_google(audio_data, language=language)
                return text
                
            finally:
                # Clean up temporary file
                if os.path.exists(temp_wav_path):
                    os.unlink(temp_wav_path)
        
        except sr.UnknownValueError:
            return "Không thể nhận diện được giọng nói"
        except sr.RequestError as e:
            return f"Lỗi dịch vụ nhận diện giọng nói: {e}"
        except Exception as e:
            return f"Lỗi xử lý audio: {e}"
    
    def check_pronunciation(self, audio_file_path: str, reference_text: str, 
                          language: str = 'en-US') -> Dict[str, Any]:
        """
        Check pronunciation accuracy
        
        Args:
            audio_file_path: Path to recorded audio
            reference_text: Expected text
            language: Language code
        
        Returns:
            Dictionary with pronunciation assessment
        """
        try:
            # Convert speech to text
            recognized_text = self.speech_to_text(audio_file_path, language)
            
            if "Lỗi" in recognized_text or "Không thể" in recognized_text:
                return {
                    'overall_score': 0,
                    'recognized_text': recognized_text,
                    'reference_text': reference_text,
                    'word_scores': [],
                    'feedback': 'Không thể nhận diện được giọng nói. Vui lòng thử lại.',
                    'suggestions': ['Nói rõ ràng hơn', 'Kiểm tra microphone', 'Giảm tiếng ồn xung quanh']
                }
            
            # Calculate similarity
            similarity = self._calculate_text_similarity(reference_text.lower(), recognized_text.lower())
            
            # Analyze word-level accuracy
            word_scores = self._analyze_word_accuracy(reference_text, recognized_text)
            
            # Generate feedback
            feedback, suggestions = self._generate_pronunciation_feedback(
                reference_text, recognized_text, similarity, word_scores
            )
            
            # Calculate overall score (0-100)
            overall_score = int(similarity * 100)
            
            return {
                'overall_score': overall_score,
                'recognized_text': recognized_text,
                'reference_text': reference_text,
                'word_scores': word_scores,
                'feedback': feedback,
                'suggestions': suggestions,
                'accuracy_level': self._get_accuracy_level(overall_score)
            }
            
        except Exception as e:
            return {
                'overall_score': 0,
                'recognized_text': '',
                'reference_text': reference_text,
                'word_scores': [],
                'feedback': f'Lỗi xử lý: {str(e)}',
                'suggestions': ['Vui lòng thử lại']
            }
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts"""
        return difflib.SequenceMatcher(None, text1, text2).ratio()
    
    def _analyze_word_accuracy(self, reference: str, recognized: str) -> List[Dict[str, Any]]:
        """Analyze accuracy at word level"""
        ref_words = reference.lower().split()
        rec_words = recognized.lower().split()
        
        word_scores = []
        
        # Use sequence matcher to align words
        matcher = difflib.SequenceMatcher(None, ref_words, rec_words)
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal':
                # Words match exactly
                for i in range(i1, i2):
                    word_scores.append({
                        'word': ref_words[i],
                        'score': 100,
                        'status': 'correct'
                    })
            elif tag == 'replace':
                # Words are different
                for i in range(i1, i2):
                    if i < len(ref_words):
                        similarity = 0
                        if j1 < len(rec_words):
                            similarity = self._calculate_text_similarity(
                                ref_words[i], rec_words[j1] if j1 < len(rec_words) else ''
                            )
                        
                        word_scores.append({
                            'word': ref_words[i],
                            'score': int(similarity * 100),
                            'status': 'mispronounced' if similarity > 0.5 else 'incorrect',
                            'recognized_as': rec_words[j1] if j1 < len(rec_words) else ''
                        })
            elif tag == 'delete':
                # Word was missed
                for i in range(i1, i2):
                    word_scores.append({
                        'word': ref_words[i],
                        'score': 0,
                        'status': 'missed'
                    })
        
        return word_scores
    
    def _generate_pronunciation_feedback(self, reference: str, recognized: str, 
                                       similarity: float, word_scores: List[Dict]) -> tuple:
        """Generate feedback and suggestions"""
        feedback_parts = []
        suggestions = []
        
        if similarity >= 0.9:
            feedback_parts.append("Phát âm rất tốt!")
            suggestions.append("Tiếp tục luyện tập để duy trì chất lượng")
        elif similarity >= 0.7:
            feedback_parts.append("Phát âm khá tốt, có một số điểm cần cải thiện.")
            suggestions.append("Tập trung vào những từ bị phát âm sai")
        elif similarity >= 0.5:
            feedback_parts.append("Phát âm cần cải thiện đáng kể.")
            suggestions.extend([
                "Luyện tập phát âm từng từ một cách chậm rãi",
                "Nghe và bắt chước người bản xứ"
            ])
        else:
            feedback_parts.append("Phát âm cần được luyện tập nhiều hơn.")
            suggestions.extend([
                "Bắt đầu với những từ đơn giản",
                "Luyện tập âm thanh cơ bản",
                "Sử dụng từ điển phát âm"
            ])
        
        # Analyze specific issues
        missed_words = [w for w in word_scores if w.get('status') == 'missed']
        mispronounced_words = [w for w in word_scores if w.get('status') == 'mispronounced']
        
        if missed_words:
            feedback_parts.append(f"Bạn đã bỏ sót {len(missed_words)} từ.")
            suggestions.append("Đọc chậm hơn để không bỏ sót từ")
        
        if mispronounced_words:
            feedback_parts.append(f"Có {len(mispronounced_words)} từ phát âm chưa chính xác.")
            suggestions.append("Tập trung luyện tập những từ khó")
        
        feedback = " ".join(feedback_parts)
        return feedback, suggestions
    
    def _get_accuracy_level(self, score: int) -> str:
        """Get accuracy level description"""
        if score >= 90:
            return "Xuất sắc"
        elif score >= 80:
            return "Tốt"
        elif score >= 70:
            return "Khá"
        elif score >= 60:
            return "Trung bình"
        else:
            return "Cần cải thiện"
    
    def generate_pronunciation_exercise(self, level: str = 'A1', focus_area: str = 'general', 
                                      word_count: int = 10) -> Dict[str, Any]:
        """
        Generate pronunciation exercise based on level and focus area
        
        Args:
            level: User's English level
            focus_area: Area to focus on (vowels, consonants, stress, intonation)
            word_count: Number of words/phrases to include
        
        Returns:
            Dictionary with exercise data
        """
        exercises = {
            'A1': {
                'vowels': ['cat', 'dog', 'book', 'pen', 'cup', 'big', 'hot', 'run', 'sit', 'get'],
                'consonants': ['bat', 'pat', 'fat', 'mat', 'rat', 'bit', 'pit', 'fit', 'mit', 'kit'],
                'stress': ['apple', 'table', 'happy', 'water', 'mother', 'father', 'sister', 'brother', 'teacher', 'student'],
                'general': ['hello', 'goodbye', 'please', 'thank you', 'yes', 'no', 'good morning', 'good night', 'how are you', 'nice to meet you']
            },
            'A2': {
                'vowels': ['about', 'around', 'house', 'mouse', 'sound', 'ground', 'found', 'round', 'count', 'mouth'],
                'consonants': ['think', 'thank', 'three', 'through', 'throw', 'that', 'this', 'they', 'there', 'then'],
                'stress': ['computer', 'important', 'different', 'beautiful', 'interesting', 'comfortable', 'vegetables', 'chocolate', 'umbrella', 'tomorrow'],
                'general': ['What time is it?', 'Where are you from?', 'How much does it cost?', 'Can you help me?', 'I would like...', 'Excuse me', 'I am sorry', 'You are welcome', 'Have a nice day', 'See you later']
            },
            'B1': {
                'vowels': ['pronunciation', 'communication', 'education', 'information', 'organization', 'administration', 'conversation', 'preparation', 'presentation', 'demonstration'],
                'consonants': ['strength', 'length', 'width', 'depth', 'health', 'wealth', 'growth', 'breath', 'cloth', 'month'],
                'stress': ['photography', 'geography', 'biography', 'democracy', 'economy', 'technology', 'psychology', 'philosophy', 'archaeology', 'methodology'],
                'general': ['Could you please repeat that?', 'I would appreciate it if...', 'In my opinion...', 'As far as I know...', 'It seems to me that...', 'I completely agree', 'I am afraid I disagree', 'That is a good point', 'Let me think about it', 'What do you think about...?']
            }
        }
        
        # Get appropriate exercise set
        level_exercises = exercises.get(level, exercises['A1'])
        focus_exercises = level_exercises.get(focus_area, level_exercises['general'])
        
        # Select random words/phrases
        import random
        selected_items = random.sample(focus_exercises, min(word_count, len(focus_exercises)))
        
        # Create exercise structure
        exercise = {
            'level': level,
            'focus_area': focus_area,
            'instructions': self._get_exercise_instructions(focus_area),
            'items': []
        }
        
        for item in selected_items:
            exercise['items'].append({
                'text': item,
                'phonetic': self._get_phonetic_transcription(item),
                'tips': self._get_pronunciation_tips(item, focus_area)
            })
        
        return exercise
    
    def _get_exercise_instructions(self, focus_area: str) -> str:
        """Get instructions for the exercise"""
        instructions = {
            'vowels': 'Tập trung vào việc phát âm các nguyên âm một cách rõ ràng và chính xác.',
            'consonants': 'Chú ý đến cách phát âm các phụ âm, đặc biệt là những âm khó.',
            'stress': 'Chú ý đến trọng âm của từ - âm tiết nào được nhấn mạnh.',
            'intonation': 'Tập trung vào ngữ điệu - cách giọng lên xuống trong câu.',
            'general': 'Đọc to và rõ ràng, chú ý đến phát âm tổng thể.'
        }
        return instructions.get(focus_area, instructions['general'])
    
    def _get_phonetic_transcription(self, text: str) -> str:
        """Get phonetic transcription (simplified)"""
        # This is a simplified version - in production, you'd use a proper phonetic dictionary
        phonetic_map = {
            'hello': '/həˈloʊ/',
            'goodbye': '/ɡʊdˈbaɪ/',
            'thank you': '/θæŋk juː/',
            'please': '/pliːz/',
            'cat': '/kæt/',
            'dog': '/dɔːɡ/',
            'house': '/haʊs/',
            'water': '/ˈwɔːtər/',
            'computer': '/kəmˈpjuːtər/',
            'important': '/ɪmˈpɔːrtənt/'
        }
        return phonetic_map.get(text.lower(), f'/{text}/')
    
    def _get_pronunciation_tips(self, text: str, focus_area: str) -> str:
        """Get pronunciation tips for specific text"""
        if focus_area == 'vowels':
            return f"Chú ý đến các nguyên âm trong '{text}'. Phát âm rõ ràng và kéo dài đúng mức."
        elif focus_area == 'consonants':
            return f"Tập trung vào các phụ âm trong '{text}'. Đảm bảo phát âm đúng vị trí lưỡi và môi."
        elif focus_area == 'stress':
            return f"Xác định âm tiết được nhấn mạnh trong '{text}' và phát âm to hơn, rõ hơn."
        else:
            return f"Đọc '{text}' một cách tự nhiên và rõ ràng."
    
    def get_available_voices(self) -> List[Dict[str, str]]:
        """Get list of available TTS voices"""
        voices = []
        
        if self.tts_engine:
            try:
                engine_voices = self.tts_engine.getProperty('voices')
                for voice in engine_voices:
                    voices.append({
                        'id': voice.id,
                        'name': voice.name,
                        'gender': 'female' if 'female' in voice.name.lower() else 'male',
                        'language': getattr(voice, 'languages', ['en-US'])[0] if hasattr(voice, 'languages') else 'en-US'
                    })
            except Exception as e:
                print(f"Error getting voices: {e}")
        
        # Fallback voices if no system voices available
        if not voices:
            voices = [
                {'id': 'default_female', 'name': 'Default Female', 'gender': 'female', 'language': 'en-US'},
                {'id': 'default_male', 'name': 'Default Male', 'gender': 'male', 'language': 'en-US'}
            ]
        
        return voices


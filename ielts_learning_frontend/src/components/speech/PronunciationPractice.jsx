import { useState, useRef, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Mic, 
  MicOff, 
  Play, 
  Pause, 
  Volume2, 
  RotateCcw,
  CheckCircle,
  XCircle,
  Lightbulb
} from 'lucide-react';
import { speechAPI } from '../../lib/api';
import toast from 'react-hot-toast';

const PronunciationPractice = ({ exercise, onComplete }) => {
  const [currentItemIndex, setCurrentItemIndex] = useState(0);
  const [isRecording, setIsRecording] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [audioBlob, setAudioBlob] = useState(null);
  const [pronunciationResult, setPronunciationResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [scores, setScores] = useState([]);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioRef = useRef(null);

  const currentItem = exercise?.items?.[currentItemIndex];

  useEffect(() => {
    // Initialize scores array
    if (exercise?.items) {
      setScores(new Array(exercise.items.length).fill(null));
    }
  }, [exercise]);

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        setAudioBlob(audioBlob);
        
        // Stop all tracks to release microphone
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
      setPronunciationResult(null);
      
    } catch (error) {
      console.error('Error starting recording:', error);
      toast.error('Không thể truy cập microphone');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const playReference = async () => {
    if (!currentItem) return;

    try {
      setIsLoading(true);
      
      const response = await speechAPI.textToSpeech({
        text: currentItem.text,
        voice: 'female',
        speed: 1.0,
        language: 'en-US'
      });

      if (response.data.success) {
        const audioData = response.data.data.audio_data;
        const audioBlob = new Blob([
          Uint8Array.from(atob(audioData), c => c.charCodeAt(0))
        ], { type: 'audio/wav' });
        
        const audioUrl = URL.createObjectURL(audioBlob);
        
        if (audioRef.current) {
          audioRef.current.src = audioUrl;
          audioRef.current.play();
          setIsPlaying(true);
          
          audioRef.current.onended = () => {
            setIsPlaying(false);
            URL.revokeObjectURL(audioUrl);
          };
        }
      }
    } catch (error) {
      console.error('Error playing reference:', error);
      toast.error('Không thể phát âm thanh tham khảo');
    } finally {
      setIsLoading(false);
    }
  };

  const checkPronunciation = async () => {
    if (!audioBlob || !currentItem) return;

    try {
      setIsLoading(true);
      
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.wav');
      formData.append('reference_text', currentItem.text);
      formData.append('language', 'en-US');

      const response = await speechAPI.checkPronunciation(formData);

      if (response.data.success) {
        const result = response.data.data;
        setPronunciationResult(result);
        
        // Update scores
        const newScores = [...scores];
        newScores[currentItemIndex] = result.overall_score;
        setScores(newScores);
        
        // Show feedback
        if (result.overall_score >= 80) {
          toast.success('Phát âm tuyệt vời!');
        } else if (result.overall_score >= 60) {
          toast.success('Phát âm khá tốt!');
        } else {
          toast.error('Cần luyện tập thêm');
        }
      }
    } catch (error) {
      console.error('Error checking pronunciation:', error);
      toast.error('Không thể kiểm tra phát âm');
    } finally {
      setIsLoading(false);
    }
  };

  const nextItem = () => {
    if (currentItemIndex < exercise.items.length - 1) {
      setCurrentItemIndex(currentItemIndex + 1);
      setPronunciationResult(null);
      setAudioBlob(null);
    } else {
      // Exercise completed
      const averageScore = scores.filter(s => s !== null).reduce((a, b) => a + b, 0) / scores.filter(s => s !== null).length;
      onComplete?.({
        averageScore: Math.round(averageScore),
        scores,
        totalItems: exercise.items.length
      });
    }
  };

  const previousItem = () => {
    if (currentItemIndex > 0) {
      setCurrentItemIndex(currentItemIndex - 1);
      setPronunciationResult(null);
      setAudioBlob(null);
    }
  };

  const retryCurrentItem = () => {
    setPronunciationResult(null);
    setAudioBlob(null);
  };

  if (!exercise || !currentItem) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center h-64">
          <p className="text-muted-foreground">Không có bài tập phát âm</p>
        </CardContent>
      </Card>
    );
  }

  const progressPercentage = ((currentItemIndex + 1) / exercise.items.length) * 100;

  return (
    <div className="space-y-6">
      {/* Progress */}
      <div className="space-y-2">
        <div className="flex justify-between items-center text-sm">
          <span className="font-medium">
            Câu {currentItemIndex + 1} / {exercise.items.length}
          </span>
          <Badge variant="outline">{exercise.focus_area}</Badge>
        </div>
        <Progress value={progressPercentage} className="h-2" />
      </div>

      {/* Instructions */}
      <Alert>
        <Lightbulb className="h-4 w-4" />
        <AlertDescription>
          {exercise.instructions}
        </AlertDescription>
      </Alert>

      {/* Main practice card */}
      <Card>
        <CardHeader>
          <CardTitle className="text-center text-2xl">
            {currentItem.text}
          </CardTitle>
          {currentItem.phonetic && (
            <p className="text-center text-muted-foreground text-lg">
              {currentItem.phonetic}
            </p>
          )}
        </CardHeader>

        <CardContent className="space-y-6">
          {/* Tips */}
          {currentItem.tips && (
            <Alert className="bg-blue-50 border-blue-200">
              <AlertDescription className="text-blue-800">
                <strong>Mẹo:</strong> {currentItem.tips}
              </AlertDescription>
            </Alert>
          )}

          {/* Audio controls */}
          <div className="flex justify-center gap-4">
            <Button
              variant="outline"
              onClick={playReference}
              disabled={isLoading || isPlaying}
              className="gap-2"
            >
              {isPlaying ? (
                <Pause className="h-4 w-4" />
              ) : (
                <Volume2 className="h-4 w-4" />
              )}
              Nghe mẫu
            </Button>

            <Button
              variant={isRecording ? "destructive" : "default"}
              onClick={isRecording ? stopRecording : startRecording}
              disabled={isLoading}
              className="gap-2"
            >
              {isRecording ? (
                <MicOff className="h-4 w-4" />
              ) : (
                <Mic className="h-4 w-4" />
              )}
              {isRecording ? 'Dừng ghi âm' : 'Ghi âm'}
            </Button>

            {audioBlob && !pronunciationResult && (
              <Button
                onClick={checkPronunciation}
                disabled={isLoading}
                className="gap-2"
              >
                Kiểm tra phát âm
              </Button>
            )}
          </div>

          {/* Recording indicator */}
          {isRecording && (
            <div className="flex items-center justify-center gap-2 text-red-600">
              <div className="w-3 h-3 bg-red-600 rounded-full animate-pulse"></div>
              <span>Đang ghi âm...</span>
            </div>
          )}

          {/* Pronunciation result */}
          {pronunciationResult && (
            <div className="space-y-4">
              <div className="text-center">
                <div className="flex items-center justify-center gap-2 mb-2">
                  {pronunciationResult.overall_score >= 70 ? (
                    <CheckCircle className="h-6 w-6 text-green-500" />
                  ) : (
                    <XCircle className="h-6 w-6 text-red-500" />
                  )}
                  <span className="text-2xl font-bold">
                    {pronunciationResult.overall_score}/100
                  </span>
                </div>
                <Badge 
                  variant={pronunciationResult.overall_score >= 70 ? "default" : "secondary"}
                  className="text-sm"
                >
                  {pronunciationResult.accuracy_level}
                </Badge>
              </div>

              {/* Feedback */}
              <Alert className={pronunciationResult.overall_score >= 70 ? "border-green-500" : "border-orange-500"}>
                <AlertDescription>
                  <strong>Phản hồi:</strong> {pronunciationResult.feedback}
                </AlertDescription>
              </Alert>

              {/* Recognized text */}
              <div className="bg-gray-50 p-3 rounded-lg">
                <p className="text-sm text-muted-foreground mb-1">Bạn đã nói:</p>
                <p className="font-medium">{pronunciationResult.recognized_text}</p>
              </div>

              {/* Suggestions */}
              {pronunciationResult.suggestions && pronunciationResult.suggestions.length > 0 && (
                <div className="space-y-2">
                  <p className="text-sm font-medium">Gợi ý cải thiện:</p>
                  <ul className="text-sm text-muted-foreground space-y-1">
                    {pronunciationResult.suggestions.map((suggestion, index) => (
                      <li key={index} className="flex items-start gap-2">
                        <span>•</span>
                        <span>{suggestion}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Word-level scores */}
              {pronunciationResult.word_scores && pronunciationResult.word_scores.length > 0 && (
                <div className="space-y-2">
                  <p className="text-sm font-medium">Chi tiết từng từ:</p>
                  <div className="flex flex-wrap gap-2">
                    {pronunciationResult.word_scores.map((wordScore, index) => (
                      <Badge
                        key={index}
                        variant={
                          wordScore.status === 'correct' 
                            ? 'default' 
                            : wordScore.status === 'mispronounced'
                            ? 'secondary'
                            : 'destructive'
                        }
                        className="text-xs"
                      >
                        {wordScore.word} ({wordScore.score}%)
                      </Badge>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Navigation buttons */}
          <div className="flex justify-between items-center pt-4">
            <Button
              variant="outline"
              onClick={previousItem}
              disabled={currentItemIndex === 0}
            >
              Câu trước
            </Button>

            <div className="flex gap-2">
              {pronunciationResult && (
                <Button
                  variant="outline"
                  onClick={retryCurrentItem}
                  className="gap-2"
                >
                  <RotateCcw className="h-4 w-4" />
                  Thử lại
                </Button>
              )}

              <Button
                onClick={nextItem}
                disabled={!pronunciationResult}
              >
                {currentItemIndex === exercise.items.length - 1 ? 'Hoàn thành' : 'Câu tiếp theo'}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Hidden audio element for reference playback */}
      <audio ref={audioRef} style={{ display: 'none' }} />
    </div>
  );
};

export default PronunciationPractice;


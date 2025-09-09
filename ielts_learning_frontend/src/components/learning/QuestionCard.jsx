import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { 
  Volume2, 
  Clock, 
  CheckCircle, 
  XCircle,
  Lightbulb,
  Brain,
  ArrowRight,
  ArrowLeft,
  RotateCcw
} from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';
import useLearningStore from '../../stores/learningStore';
import toast from 'react-hot-toast';

const QuestionCard = () => {
  const {
    currentQuestion,
    currentQuestionIndex,
    questions,
    sessionProgress,
    userAnswers,
    submitAnswer,
    nextQuestion,
    previousQuestion,
    isLoading,
  } = useLearningStore();

  const [selectedAnswer, setSelectedAnswer] = useState('');
  const [showResult, setShowResult] = useState(false);
  const [startTime, setStartTime] = useState(null);
  const [timeSpent, setTimeSpent] = useState(0);
  const [currentResult, setCurrentResult] = useState(null);

  // Reset state when question changes
  useEffect(() => {
    setSelectedAnswer('');
    setShowResult(false);
    setStartTime(Date.now());
    setTimeSpent(0);
    setCurrentResult(null);
  }, [currentQuestion?.id]);

  // Update timer
  useEffect(() => {
    if (startTime && !showResult) {
      const interval = setInterval(() => {
        setTimeSpent(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);

      return () => clearInterval(interval);
    }
  }, [startTime, showResult]);

  const handleAnswerSelect = (answer) => {
    if (!showResult) {
      setSelectedAnswer(answer);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!selectedAnswer) {
      toast.error('Vui lòng chọn một đáp án');
      return;
    }

    const finalTimeSpent = Math.floor((Date.now() - startTime) / 1000);
    const result = await submitAnswer(selectedAnswer, finalTimeSpent);

    if (result.success) {
      setCurrentResult(result.result);
      setShowResult(true);
      setTimeSpent(finalTimeSpent);
    }
  };

  const handleNextQuestion = () => {
    const hasNext = nextQuestion();
    if (!hasNext) {
      // Session completed
      toast.success('Hoàn thành phiên học!');
    }
  };

  const handlePreviousQuestion = () => {
    previousQuestion();
  };

  const playAudio = () => {
    if (currentQuestion?.audio_url) {
      const audio = new Audio(currentQuestion.audio_url);
      audio.play().catch(error => {
        console.error('Error playing audio:', error);
        toast.error('Không thể phát âm thanh');
      });
    }
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  if (!currentQuestion) {
    return (
      <Card className="w-full max-w-4xl mx-auto">
        <CardContent className="flex items-center justify-center h-64">
          <p className="text-muted-foreground">Không có câu hỏi để hiển thị</p>
        </CardContent>
      </Card>
    );
  }

  const progressPercentage = ((currentQuestionIndex + 1) / questions.length) * 100;
  const isAnswered = userAnswers.some(answer => answer.questionId === currentQuestion.id);

  return (
    <div className="w-full max-w-4xl mx-auto space-y-6">
      {/* Progress bar */}
      <div className="space-y-2">
        <div className="flex justify-between items-center text-sm">
          <span className="font-medium">
            Câu {currentQuestionIndex + 1} / {questions.length}
          </span>
          <div className="flex items-center gap-2">
            <Clock className="h-4 w-4" />
            <span>{formatTime(timeSpent)}</span>
          </div>
        </div>
        <Progress value={progressPercentage} className="h-2" />
      </div>

      {/* Question card */}
      <Card className="w-full">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Badge variant="outline">{currentQuestion.level}</Badge>
              <Badge variant="secondary">{currentQuestion.skill_type}</Badge>
              <Badge variant="outline">{currentQuestion.topic}</Badge>
            </div>
            <div className="flex items-center gap-2">
              {currentQuestion.audio_url && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={playAudio}
                  className="gap-2"
                >
                  <Volume2 className="h-4 w-4" />
                  Nghe
                </Button>
              )}
              <div className="flex items-center gap-1 text-sm text-muted-foreground">
                <span>Độ khó:</span>
                <div className="flex">
                  {[...Array(5)].map((_, i) => (
                    <div
                      key={i}
                      className={`w-2 h-2 rounded-full mr-1 ${
                        i < currentQuestion.difficulty
                          ? 'bg-orange-500'
                          : 'bg-gray-200'
                      }`}
                    />
                  ))}
                </div>
              </div>
            </div>
          </div>
          <CardTitle className="text-xl leading-relaxed">
            {currentQuestion.question_text}
          </CardTitle>
        </CardHeader>

        <CardContent className="space-y-6">
          {/* Question image */}
          {currentQuestion.image_url && (
            <div className="flex justify-center">
              <img
                src={currentQuestion.image_url}
                alt="Question illustration"
                className="max-w-md rounded-lg shadow-sm"
              />
            </div>
          )}

          {/* Answer options */}
          <div className="grid gap-3">
            {currentQuestion.options?.map((option, index) => {
              const optionLetter = String.fromCharCode(65 + index); // A, B, C, D
              const isSelected = selectedAnswer === option;
              const isCorrect = showResult && option === currentResult?.correctAnswer;
              const isIncorrect = showResult && isSelected && !isCorrect;

              return (
                <Button
                  key={index}
                  variant={
                    isCorrect
                      ? 'default'
                      : isIncorrect
                      ? 'destructive'
                      : isSelected
                      ? 'secondary'
                      : 'outline'
                  }
                  className={`justify-start text-left h-auto p-4 ${
                    showResult ? 'cursor-default' : 'cursor-pointer'
                  }`}
                  onClick={() => handleAnswerSelect(option)}
                  disabled={showResult}
                >
                  <div className="flex items-center gap-3 w-full">
                    <div
                      className={`flex items-center justify-center w-8 h-8 rounded-full border-2 font-bold ${
                        isCorrect
                          ? 'bg-green-500 border-green-500 text-white'
                          : isIncorrect
                          ? 'bg-red-500 border-red-500 text-white'
                          : isSelected
                          ? 'bg-primary border-primary text-primary-foreground'
                          : 'border-muted-foreground'
                      }`}
                    >
                      {optionLetter}
                    </div>
                    <span className="flex-1">{option}</span>
                    {showResult && isCorrect && (
                      <CheckCircle className="h-5 w-5 text-green-500" />
                    )}
                    {showResult && isIncorrect && (
                      <XCircle className="h-5 w-5 text-red-500" />
                    )}
                  </div>
                </Button>
              );
            })}
          </div>

          {/* Submit button */}
          {!showResult && (
            <div className="flex justify-center">
              <Button
                onClick={handleSubmitAnswer}
                disabled={!selectedAnswer || isLoading}
                className="px-8"
              >
                {isLoading ? 'Đang xử lý...' : 'Gửi câu trả lời'}
              </Button>
            </div>
          )}

          {/* Result and explanation */}
          {showResult && currentResult && (
            <div className="space-y-4">
              {/* Result status */}
              <Alert className={currentResult.isCorrect ? 'border-green-500' : 'border-red-500'}>
                <div className="flex items-center gap-2">
                  {currentResult.isCorrect ? (
                    <CheckCircle className="h-5 w-5 text-green-500" />
                  ) : (
                    <XCircle className="h-5 w-5 text-red-500" />
                  )}
                  <span className="font-medium">
                    {currentResult.isCorrect ? 'Chính xác!' : 'Chưa chính xác'}
                  </span>
                  {currentResult.pointsEarned > 0 && (
                    <Badge variant="secondary" className="ml-auto">
                      +{currentResult.pointsEarned} điểm
                    </Badge>
                  )}
                </div>
              </Alert>

              {/* Explanation */}
              {currentResult.explanation && (
                <Card className="bg-blue-50 border-blue-200">
                  <CardContent className="pt-4">
                    <div className="flex items-start gap-2">
                      <Brain className="h-5 w-5 text-blue-600 mt-0.5" />
                      <div>
                        <h4 className="font-medium text-blue-900 mb-2">Giải thích</h4>
                        <p className="text-blue-800">{currentResult.explanation}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Tips */}
              {currentResult.tips && (
                <Card className="bg-yellow-50 border-yellow-200">
                  <CardContent className="pt-4">
                    <div className="flex items-start gap-2">
                      <Lightbulb className="h-5 w-5 text-yellow-600 mt-0.5" />
                      <div>
                        <h4 className="font-medium text-yellow-900 mb-2">Mẹo nhớ</h4>
                        <p className="text-yellow-800">{currentResult.tips}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* AI Explanation */}
              {currentResult.aiExplanation && (
                <Card className="bg-purple-50 border-purple-200">
                  <CardContent className="pt-4">
                    <div className="flex items-start gap-2">
                      <Brain className="h-5 w-5 text-purple-600 mt-0.5" />
                      <div>
                        <h4 className="font-medium text-purple-900 mb-2">Giải thích từ AI</h4>
                        <p className="text-purple-800">{currentResult.aiExplanation.explanation}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          )}

          {/* Navigation buttons */}
          <div className="flex justify-between items-center pt-4">
            <Button
              variant="outline"
              onClick={handlePreviousQuestion}
              disabled={currentQuestionIndex === 0}
              className="gap-2"
            >
              <ArrowLeft className="h-4 w-4" />
              Câu trước
            </Button>

            <div className="flex items-center gap-2">
              <span className="text-sm text-muted-foreground">
                {sessionProgress.questionsCorrect}/{sessionProgress.questionsAttempted} đúng
              </span>
              {sessionProgress.questionsAttempted > 0 && (
                <Badge variant="outline">
                  {Math.round((sessionProgress.questionsCorrect / sessionProgress.questionsAttempted) * 100)}%
                </Badge>
              )}
            </div>

            {showResult && (
              <Button
                onClick={handleNextQuestion}
                className="gap-2"
              >
                {currentQuestionIndex === questions.length - 1 ? 'Hoàn thành' : 'Câu tiếp theo'}
                <ArrowRight className="h-4 w-4" />
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default QuestionCard;


import { create } from 'zustand';
import { questionsAPI, sessionsAPI } from '../lib/api';
import toast from 'react-hot-toast';

const useLearningStore = create((set, get) => ({
  // State
  currentSession: null,
  currentQuestion: null,
  questions: [],
  currentQuestionIndex: 0,
  userAnswers: [],
  sessionProgress: {
    questionsAttempted: 0,
    questionsCorrect: 0,
    totalQuestions: 0,
    startTime: null,
    endTime: null,
  },
  isLoading: false,
  error: null,
  
  // Filters and settings
  filters: {
    level: '',
    skill_type: '',
    topic: '',
    difficulty: null,
    session_type: 'practice', // practice, review, new, weak
  },

  // Actions
  setFilters: (newFilters) => {
    set((state) => ({
      filters: { ...state.filters, ...newFilters }
    }));
  },

  startSession: async (sessionType = 'practice', questionCount = 10) => {
    set({ isLoading: true, error: null });
    
    try {
      const { filters } = get();
      
      // Get questions based on filters
      const response = await questionsAPI.getQuestions({
        ...filters,
        session_type: sessionType,
        per_page: questionCount,
        page: 1,
      });
      
      const questions = response.data.data.questions;
      
      if (questions.length === 0) {
        toast.error('Không tìm thấy câu hỏi phù hợp');
        set({ isLoading: false });
        return { success: false };
      }
      
      // Start learning session
      const sessionResponse = await sessionsAPI.startSession({
        session_type: sessionType,
        question_count: questions.length,
      });
      
      const session = sessionResponse.data.data.session;
      
      set({
        currentSession: session,
        questions,
        currentQuestionIndex: 0,
        currentQuestion: questions[0],
        userAnswers: [],
        sessionProgress: {
          questionsAttempted: 0,
          questionsCorrect: 0,
          totalQuestions: questions.length,
          startTime: new Date(),
          endTime: null,
        },
        isLoading: false,
        error: null,
      });
      
      return { success: true };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể bắt đầu phiên học';
      set({
        isLoading: false,
        error: errorMessage,
      });
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  },

  submitAnswer: async (userAnswer, timeSpent = 0) => {
    const { currentQuestion, currentQuestionIndex, questions, userAnswers, sessionProgress } = get();
    
    if (!currentQuestion) return { success: false };
    
    set({ isLoading: true });
    
    try {
      // Submit answer to backend
      const response = await questionsAPI.submitAnswer(currentQuestion.id, {
        user_answer: userAnswer,
        time_spent: timeSpent,
      });
      
      const result = response.data.data;
      
      // Update user answers
      const newUserAnswer = {
        questionId: currentQuestion.id,
        userAnswer,
        isCorrect: result.is_correct,
        correctAnswer: result.correct_answer,
        explanation: result.explanation,
        tips: result.tips,
        timeSpent,
        aiExplanation: result.ai_explanation,
        pointsEarned: result.points_earned || 0,
      };
      
      const updatedUserAnswers = [...userAnswers, newUserAnswer];
      
      // Update session progress
      const updatedProgress = {
        ...sessionProgress,
        questionsAttempted: sessionProgress.questionsAttempted + 1,
        questionsCorrect: sessionProgress.questionsCorrect + (result.is_correct ? 1 : 0),
      };
      
      set({
        userAnswers: updatedUserAnswers,
        sessionProgress: updatedProgress,
        isLoading: false,
      });
      
      return { 
        success: true, 
        result: newUserAnswer,
        userStats: result.user_stats 
      };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể gửi câu trả lời';
      set({
        isLoading: false,
        error: errorMessage,
      });
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  },

  nextQuestion: () => {
    const { currentQuestionIndex, questions } = get();
    const nextIndex = currentQuestionIndex + 1;
    
    if (nextIndex < questions.length) {
      set({
        currentQuestionIndex: nextIndex,
        currentQuestion: questions[nextIndex],
      });
      return true;
    }
    
    return false; // No more questions
  },

  previousQuestion: () => {
    const { currentQuestionIndex, questions } = get();
    const prevIndex = currentQuestionIndex - 1;
    
    if (prevIndex >= 0) {
      set({
        currentQuestionIndex: prevIndex,
        currentQuestion: questions[prevIndex],
      });
      return true;
    }
    
    return false; // Already at first question
  },

  goToQuestion: (index) => {
    const { questions } = get();
    
    if (index >= 0 && index < questions.length) {
      set({
        currentQuestionIndex: index,
        currentQuestion: questions[index],
      });
      return true;
    }
    
    return false;
  },

  completeSession: async () => {
    const { currentSession, sessionProgress } = get();
    
    if (!currentSession) return { success: false };
    
    set({ isLoading: true });
    
    try {
      // Complete session on backend
      const response = await sessionsAPI.completeSession(currentSession.id);
      const completedSession = response.data.data.session;
      
      // Update session progress
      const updatedProgress = {
        ...sessionProgress,
        endTime: new Date(),
      };
      
      set({
        sessionProgress: updatedProgress,
        isLoading: false,
      });
      
      return { 
        success: true, 
        session: completedSession,
        progress: updatedProgress 
      };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể hoàn thành phiên học';
      set({
        isLoading: false,
        error: errorMessage,
      });
      toast.error(errorMessage);
      return { success: false, error: errorMessage };
    }
  },

  resetSession: () => {
    set({
      currentSession: null,
      currentQuestion: null,
      questions: [],
      currentQuestionIndex: 0,
      userAnswers: [],
      sessionProgress: {
        questionsAttempted: 0,
        questionsCorrect: 0,
        totalQuestions: 0,
        startTime: null,
        endTime: null,
      },
      error: null,
    });
  },

  getQuestionStats: async () => {
    set({ isLoading: true });
    
    try {
      const response = await questionsAPI.getStats();
      const stats = response.data.data;
      
      set({ isLoading: false });
      return { success: true, stats };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể lấy thống kê';
      set({
        isLoading: false,
        error: errorMessage,
      });
      return { success: false, error: errorMessage };
    }
  },

  getReviewQueue: async (limit = 20) => {
    set({ isLoading: true });
    
    try {
      const response = await questionsAPI.getReviewQueue({ limit });
      const reviewData = response.data.data;
      
      set({ isLoading: false });
      return { success: true, reviewData };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể lấy danh sách ôn tập';
      set({
        isLoading: false,
        error: errorMessage,
      });
      return { success: false, error: errorMessage };
    }
  },

  getTopics: async (level = '', skillType = '') => {
    try {
      const response = await questionsAPI.getTopics({
        level,
        skill_type: skillType,
      });
      
      return { success: true, topics: response.data.data.topics };
      
    } catch (error) {
      const errorMessage = error.response?.data?.message || 'Không thể lấy danh sách chủ đề';
      return { success: false, error: errorMessage };
    }
  },

  clearError: () => set({ error: null }),
}));

export default useLearningStore;


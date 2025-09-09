import axios from 'axios';

// Create axios instance
const api = axios.create({
  baseURL: '/api', // Use relative path for same-origin requests
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post('/api/auth/refresh', {}, {
            headers: {
              Authorization: `Bearer ${refreshToken}`,
            },
          });

          const { access_token } = response.data.data;
          localStorage.setItem('access_token', access_token);

          // Retry original request with new token
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, redirect to login
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (userData) => api.post('/auth/register', userData),
  login: (credentials) => api.post('/auth/login', credentials),
  logout: () => api.post('/auth/logout'),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: (userData) => api.put('/auth/profile', userData),
  changePassword: (passwordData) => api.post('/auth/change-password', passwordData),
};

// Questions API
export const questionsAPI = {
  getQuestions: (params) => api.get('/questions', { params }),
  getQuestion: (id) => api.get(`/questions/${id}`),
  submitAnswer: (id, answerData) => api.post(`/questions/${id}/answer`, answerData),
  getTopics: (params) => api.get('/questions/topics', { params }),
  getStats: () => api.get('/questions/stats'),
  getReviewQueue: (params) => api.get('/questions/review-queue', { params }),
};

// Users API
export const usersAPI = {
  getUsers: (params) => api.get('/users', { params }),
  getUser: (id) => api.get(`/users/${id}`),
  updateUser: (id, userData) => api.put(`/users/${id}`, userData),
  deleteUser: (id) => api.delete(`/users/${id}`),
};

// Learning Sessions API
export const sessionsAPI = {
  startSession: (sessionData) => api.post('/sessions/start', sessionData),
  updateSession: (id, sessionData) => api.put(`/sessions/${id}`, sessionData),
  completeSession: (id) => api.post(`/sessions/${id}/complete`),
  getSessionHistory: (params) => api.get('/sessions/history', { params }),
};

// Flashcards API
export const flashcardsAPI = {
  getFlashcards: (params) => api.get('/flashcards', { params }),
  createFlashcard: (cardData) => api.post('/flashcards', cardData),
  updateFlashcard: (id, cardData) => api.put(`/flashcards/${id}`, cardData),
  reviewFlashcard: (id, reviewData) => api.put(`/flashcards/${id}/review`, reviewData),
  getFlashcardStats: () => api.get('/flashcards/stats'),
};

// AI API
export const aiAPI = {
  explainAnswer: (explanationData) => api.post('/ai/explain', explanationData),
  assessWriting: (writingData) => api.post('/ai/assess-writing', writingData),
  assessSpeaking: (speakingData) => api.post('/ai/assess-speaking', speakingData),
  generateQuestions: (generationData) => api.post('/ai/generate-questions', generationData),
};

// Speech API
export const speechAPI = {
  textToSpeech: (textData) => api.post('/speech/text-to-speech', textData),
  speechToText: (audioData) => api.post('/speech/speech-to-text', audioData),
  checkPronunciation: (pronunciationData) => api.post('/speech/pronunciation-check', pronunciationData),
};

export default api;


import axios from 'axios';

const rawApiUrl = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:5000').replace(/\/+$/, '');
const API_BASE_URL = rawApiUrl.endsWith('/api') ? rawApiUrl : `${rawApiUrl}/api`;

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('ais_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('ais_token');
      localStorage.removeItem('ais_user');
      if (
        !window.location.pathname.startsWith('/login') &&
        !window.location.pathname.startsWith('/register') &&
        window.location.pathname !== '/'
      ) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (payload) => api.post('/auth/register', payload),
  login: (payload) => api.post('/auth/login', payload),
  me: () => api.get('/auth/me'),
  updateProfile: (payload) => api.put('/auth/profile', payload),
};

export const dashboardApi = {
  getDashboard: () => api.get('/dashboard'),
};

export const interviewApi = {
  uploadResume: (file) => {
    const formData = new FormData();
    formData.append('resume', file);
    return api.post('/interview/resume', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  start: (payload) => api.post('/interview/start', payload),
  getSession: (id) => api.get(`/interview/${id}`),
  submitAnswer: (id, payload) => api.post(`/interview/${id}/answer`, payload),
  nextQuestion: (id) => api.post(`/interview/${id}/next`),
  skipQuestion: (id) => api.post(`/interview/${id}/skip`),
  complete: (id, payload = {}) => api.post(`/interview/${id}/complete`, payload),
  getReport: (id) => api.get(`/interview/${id}/report`),
  downloadReportPdf: (id) =>
    api.get(`/interview/${id}/report/pdf`, { responseType: 'blob' }),
  explainMistake: (id, responseId) =>
    api.post(`/interview/${id}/explain-mistake`, { response_id: responseId }),
  history: () => api.get('/interview/history'),
  remove: (id) => api.delete(`/interview/${id}`),
};

export const assistantApi = {
  chat: (payload) => api.post('/assistant/chat', payload),
};

export const aiApi = {
  getStatus: () => api.get('/ai/status'),
  configure: (payload) => api.post('/ai/configure', payload),
};

export default api;

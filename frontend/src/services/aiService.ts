import api from './api';

export const aiService = {
  generate: (data: { type: string; title?: string; context: string }) =>
    api.post('/ai/generate', data),
  chat: (data: { question: string; history?: any[] }) =>
    api.post('/ai/chat', data),
  history: () => api.get('/ai/history'),
};

import api from './api';

export const learningService = {
  list: (params?: any) => api.get('/learning/', { params }),
  create: (data: any) => api.post('/learning/', data),
  get: (id: number) => api.get(`/learning/${id}`),
  submit: (taskId: number, notes?: string) =>
    api.post(`/learning/${taskId}/submit`, { notes: notes || '' }),
  overview: () => api.get('/learning/stats/overview'),
};

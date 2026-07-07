import api from './api';

export const surveyService = {
  submit: (data: any) => api.post('/survey/submit', data),
  stats: () => api.get('/survey/stats'),
  report: () => api.get('/survey/report'),
  list: (params?: any) => api.get('/survey/list', { params }),
  delete: (id: number) => api.delete(`/survey/${id}`),
};

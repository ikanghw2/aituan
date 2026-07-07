import api from './api';

export const activityService = {
  list: (params?: any) => api.get('/activities/', { params }),
  create: (data: any) => api.post('/activities/', data),
  get: (id: number) => api.get(`/activities/${id}`),
  update: (id: number, data: any) => api.put(`/activities/${id}`, data),
  signin: (id: number) => api.post(`/activities/${id}/signin`),
  register: (id: number) => api.post(`/activities/${id}/register`),
};

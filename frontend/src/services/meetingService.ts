import api from './api';

export const meetingService = {
  list: (params?: any) => api.get('/meetings/', { params }),
  create: (data: any) => api.post('/meetings/', data),
  get: (id: number) => api.get(`/meetings/${id}`),
  update: (id: number, data: any) => api.put(`/meetings/${id}`, data),
  signin: (id: number) => api.post(`/meetings/${id}/signin`),
  attendees: (id: number) => api.get(`/meetings/${id}/attendees`),
};

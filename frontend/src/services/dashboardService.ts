import api from './api';

export const dashboardService = {
  stats: () => api.get('/dashboard/stats'),
  calendar: (start?: string, end?: string) =>
    api.get('/dashboard/calendar', { params: { start, end } }),
};

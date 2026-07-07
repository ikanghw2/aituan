import api from './api';

export const layoutTemplateService = {
  list: () => api.get('/layout-templates/'),
  get: (id: number) => api.get(`/layout-templates/${id}`),
};
import api from './api';

export const templateService = {
  list: () => api.get('/templates/'),
  upload: (file: File, name?: string, description?: string, category?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (name) formData.append('name', name);
    if (description) formData.append('description', description);
    if (category) formData.append('category', category);
    return api.post('/templates/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  delete: (id: number) => api.delete(`/templates/${id}`),
};

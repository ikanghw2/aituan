import api from './api';

export const logoService = {
  list: () => api.get('/logo/list'),
  upload: (file: File, name?: string) => {
    const form = new FormData();
    form.append('file', file);
    if (name) form.append('name', name);
    return api.post('/logo/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 60000,
    });
  },
  delete: (id: number) => api.delete(`/logo/${id}`),
};

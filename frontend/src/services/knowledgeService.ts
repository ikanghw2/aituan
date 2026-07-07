import api from './api';

export const knowledgeService = {
  list: (params?: any) => api.get('/knowledge/', { params }),
  upload: (file: File, category?: string, tags?: string) => {
    const formData = new FormData();
    formData.append('file', file);
    if (category) formData.append('category', category);
    if (tags) formData.append('tags', tags);
    return api.post('/knowledge/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  delete: (id: number) => api.delete(`/knowledge/${id}`),
  search: (query: string) => api.post('/knowledge/search', { query }),
  importWeb: (url: string, category?: string, tags?: string) =>
    api.post('/knowledge/web-import', { url, category: category || '其他', tags: tags || '' }),
};

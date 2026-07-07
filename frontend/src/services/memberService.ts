import api from './api';

export const memberService = {
  list: (params?: any) => api.get('/members/', { params }),
  get: (id: number) => api.get(`/members/${id}`),
  update: (id: number, data: any) => api.put(`/members/${id}`, data),
  importExcel: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/members/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  listDues: (userId: number) => api.get(`/members/${userId}/dues`),
  createDue: (data: any) => api.post('/members/dues', data),
  updateDue: (id: number, data: any) => api.put(`/members/dues/${id}`, data),
  updateWeworkId: (userId: number, weworkUserid: string) =>
    api.put(`/members/${userId}/wework-id`, { wework_userid: weworkUserid }),
};

import api from './api';

export const agentService = {
  chat: (question: string) => api.post('/agent/chat', { question }),
  previewPpt: (theme: string, requirements?: string, pageCount?: number) =>
    api.post('/agent/preview-ppt', { theme, requirements: requirements || '', page_count: pageCount || 8 }, { timeout: 120000 }),
  generatePpt: (theme: string, requirements?: string, layoutTemplateId?: number, logoId?: number, pageCount?: number, outline?: any) =>
    api.post('/agent/generate-ppt', {
      theme, requirements: requirements || '',
      layout_template_id: layoutTemplateId || 0,
      logo_id: logoId || 0,
      page_count: pageCount || 8, outline
    }, { timeout: 300000 }),
  generatePptImage: (theme: string, requirements?: string, style?: string, presenter?: string, date?: string, pageCount?: number, previewOnly?: boolean, logoId?: number) =>
    api.post('/agent/generate-ppt-image', {
      theme, requirements: requirements || '', style: style || '',
      presenter: presenter || '', date: date || '',
      page_count: pageCount || 8, preview_only: previewOnly || false, logo_id: logoId || 0,
    }, { timeout: 600000 }),
  generateLearning: (category?: string) =>
    api.post('/agent/generate-learning', { category: category || '' }),
  generatePptFromImages: (outputDir: string, pageCount: number) =>
    api.post('/agent/generate-ppt-from-images', { output_dir: outputDir, page_count: pageCount }, { timeout: 120000 }),
};

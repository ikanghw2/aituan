import React, { useState } from 'react';
import { Table, Button, Upload, Tag, Typography, Space, message, Modal, Input, Select, Tabs } from 'antd';
import { UploadOutlined, DeleteOutlined, FileTextOutlined, LinkOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { knowledgeService } from '@/services/knowledgeService';

const categoryColors: Record<string, string> = {
  '政治理论': 'red',
  '团务知识': 'blue',
  '时事政策': 'green',
  '榜样故事': 'gold',
  '其他': 'default',
};

const KnowledgePage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [uploadOpen, setUploadOpen] = useState(false);
  const [category, setCategory] = useState<string>('');
  const queryClient = useQueryClient();

  // ── Web import state ──
  const [webImportOpen, setWebImportOpen] = useState(false);
  const [webUrl, setWebUrl] = useState('');
  const [webCategory, setWebCategory] = useState<string>('其他');

  const { data, isLoading } = useQuery({
    queryKey: ['knowledge', page],
    queryFn: () => knowledgeService.list({ page, page_size: 20 }),
  });

  const uploadMutation = useMutation({
    mutationFn: (data: { file: File; category?: string; tags?: string }) =>
      knowledgeService.upload(data.file, data.category, data.tags),
    onSuccess: () => {
      message.success('上传成功');
      setUploadOpen(false);
      queryClient.invalidateQueries({ queryKey: ['knowledge'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => knowledgeService.delete(id),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['knowledge'] });
    },
  });

  const webImportMutation = useMutation({
    mutationFn: (data: { url: string; category?: string; tags?: string }) =>
      knowledgeService.importWeb(data.url, data.category, data.tags),
    onSuccess: (res: any) => {
      message.success(`网页导入成功（${res.data?.content_length || ''} 字符）`);
      setWebImportOpen(false);
      setWebUrl('');
      queryClient.invalidateQueries({ queryKey: ['knowledge'] });
    },
    onError: (e: any) => {
      message.error(e?.response?.data?.detail || '网页导入失败');
    },
  });

  const knData = (data as any)?.data;

  const columns = [
    { title: '文档名称', dataIndex: 'title', key: 'title', ellipsis: true,
      render: (v: string, r: any) => <><FileTextOutlined /> {v} {r.doc_type === 'web' && <Tag icon={<LinkOutlined />} color="blue" style={{ fontSize: 10 }}>网页</Tag>}</>,
    },
    { title: '分类', dataIndex: 'category', key: 'category', width: 100,
      render: (v: string) => <Tag color={categoryColors[v] || 'default'}>{v}</Tag>,
    },
    { title: '类型', dataIndex: 'doc_type', key: 'doc_type', width: 80 },
    { title: '大小', dataIndex: 'file_size', key: 'file_size', width: 80,
      render: (v: number) => v ? `${(v / 1024).toFixed(1)}KB` : '-',
    },
    { title: '摘要', dataIndex: 'summary', key: 'summary', ellipsis: true,
      render: (v: string) => v || '-',
    },
    {
      title: '操作', key: 'action', width: 80,
      render: (_: any, record: any) => (
        <Button type="link" danger size="small" icon={<DeleteOutlined />}
          onClick={() => deleteMutation.mutate(record.id)}>删除</Button>
      ),
    },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>知识库管理</Typography.Title>
        <Space>
          <Button icon={<LinkOutlined />} onClick={() => setWebImportOpen(true)}>
            导入网页
          </Button>
          <Button type="primary" icon={<UploadOutlined />} onClick={() => setUploadOpen(true)}>
            上传文档
          </Button>
        </Space>
      </div>
      <Typography.Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
        上传团建材料、政策文件、学习资料或导入网页内容，AI Agent 将基于这些材料回答问题、生成 PPT 和学习内容
      </Typography.Text>

      <Table
        dataSource={knData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: knData?.page || 1,
          pageSize: knData?.page_size || 20,
          total: knData?.total || 0,
          onChange: setPage,
        }}
      />

      {/* ── Upload Modal ── */}
      <Modal title="上传知识文档" open={uploadOpen} onCancel={() => setUploadOpen(false)} footer={null}>
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Typography.Text strong>分类</Typography.Text>
            <Select
              value={category}
              onChange={setCategory}
              style={{ width: '100%', marginTop: 8 }}
              options={[
                { value: '政治理论', label: '政治理论' },
                { value: '团务知识', label: '团务知识' },
                { value: '时事政策', label: '时事政策' },
                { value: '榜样故事', label: '榜样故事' },
                { value: '其他', label: '其他' },
              ]}
              placeholder="选择分类"
            />
          </div>
          <Upload.Dragger
            accept=".txt,.md,.pdf,.doc,.docx"
            beforeUpload={(file) => {
              uploadMutation.mutate({ file, category, tags: '' });
              return false;
            }}
            showUploadList={false}
          >
            <p className="ant-upload-drag-icon"><UploadOutlined /></p>
            <p>点击或拖拽文件到此区域上传</p>
            <p style={{ color: '#999' }}>支持 txt, md, pdf, doc 格式</p>
          </Upload.Dragger>
        </Space>
      </Modal>

      {/* ── Web Import Modal ── */}
      <Modal title="导入网页内容" open={webImportOpen} onCancel={() => setWebImportOpen(false)} footer={null}>
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Typography.Text strong>网页 URL</Typography.Text>
            <Input
              value={webUrl}
              onChange={(e) => setWebUrl(e.target.value)}
              placeholder="https://example.com/article"
              style={{ marginTop: 8 }}
            />
          </div>
          <div>
            <Typography.Text strong>分类</Typography.Text>
            <Select
              value={webCategory}
              onChange={setWebCategory}
              style={{ width: '100%', marginTop: 8 }}
              options={[
                { value: '政治理论', label: '政治理论' },
                { value: '团务知识', label: '团务知识' },
                { value: '时事政策', label: '时事政策' },
                { value: '榜样故事', label: '榜样故事' },
                { value: '其他', label: '其他' },
              ]}
            />
          </div>
          <Button type="primary" icon={<LinkOutlined />}
            onClick={() => webImportMutation.mutate({ url: webUrl, category: webCategory })}
            loading={webImportMutation.isPending}
            block size="large">
            {webImportMutation.isPending ? '正在抓取...' : '导入'}
          </Button>
        </Space>
      </Modal>
    </div>
  );
};

export default KnowledgePage;

import React, { useState } from 'react';
import { Card, Button, Upload, Typography, Space, message, Modal, Input, List, Tag, Empty } from 'antd';
import { UploadOutlined, DeleteOutlined, FilePptOutlined, CheckOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { templateService } from '@/services/templateService';

const TemplatesPage: React.FC = () => {
  const [uploadOpen, setUploadOpen] = useState(false);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['templates'],
    queryFn: () => templateService.list(),
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => templateService.upload(file, name || file.name, description),
    onSuccess: () => {
      message.success('模板上传成功！可在生成 PPT 时选择使用');
      setUploadOpen(false);
      setName('');
      setDescription('');
      queryClient.invalidateQueries({ queryKey: ['templates'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: number) => templateService.delete(id),
    onSuccess: () => {
      message.success('模板已删除');
      queryClient.invalidateQueries({ queryKey: ['templates'] });
    },
  });

  const templates = (data as any)?.data || [];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>PPT 模板管理</Typography.Title>
        <Button type="primary" icon={<UploadOutlined />} onClick={() => setUploadOpen(true)}>
          上传模板
        </Button>
      </div>
      <Typography.Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
        上传 .pptx 文件作为模板，生成 PPT 时可选择套用模板的主题配色和布局
      </Typography.Text>

      {templates.length === 0 && !isLoading ? (
        <Empty description="暂无模板，请上传一个 .pptx 文件" />
      ) : (
        <List
          loading={isLoading}
          dataSource={templates}
          renderItem={(item: any) => (
            <List.Item
              actions={[
                <Button type="link" danger icon={<DeleteOutlined />}
                  onClick={() => deleteMutation.mutate(item.id)}>删除</Button>
              ]}
            >
              <List.Item.Meta
                avatar={<FilePptOutlined style={{ fontSize: 32, color: '#d4380d' }} />}
                title={item.name}
                description={
                  <Space>
                    <Tag>{item.category || '默认'}</Tag>
                    {item.description && <span>{item.description}</span>}
                  </Space>
                }
              />
            </List.Item>
          )}
        />
      )}

      <Modal title="上传 PPT 模板" open={uploadOpen} onCancel={() => setUploadOpen(false)} footer={null}>
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Typography.Text strong>模板名称</Typography.Text>
            <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="留空则使用文件名" style={{ marginTop: 4 }} />
          </div>
          <div>
            <Typography.Text strong>描述（选填）</Typography.Text>
            <Input.TextArea value={description} onChange={(e) => setDescription(e.target.value)} rows={2} style={{ marginTop: 4 }} />
          </div>
          <Upload.Dragger
            accept=".pptx"
            beforeUpload={(file) => {
              uploadMutation.mutate(file);
              return false;
            }}
            showUploadList={false}
          >
            <p className="ant-upload-drag-icon"><UploadOutlined /></p>
            <p>点击或拖拽 .pptx 文件到此区域</p>
            <p style={{ color: '#999' }}>建议使用空白或简洁版式的模板</p>
          </Upload.Dragger>
        </Space>
      </Modal>
    </div>
  );
};

export default TemplatesPage;

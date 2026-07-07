import React, { useState, useEffect } from 'react';
import { Card, Button, Upload, Typography, Space, message, List, Popconfirm, Image } from 'antd';
import { UploadOutlined, DeleteOutlined } from '@ant-design/icons';
import { logoService } from '@/services/logoService';

const { Title, Text } = Typography;

const LogoPage: React.FC = () => {
  const [logos, setLogos] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const loadLogos = async () => {
    setLoading(true);
    try {
      const res: any = await logoService.list();
      setLogos(res.data || []);
    } catch {
      message.error('加载 Logo 列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadLogos(); }, []);

  const handleUpload = async (file: File) => {
    try {
      await logoService.upload(file, file.name);
      message.success('上传成功');
      loadLogos();
    } catch {
      message.error('上传失败');
    }
    return false;
  };

  const handleDelete = async (id: number) => {
    try {
      await logoService.delete(id);
      message.success('已删除');
      loadLogos();
    } catch {
      message.error('删除失败');
    }
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      <Title level={4}>学校 Logo 管理</Title>
      <Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
        上传学校 Logo，生成 PPT 时可将 Logo 叠加到每页右上角
      </Text>

      <Card style={{ marginBottom: 16 }}>
        <Upload beforeUpload={handleUpload} showUploadList={false} accept="image/png,image/jpeg,image/gif,image/webp">
          <Button icon={<UploadOutlined />}>上传 Logo（PNG/透明背景最佳）</Button>
        </Upload>
      </Card>

      <List
        loading={loading}
        dataSource={logos}
        renderItem={(logo: any) => (
          <List.Item
            actions={[
              <Popconfirm title="确定删除此 Logo？" onConfirm={() => handleDelete(logo.id)}>
                <Button size="small" danger icon={<DeleteOutlined />}>删除</Button>
              </Popconfirm>,
            ]}
          >
            <List.Item.Meta
              avatar={<Image src={logo.url} style={{ width: 60, height: 60, objectFit: 'contain' }} preview />}
              title={logo.name}
              description={logo.created_at}
            />
          </List.Item>
        )}
        locale={{ emptyText: '暂无 Logo，请上传' }}
      />
    </div>
  );
};

export default LogoPage;

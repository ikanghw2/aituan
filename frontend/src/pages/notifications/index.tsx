import React, { useState } from 'react';
import { Table, Button, Space, Tag, Modal, Form, Input, Select, message, Typography } from 'antd';
import { PlusOutlined, SendOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '@/services/api';
import dayjs from 'dayjs';

const channelMap: Record<string, string> = {
  wework_app: '企业微信应用',
  wework_bot: '群机器人',
};

const statusMap: Record<string, { color: string; label: string }> = {
  pending: { color: 'orange', label: '待发送' },
  sent: { color: 'green', label: '已发送' },
  failed: { color: 'red', label: '失败' },
};

const NotificationsPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [modalOpen, setModalOpen] = useState(false);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['notifications', page],
    queryFn: () => api.get('/notifications/', { params: { page, page_size: 20 } }),
  });

  const sendMutation = useMutation({
    mutationFn: (values: any) => api.post('/notifications/', values),
    onSuccess: () => {
      message.success('通知已发送');
      setModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ['notifications'] });
    },
  });

  const notifData = (data as any)?.data;

  const columns = [
    {
      title: '标题', dataIndex: 'title', key: 'title', width: 200, ellipsis: true,
    },
    { title: '渠道', dataIndex: 'channel', key: 'channel', width: 100,
      render: (v: string) => channelMap[v] || v,
    },
    { title: '目标', dataIndex: 'target_type', key: 'target_type', width: 80,
      render: (v: string) => {
        const map: Record<string, string> = { all: '全部', class: '班级', user: '个人' };
        return map[v] || v;
      },
    },
    { title: '状态', dataIndex: 'status', key: 'status', width: 80,
      render: (v: string) => {
        const s = statusMap[v];
        return s ? <Tag color={s.color}>{s.label}</Tag> : v;
      },
    },
    { title: '发送时间', dataIndex: 'sent_at', key: 'sent_at', width: 160,
      render: (v: string) => v ? dayjs(v).format('YYYY-MM-DD HH:mm') : '-',
    },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>消息通知</Typography.Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          发送通知
        </Button>
      </div>

      <Table
        dataSource={notifData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: notifData?.page || 1,
          pageSize: notifData?.page_size || 20,
          total: notifData?.total || 0,
          onChange: setPage,
        }}
      />

      <Modal
        title="发送通知"
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        footer={null}
        width={600}
      >
        <Form layout="vertical" onFinish={(values) => sendMutation.mutate(values)}>
          <Form.Item name="title" label="通知标题" rules={[{ required: true }]}>
            <Input placeholder="如：团日活动通知" />
          </Form.Item>
          <Form.Item name="content" label="通知内容" rules={[{ required: true }]}>
            <Input.TextArea rows={4} placeholder="请输入通知内容..." />
          </Form.Item>
          <Form.Item name="channel" label="发送渠道" initialValue="wework_app">
            <Select>
              <Select.Option value="wework_app">企业微信应用消息</Select.Option>
              <Select.Option value="wework_bot">企业微信群机器人</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="target_type" label="发送目标" initialValue="all">
            <Select>
              <Select.Option value="all">全体团员</Select.Option>
              <Select.Option value="class">指定班级</Select.Option>
              <Select.Option value="user">指定个人</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="target_ids" label="目标ID（选填）">
            <Input placeholder="多个用逗号分隔，如：001,002" />
          </Form.Item>
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              icon={<SendOutlined />}
              block
              loading={sendMutation.isPending}
            >
              发送通知
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default NotificationsPage;

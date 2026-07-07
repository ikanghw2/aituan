import React, { useState } from 'react';
import { Table, Button, Space, Tag, Modal, Form, Input, Select, DatePicker, message, Typography } from 'antd';
import { PlusOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { meetingService } from '@/services/meetingService';
import dayjs from 'dayjs';

const meetingTypeMap: Record<string, string> = {
  branch_general: '支部大会',
  branch_committee: '支委会',
  group_meeting: '团小组会',
  league_class: '团课',
  organization_life: '组织生活会',
};

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  published: { color: 'blue', label: '已发布' },
  in_progress: { color: 'processing', label: '进行中' },
  completed: { color: 'success', label: '已完成' },
  cancelled: { color: 'error', label: '已取消' },
};

const MeetingsPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [modalOpen, setModalOpen] = useState(false);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['meetings', page],
    queryFn: () => meetingService.list({ page, page_size: 20 }),
  });

  const createMutation = useMutation({
    mutationFn: (values: any) => meetingService.create({
      ...values,
      meeting_date: values.meeting_date.toISOString(),
    }),
    onSuccess: () => {
      message.success('会议已创建');
      setModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ['meetings'] });
    },
  });

  const meetingsData = (data as any)?.data;

  const columns = [
    { title: '会议标题', dataIndex: 'title', key: 'title', ellipsis: true },
    { title: '类型', dataIndex: 'type', key: 'type', width: 100,
      render: (v: string) => meetingTypeMap[v] || v,
    },
    { title: '时间', dataIndex: 'meeting_date', key: 'meeting_date', width: 160,
      render: (v: string) => dayjs(v).format('YYYY-MM-DD HH:mm'),
    },
    { title: '地点', dataIndex: 'location', key: 'location', width: 120, ellipsis: true },
    { title: '状态', dataIndex: 'status', key: 'status', width: 80,
      render: (v: string) => {
        const s = statusMap[v];
        return s ? <Tag color={s.color}>{s.label}</Tag> : v;
      },
    },
    {
      title: '操作', key: 'action', width: 200,
      render: (_: any, record: any) => (
        <Space>
          <Button type="link" size="small" onClick={() => handleSignin(record.id)} icon={<CheckCircleOutlined />}>
            签到
          </Button>
          <Button type="link" size="small">
            详情
          </Button>
        </Space>
      ),
    },
  ];

  const handleSignin = async (id: number) => {
    try {
      await meetingService.signin(id);
      message.success('签到成功');
    } catch {
      // error is handled by interceptor
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>三会两制一课</Typography.Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalOpen(true)}>
          创建会议
        </Button>
      </div>

      <Table
        dataSource={meetingsData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: meetingsData?.page || 1,
          pageSize: meetingsData?.page_size || 20,
          total: meetingsData?.total || 0,
          onChange: setPage,
        }}
      />

      <Modal
        title="创建会议/团课"
        open={modalOpen}
        onCancel={() => setModalOpen(false)}
        footer={null}
        width={600}
      >
        <Form
          layout="vertical"
          onFinish={(values) => createMutation.mutate(values)}
          initialValues={{ type: 'branch_general' }}
        >
          <Form.Item name="title" label="会议标题" rules={[{ required: true }]}>
            <Input placeholder="请输入会议标题" />
          </Form.Item>
          <Form.Item name="type" label="会议类型" rules={[{ required: true }]}>
            <Select>
              {Object.entries(meetingTypeMap).map(([k, v]) => (
                <Select.Option key={k} value={k}>{v}</Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="meeting_date" label="会议时间" rules={[{ required: true }]}>
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="location" label="地点">
            <Input placeholder="请输入地点" />
          </Form.Item>
          <Form.Item name="agenda" label="议程">
            <Input.TextArea rows={4} placeholder="请输入会议议程" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block loading={createMutation.isPending}>
              创建
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default MeetingsPage;

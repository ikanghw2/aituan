import React, { useState } from 'react';
import { Table, Button, Space, Tag, Modal, Form, Input, DatePicker, message, Typography, Tabs, Card, Row, Col, Statistic } from 'antd';
import { PlusOutlined, RobotOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { activityService } from '@/services/activityService';
import { aiService } from '@/services/aiService';
import dayjs from 'dayjs';

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  pending_review: { color: 'orange', label: '待审批' },
  approved: { color: 'blue', label: '已通过' },
  in_progress: { color: 'processing', label: '进行中' },
  completed: { color: 'success', label: '已完成' },
  cancelled: { color: 'error', label: '已取消' },
};

const ActivitiesPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [aiPlanOpen, setAiPlanOpen] = useState(false);
  const [aiNewsOpen, setAiNewsOpen] = useState<{ open: boolean; activityId?: number; title?: string }>({ open: false });
  const [planForm] = Form.useForm();
  const [newsResult, setNewsResult] = useState('');
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['activities', page],
    queryFn: () => activityService.list({ page, page_size: 20 }),
  });

  const createMutation = useMutation({
    mutationFn: (values: any) => activityService.create({
      ...values,
      activity_date: values.activity_date.toISOString(),
      deadline: values.deadline?.toISOString(),
    }),
    onSuccess: () => {
      message.success('活动已创建');
      setCreateOpen(false);
      queryClient.invalidateQueries({ queryKey: ['activities'] });
    },
  });

  const aiPlanMutation = useMutation({
    mutationFn: (values: { theme: string; description: string }) =>
      aiService.generate({ type: 'plan', context: `活动主题：${values.theme}\n活动要求：${values.description}` }),
    onSuccess: (res: any) => {
      planForm.setFieldsValue({ plan: res.data.content });
      message.success('AI 策划方案已生成');
    },
  });

  const aiNewsMutation = useMutation({
    mutationFn: (context: string) => aiService.generate({ type: 'news', context }),
    onSuccess: (res: any) => {
      setNewsResult(res.data.content);
      message.success('AI 新闻稿已生成');
    },
  });

  const activitiesData = (data as any)?.data;

  const columns = [
    { title: '活动标题', dataIndex: 'title', key: 'title', ellipsis: true },
    { title: '主题', dataIndex: 'theme', key: 'theme', width: 120, ellipsis: true },
    { title: '时间', dataIndex: 'activity_date', key: 'activity_date', width: 160,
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
      title: '操作', key: 'action', width: 280,
      render: (_: any, record: any) => (
        <Space>
          <Button type="link" size="small" icon={<CheckCircleOutlined />}>签到</Button>
          <Button type="link" size="small" icon={<RobotOutlined />}
            onClick={() => setAiNewsOpen({ open: true, activityId: record.id, title: record.title })}>
            AI 新闻稿
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Typography.Title level={4} style={{ margin: 0 }}>团日活动</Typography.Title>
        <Space>
          <Button onClick={() => setAiPlanOpen(true)} icon={<RobotOutlined />}>AI 策划</Button>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>创建活动</Button>
        </Space>
      </div>

      <Table
        dataSource={activitiesData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: activitiesData?.page || 1,
          pageSize: activitiesData?.page_size || 20,
          total: activitiesData?.total || 0,
          onChange: setPage,
        }}
      />

      {/* Create Activity Modal */}
      <Modal title="创建活动" open={createOpen} onCancel={() => setCreateOpen(false)} footer={null} width={600}>
        <Form layout="vertical" onFinish={(values) => createMutation.mutate(values)}>
          <Form.Item name="title" label="活动标题" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="theme" label="活动主题"><Input /></Form.Item>
          <Form.Item name="description" label="活动描述"><Input.TextArea rows={3} /></Form.Item>
          <Form.Item name="location" label="地点"><Input /></Form.Item>
          <Form.Item name="activity_date" label="活动时间" rules={[{ required: true }]}>
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="plan" label="策划方案"><Input.TextArea rows={4} /></Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block loading={createMutation.isPending}>创建活动</Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* AI Plan Modal */}
      <Modal title="AI 生成活动策划" open={aiPlanOpen} onCancel={() => setAiPlanOpen(false)} footer={null} width={600}>
        <Form form={planForm} layout="vertical" onFinish={(values) => aiPlanMutation.mutate(values)}>
          <Form.Item name="theme" label="活动主题" rules={[{ required: true }]}>
            <Input placeholder="如：学习二十大精神" />
          </Form.Item>
          <Form.Item name="description" label="具体要求">
            <Input.TextArea rows={3} placeholder="描述活动的具体要求和期望" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={aiPlanMutation.isPending} icon={<RobotOutlined />} block>
              AI 生成策划方案
            </Button>
          </Form.Item>
          <Form.Item name="plan" label="生成的策划方案">
            <Input.TextArea rows={10} />
          </Form.Item>
        </Form>
      </Modal>

      {/* AI News Modal */}
      <Modal title={`AI 生成新闻稿 - ${aiNewsOpen.title || ''}`} open={aiNewsOpen.open}
        onCancel={() => setAiNewsOpen({ open: false })} footer={null} width={600}>
        <Input.TextArea
          placeholder="请输入活动信息，包括时间、地点、参与人员、活动过程等..."
          rows={5}
          id="ai-news-context"
        />
        <Button
          type="primary"
          icon={<RobotOutlined />}
          style={{ marginTop: 12 }}
          onClick={() => {
            const context = (document.getElementById('ai-news-context') as HTMLTextAreaElement)?.value;
            if (context) aiNewsMutation.mutate(context);
            else message.warning('请输入活动信息');
          }}
          loading={aiNewsMutation.isPending}
          block
        >
          AI 生成新闻稿
        </Button>
        {newsResult && (
          <div style={{ marginTop: 16 }}>
            <Typography.Title level={5}>生成结果</Typography.Title>
            <div style={{ whiteSpace: 'pre-wrap', background: '#f5f5f5', padding: 16, borderRadius: 8 }}>
              {newsResult}
            </div>
            <Button
              type="primary"
              style={{ marginTop: 12 }}
              onClick={async () => {
                if (aiNewsOpen.activityId) {
                  await activityService.update(aiNewsOpen.activityId, { news_draft: newsResult });
                  message.success('新闻稿已保存到活动');
                  queryClient.invalidateQueries({ queryKey: ['activities'] });
                }
              }}
            >
              保存到活动
            </Button>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default ActivitiesPage;

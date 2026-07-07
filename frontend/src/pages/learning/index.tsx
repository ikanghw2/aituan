import React, { useState } from 'react';
import { Table, Button, Tag, Typography, Space, message, Modal, Input, Select, Card, Row, Col, Statistic, DatePicker, Form, Divider } from 'antd';
import { PlusOutlined, RobotOutlined, CheckCircleOutlined, BookOutlined, WechatOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { learningService } from '@/services/learningService';
import { agentService } from '@/services/agentService';
import dayjs from 'dayjs';

const categoryColors: Record<string, string> = {
  '政治理论': 'red',
  '团务知识': 'blue',
  '时事政策': 'green',
  '榜样故事': 'gold',
};

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  published: { color: 'blue', label: '已发布' },
  completed: { color: 'success', label: '已完成' },
};

const LearningPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [aiGenOpen, setAiGenOpen] = useState(false);
  const [aiContent, setAiContent] = useState<any>(null);
  const [aiLoading, setAiLoading] = useState(false);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['learning', page],
    queryFn: () => learningService.list({ page, page_size: 20 }),
  });

  const { data: overviewData } = useQuery({
    queryKey: ['learning-overview'],
    queryFn: () => learningService.overview(),
  });

  const createMutation = useMutation({
    mutationFn: (values: any) => learningService.create(values),
    onSuccess: () => {
      message.success('学习任务已发布');
      setCreateOpen(false);
      queryClient.invalidateQueries({ queryKey: ['learning'] });
    },
  });

  const submitMutation = useMutation({
    mutationFn: (taskId: number) => learningService.submit(taskId),
    onSuccess: () => {
      message.success('学习打卡成功');
      queryClient.invalidateQueries({ queryKey: ['learning'] });
    },
  });

  const handleAiGenerate = async (category: string) => {
    setAiLoading(true);
    try {
      const res: any = await agentService.generateLearning(category);
      setAiContent(res.data);
    } catch {
      message.error('AI 生成失败');
    } finally {
      setAiLoading(false);
    }
  };

  const overview = (overviewData as any)?.data;
  const learnData = (data as any)?.data;
  const currentUser = JSON.parse(localStorage.getItem('user') || '{}');

  const columns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true,
      render: (v: string) => <><BookOutlined /> {v}</>,
    },
    { title: '分类', dataIndex: 'category', key: 'category', width: 80,
      render: (v: string) => <Tag color={categoryColors[v]}>{v}</Tag>,
    },
    { title: '推送日期', dataIndex: 'scheduled_date', key: 'scheduled_date', width: 100,
      render: (v: string) => v || '-',
    },
    { title: '完成率', key: 'completion', width: 80,
      render: (_: any, r: any) => {
        const rate = r.total_members ? Math.round((r.completed_count / r.total_members) * 100) : 0;
        return <span>{rate}%</span>;
      },
    },
    { title: '状态', dataIndex: 'status', key: 'status', width: 70,
      render: (v: string) => {
        const s = statusMap[v];
        return s ? <Tag color={s.color}>{s.label}</Tag> : v;
      },
    },
    { title: '企微推送', dataIndex: 'push_to_wework', key: 'push_to_wework', width: 70,
      render: (v: number) => v ? <Tag color="green">已推送</Tag> : <Tag>否</Tag>,
    },
    {
      title: '操作', key: 'action', width: 150,
      render: (_: any, record: any) => (
        <Space>
          <Button type="link" size="small" icon={<CheckCircleOutlined />}
            onClick={() => submitMutation.mutate(record.id)}>打卡</Button>
          <Button type="link" size="small">详情</Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Typography.Title level={4} style={{ margin: 0, marginBottom: 16 }}>团员每日一学</Typography.Title>

      <Row gutter={16} style={{ marginBottom: 16 }}>
        <Col span={6}>
          <Card size="small"><Statistic title="总任务数" value={overview?.total_tasks || 0} prefix={<BookOutlined />} /></Card>
        </Col>
        <Col span={6}>
          <Card size="small"><Statistic title="本周任务" value={overview?.this_week || 0} /></Card>
        </Col>
        <Col span={6}>
          <Card size="small"><Statistic title="我的完成" value={overview?.my_completed || 0} prefix={<CheckCircleOutlined />} valueStyle={{ color: '#52c41a' }} /></Card>
        </Col>
        <Col span={6}>
          <Card size="small">
            <Statistic title="今日学习" value={overview?.today_task ? '有任务' : '无'} valueStyle={{ color: overview?.today_task ? '#1677ff' : '#999' }} />
          </Card>
        </Col>
      </Row>

      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <Space>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>发布学习</Button>
          <Button icon={<RobotOutlined />} onClick={() => setAiGenOpen(true)}>AI 生成</Button>
        </Space>
      </div>

      <Table
        dataSource={learnData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: learnData?.page || 1,
          pageSize: learnData?.page_size || 20,
          total: learnData?.total || 0,
          onChange: setPage,
        }}
      />

      {/* Create Modal */}
      <Modal title="发布学习任务" open={createOpen} onCancel={() => setCreateOpen(false)} footer={null} width={600}>
        <Form
          layout="vertical"
          onFinish={(values) => {
            createMutation.mutate({
              ...values,
              scheduled_date: values.scheduled_date?.format('YYYY-MM-DD') || dayjs().format('YYYY-MM-DD'),
            });
          }}
        >
          <Form.Item name="title" label="标题" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="category" label="分类" initialValue="政治理论">
            <Select options={[
              { value: '政治理论', label: '政治理论' },
              { value: '团务知识', label: '团务知识' },
              { value: '时事政策', label: '时事政策' },
              { value: '榜样故事', label: '榜样故事' },
            ]} />
          </Form.Item>
          <Form.Item name="summary" label="摘要"><Input.TextArea rows={2} /></Form.Item>
          <Form.Item name="content" label="学习内容" rules={[{ required: true }]}><Input.TextArea rows={6} /></Form.Item>
          <Form.Item name="scheduled_date" label="推送日期">
            <DatePicker style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block loading={createMutation.isPending}>
              发布并推送
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* AI Generate Modal */}
      <Modal title="AI 生成学习内容" open={aiGenOpen} onCancel={() => { setAiGenOpen(false); setAiContent(null); }} footer={null} width={600}>
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <Select
            placeholder="选择内容方向"
            style={{ width: '100%' }}
            onChange={(v) => handleAiGenerate(v)}
            loading={aiLoading}
            options={[
              { value: '政治理论', label: '政治理论' },
              { value: '团务知识', label: '团务知识' },
              { value: '时事政策', label: '时事政策' },
              { value: '榜样故事', label: '榜样故事' },
            ]}
          />
          {aiContent && (
            <Card>
              <Typography.Title level={5}>{aiContent.title}</Typography.Title>
              <Tag color={categoryColors[aiContent.category]}>{aiContent.category}</Tag>
              <p style={{ color: '#666' }}>{aiContent.summary}</p>
              <Divider />
              <div style={{ whiteSpace: 'pre-wrap' }}>{aiContent.content}</div>
              {aiContent.questions?.length > 0 && (
                <>
                  <Divider />
                  <Typography.Text strong>思考题：</Typography.Text>
                  {aiContent.questions.map((q: string, i: number) => (
                    <p key={i}>{i + 1}. {q}</p>
                  ))}
                </>
              )}
              <Divider />
              <Space>
                <Button type="primary" onClick={() => {
                  learningService.create({
                    title: aiContent.title,
                    content: aiContent.content,
                    summary: aiContent.summary,
                    category: aiContent.category,
                    scheduled_date: dayjs().format('YYYY-MM-DD'),
                    push_to_wework: true,
                  }).then(() => {
                    message.success('已发布并推送到企业微信');
                    setAiGenOpen(false);
                    queryClient.invalidateQueries({ queryKey: ['learning'] });
                  });
                }}>
                  发布并推送
                </Button>
              </Space>
            </Card>
          )}
        </Space>
      </Modal>
    </div>
  );
};

export default LearningPage;

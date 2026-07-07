import React, { useState } from 'react';
import { Table, Button, Input, Space, Tag, Modal, Form, message, Upload, Typography, Row, Col, Tooltip } from 'antd';
import { PlusOutlined, UploadOutlined, DownloadOutlined, SearchOutlined, CheckOutlined, CloseOutlined } from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { memberService } from '@/services/memberService';
import { useAuthStore } from '@/stores/authStore';

const statusMap: Record<string, { color: string; label: string }> = {
  active: { color: 'green', label: '在籍' },
  transferred: { color: 'blue', label: '已转出' },
  graduated: { color: 'default', label: '已毕业' },
  quit: { color: 'red', label: '退团' },
};

const MembersPage: React.FC = () => {
  const [page, setPage] = useState(1);
  const [keyword, setKeyword] = useState('');
  const [dueModal, setDueModal] = useState<{ open: boolean; userId?: number; userName?: string }>({ open: false });
  const queryClient = useQueryClient();
  const user = useAuthStore((s) => s.user);

  const { data, isLoading } = useQuery({
    queryKey: ['members', page, keyword],
    queryFn: () => memberService.list({ page, page_size: 20, keyword }),
  });

  const importMutation = useMutation({
    mutationFn: (file: File) => memberService.importExcel(file),
    onSuccess: () => {
      message.success('导入成功');
      queryClient.invalidateQueries({ queryKey: ['members'] });
    },
  });

  const membersData = (data as any)?.data;

  // 企微 ID 行内编辑
  const [editingWework, setEditingWework] = useState<{ id: number; value: string } | null>(null);

  const updateWeworkMutation = useMutation({
    mutationFn: ({ userId, weworkId }: { userId: number; weworkId: string }) =>
      memberService.updateWeworkId(userId, weworkId),
    onSuccess: () => {
      message.success('企业微信 ID 已更新');
      queryClient.invalidateQueries({ queryKey: ['members'] });
      setEditingWework(null);
    },
    onError: () => message.error('更新失败'),
  });

  const columns = [
    { title: '学号', dataIndex: 'student_id', key: 'student_id', width: 110 },
    { title: '姓名', dataIndex: 'name', key: 'name', width: 80 },
    { title: '班级', dataIndex: 'class_name', key: 'class_name', width: 130 },
    { title: '政治面貌', dataIndex: 'political_status', key: 'political_status', width: 90,
      render: (v: string) => {
        const map: Record<string, string> = { party_member: '中共党员', probationary: '预备党员', league_member: '共青团员', public: '群众' };
        return map[v] || v;
      }
    },
    { title: '状态', dataIndex: 'member_status', key: 'member_status', width: 70,
      render: (v: string) => {
        const s = statusMap[v];
        return s ? <Tag color={s.color}>{s.label}</Tag> : <Tag>未知</Tag>;
      }
    },
    {
      title: '企微 ID', dataIndex: 'wework_userid', key: 'wework_userid', width: 160,
      render: (v: string, record: any) => {
        const isEditing = editingWework?.id === record.id;
        if (isEditing && editingWework) {
          const ew = editingWework;
          return (
            <Input
              size="small"
              value={ew.value}
              onChange={(e) => setEditingWework({ id: ew.id, value: e.target.value })}
              style={{ width: 110 }}
              onPressEnter={() => updateWeworkMutation.mutate({ userId: record.id, weworkId: ew.value })}
              suffix={
                <Space size={2}>
                  <CheckOutlined style={{ color: '#52c41a', cursor: 'pointer' }}
                    onClick={() => updateWeworkMutation.mutate({ userId: record.id, weworkId: ew.value })} />
                  <CloseOutlined style={{ color: '#ff4d4f', cursor: 'pointer' }}
                    onClick={() => setEditingWework(null)} />
                </Space>
              }
            />
          );
        }
        return (
          <Tooltip title="点击编辑">
            <span onClick={() => setEditingWework({ id: record.id, value: v || '' })}
              style={{ cursor: 'pointer', color: v ? undefined : '#bbb' }}>
              {v || <Tag style={{ borderStyle: 'dashed' }}>未设置</Tag>}
            </span>
          </Tooltip>
        );
      },
    },
    {
      title: '操作', key: 'action', width: 100,
      render: (_: any, record: any) => (
        <Space>
          <Button type="link" size="small" onClick={() => setDueModal({ open: true, userId: record.id, userName: record.name })}>
            团费
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Typography.Title level={4}>团员管理</Typography.Title>
      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col span={12}>
          <Space>
            <Input
              placeholder="搜索姓名/学号"
              prefix={<SearchOutlined />}
              value={keyword}
              onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
              style={{ width: 250 }}
              allowClear
            />
          </Space>
        </Col>
        <Col span={12} style={{ textAlign: 'right' }}>
          <Space>
            <Upload
              accept=".xlsx,.xls"
              showUploadList={false}
              beforeUpload={(file) => { importMutation.mutate(file); return false; }}
            >
              <Button icon={<UploadOutlined />}>导入 Excel</Button>
            </Upload>
            <Button icon={<DownloadOutlined />}>导出</Button>
          </Space>
        </Col>
      </Row>

      <Table
        dataSource={membersData?.items || []}
        columns={columns}
        rowKey="id"
        loading={isLoading}
        pagination={{
          current: membersData?.page || 1,
          pageSize: membersData?.page_size || 20,
          total: membersData?.total || 0,
          onChange: setPage,
        }}
      />

      <DueModal
        open={dueModal.open}
        userId={dueModal.userId}
        userName={dueModal.userName}
        onClose={() => setDueModal({ open: false })}
      />
    </div>
  );
};

const DueModal: React.FC<{ open: boolean; userId?: number; userName?: string; onClose: () => void }> = ({ open, userId, userName, onClose }) => {
  const { data } = useQuery({
    queryKey: ['dues', userId],
    queryFn: () => memberService.listDues(userId!),
    enabled: !!userId && open,
  });
  const queryClient = useQueryClient();
  const duesData = (data as any)?.data || [];

  const addMutation = useMutation({
    mutationFn: (values: any) => memberService.createDue({ ...values, user_id: userId }),
    onSuccess: () => {
      message.success('团费记录已添加');
      queryClient.invalidateQueries({ queryKey: ['dues', userId] });
    },
  });

  const handlePay = (dueId: number) => {
    memberService.updateDue(dueId, { status: 'paid', paid_amount: 0.2, paid_at: new Date().toISOString().split('T')[0] });
    message.success('已标记为已缴纳');
    queryClient.invalidateQueries({ queryKey: ['dues', userId] });
  };

  return (
    <Modal title={`团费管理 - ${userName}`} open={open} onCancel={onClose} footer={null} width={500}>
      <Table
        dataSource={duesData}
        rowKey="id"
        size="small"
        columns={[
          { title: '周期', dataIndex: 'period', width: 100 },
          { title: '金额', dataIndex: 'amount', width: 60, render: (v: number) => `¥${v}` },
          { title: '状态', dataIndex: 'status', width: 80,
            render: (v: string) => {
              const map: Record<string, { color: string; label: string }> = { paid: { color: 'green', label: '已缴' }, pending: { color: 'orange', label: '待缴' }, overdue: { color: 'red', label: '逾期' } };
              const s = map[v];
              return s ? <Tag color={s.color}>{s.label}</Tag> : v;
            }
          },
          { title: '缴费日期', dataIndex: 'paid_at', width: 100 },
          {
            title: '操作', key: 'action',
            render: (_: any, record: any) =>
              record.status !== 'paid' ? (
                <Button type="link" size="small" onClick={() => handlePay(record.id)}>标记已缴</Button>
              ) : null,
          },
        ]}
        pagination={false}
      />
      <div style={{ marginTop: 12 }}>
        <Form onFinish={(values) => { addMutation.mutate(values); }} layout="inline">
          <Form.Item name="period" rules={[{ required: true, message: '请输入周期' }]}>
            <Input placeholder="如 2025-Q2" style={{ width: 120 }} />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" icon={<PlusOutlined />} loading={addMutation.isPending}>
              添加周期
            </Button>
          </Form.Item>
        </Form>
      </div>
    </Modal>
  );
};

export default MembersPage;

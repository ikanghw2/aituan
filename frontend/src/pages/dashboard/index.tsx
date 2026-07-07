import React from 'react';
import { Row, Col, Card, Statistic, List, Tag, Typography, Spin, Progress } from 'antd';
import {
  TeamOutlined,
  ScheduleOutlined,
  FlagOutlined,
  WarningOutlined,
  ArrowUpOutlined,
  RiseOutlined,
  StarOutlined,
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { dashboardService } from '@/services/dashboardService';
import dayjs from 'dayjs';

const { Text, Title } = Typography;

const statusColors: Record<string, string> = {
  draft: 'default', published: 'blue', in_progress: 'processing',
  completed: 'success', cancelled: 'error',
};
const statusLabels: Record<string, string> = {
  draft: '草稿', published: '已发布', in_progress: '进行中',
  completed: '已完成', cancelled: '已取消',
};

const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const { data, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => dashboardService.stats(),
  });

  const stats = (data as any)?.data;

  if (isLoading) {
    return <Spin size="large" style={{ display: 'block', margin: '100px auto' }} />;
  }

  // 支部健康度评分（模拟计算）
  const memberScore = Math.min(100, ((stats?.total_members || 0) / 50) * 100);
  const meetingScore = Math.min(100, ((stats?.total_meetings || 0) / 10) * 100);
  const activityScore = Math.min(100, ((stats?.total_activities || 0) / 8) * 100);
  const healthScore = Math.round((memberScore + meetingScore + activityScore) / 3);

  const getHealthColor = (score: number) => {
    if (score >= 80) return '#52c41a';
    if (score >= 60) return '#faad14';
    return '#ff4d4f';
  };

  return (
    <div>
      {/* 页面标题 */}
      <div className="page-header">
        <Title level={4} style={{ margin: 0 }}>工作台概览</Title>
        <Text type="secondary">欢迎回来！以下是支部的整体运行情况</Text>
      </div>

      {/* 支部健康度 */}
      <Card style={{ marginBottom: 24, borderRadius: 12, background: 'linear-gradient(135deg, #c81010 0%, #8b0000 100%)' }}>
        <Row align="middle" gutter={24}>
          <Col xs={24} md={6} style={{ textAlign: 'center' }}>
            <div style={{ position: 'relative', display: 'inline-block' }}>
              <Progress
                type="circle"
                percent={healthScore}
                size={100}
                strokeColor={getHealthColor(healthScore)}
                format={(p) => <span style={{ color: '#fff', fontSize: 22, fontWeight: 700 }}>{p}</span>}
              />
            </div>
            <div style={{ color: 'rgba(255,255,255,0.85)', marginTop: 8, fontSize: 13 }}>
              <StarOutlined style={{ marginRight: 4 }} />支部健康度
            </div>
          </Col>
          <Col xs={24} md={18}>
            <Row gutter={[16, 16]}>
              <Col span={8}>
                <div style={{ color: 'rgba(255,255,255,0.6)', fontSize: 12 }}>团员管理</div>
                <Progress percent={memberScore} strokeColor="#FFD700" size="small" format={() => ''} />
              </Col>
              <Col span={8}>
                <div style={{ color: 'rgba(255,255,255,0.6)', fontSize: 12 }}>会议落实</div>
                <Progress percent={meetingScore} strokeColor="#FFD700" size="small" format={() => ''} />
              </Col>
              <Col span={8}>
                <div style={{ color: 'rgba(255,255,255,0.6)', fontSize: 12 }}>活动开展</div>
                <Progress percent={activityScore} strokeColor="#FFD700" size="small" format={() => ''} />
              </Col>
            </Row>
          </Col>
        </Row>
      </Card>

      {/* 统计卡片 */}
      <Row gutter={[16, 16]}>
        {[
          { key: '/members', icon: <TeamOutlined />, label: '团员总数', value: stats?.total_members || 0, color: '#1677ff' },
          { key: '/meetings', icon: <ScheduleOutlined />, label: '会议总数', value: stats?.total_meetings || 0, color: '#52c41a' },
          { key: '/activities', icon: <FlagOutlined />, label: '活动总数', value: stats?.total_activities || 0, color: '#722ed1' },
          {
            key: null,
            icon: <WarningOutlined />,
            label: '团费状态',
            value: stats?.overdue_dues || 0,
            color: stats?.overdue_dues > 0 ? '#ff4d4f' : '#52c41a',
            suffix: stats?.overdue_dues > 0 ? '人逾期' : '无逾期',
          },
        ].map((item, i) => (
          <Col xs={24} sm={12} lg={6} key={i}>
            <Card
              hoverable
              className="hover-card"
              onClick={() => item.key && navigate(item.key!)}
              style={{ borderRadius: 12, cursor: item.key ? 'pointer' : 'default' }}
            >
              <Statistic
                title={item.label}
                value={item.value}
                prefix={React.cloneElement(item.icon, { style: { color: item.color } })}
                valueStyle={{ color: item.color, fontWeight: 600 }}
                suffix={item.suffix}
              />
            </Card>
          </Col>
        ))}
      </Row>

      {/* 底部：待办 + 最近活动 */}
      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        {/* 待办提醒 */}
        <Col xs={24} lg={12}>
          <Card
            title={<span style={{ fontSize: 15 }}>📌 待办提醒</span>}
            size="small"
            style={{ borderRadius: 12 }}
            bodyStyle={{ minHeight: 120 }}
          >
            {(stats?.upcoming_meetings > 0 || stats?.overdue_dues > 0) ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12, padding: '12px 0' }}>
                {stats?.upcoming_meetings > 0 && (
                  <div style={{
                    display: 'flex', alignItems: 'center', gap: 12,
                    padding: '12px 16px', background: '#f0f5ff', borderRadius: 8,
                    borderLeft: '3px solid #1677ff',
                  }}>
                    <ScheduleOutlined style={{ color: '#1677ff', fontSize: 18 }} />
                    <div>
                      <Text strong style={{ fontSize: 14 }}>未来 7 天有 {stats.upcoming_meetings} 个会议</Text>
                      <br /><Text type="secondary" style={{ fontSize: 12 }}>请提前准备会议议程</Text>
                    </div>
                  </div>
                )}
                {stats?.overdue_dues > 0 && (
                  <div style={{
                    display: 'flex', alignItems: 'center', gap: 12,
                    padding: '12px 16px', background: '#fff2f0', borderRadius: 8,
                    borderLeft: '3px solid #ff4d4f',
                  }}>
                    <WarningOutlined style={{ color: '#ff4d4f', fontSize: 18 }} />
                    <div>
                      <Text strong style={{ fontSize: 14 }}>{stats.overdue_dues} 人团费逾期未缴</Text>
                      <br /><Text type="secondary" style={{ fontSize: 12 }}>请及时催缴</Text>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '24px 0', color: '#999' }}>
                <RiseOutlined style={{ fontSize: 32, color: '#52c41a' }} />
                <p style={{ marginTop: 8 }}>暂无待办事项，继续保持！</p>
              </div>
            )}
          </Card>
        </Col>

        {/* 最近活动 */}
        <Col xs={24} lg={12}>
          <Card
            title={<span style={{ fontSize: 15 }}>🕐 最近活动</span>}
            size="small"
            style={{ borderRadius: 12 }}
            bodyStyle={{ minHeight: 120 }}
          >
            <List
              size="small"
              dataSource={stats?.recent_activities || []}
              renderItem={(item: any) => (
                <List.Item
                  style={{ cursor: 'pointer', padding: '8px 0' }}
                  onClick={() => navigate('/activities')}
                >
                  <List.Item.Meta
                    title={<Text strong>{item.title}</Text>}
                    description={dayjs(item.date).format('MM月DD日 HH:mm')}
                  />
                  <Tag color={statusColors[item.status]}>{statusLabels[item.status]}</Tag>
                </List.Item>
              )}
              locale={{
                emptyText: (
                  <div style={{ textAlign: 'center', padding: '12px 0', color: '#999' }}>
                    <FlagOutlined style={{ fontSize: 24 }} />
                    <p style={{ marginTop: 4 }}>暂无活动记录</p>
                  </div>
                ),
              }}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default DashboardPage;

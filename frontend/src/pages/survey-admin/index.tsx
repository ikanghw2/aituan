import React, { useState } from 'react';
import { Card, Tabs, Statistic, Row, Col, Table, Tag, Progress, Typography, Button, Spin, Descriptions, Alert, Space, Popconfirm, message } from 'antd';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { surveyService } from '@/services/surveyService';
import {
  BarChartOutlined, FileTextOutlined, UnorderedListOutlined,
  ReloadOutlined, TeamOutlined, ClockCircleOutlined,
  ThunderboltOutlined, BugOutlined, ToolOutlined,
  BulbOutlined, CommentOutlined, AuditOutlined, ApartmentOutlined,
  UserOutlined, ProjectOutlined, ExperimentOutlined, DeleteOutlined,
} from '@ant-design/icons';

const { Title, Paragraph, Text } = Typography;

const STEP_LABELS: Record<string, string> = {
  step_1: '1.接收上级任务',
  step_2: '2.撰写活动策划',
  step_3: '3.准备文书材料',
  step_4: '4.通知传达动员',
  step_5: '5.报名统计收集',
  step_6: '6.组织现场签到',
  step_7: '7.团员信息管理',
  step_8: '8.团费收缴管理',
  step_9: '9.组织关系转接',
  step_10: '10.评优推优工作',
  step_11: '11.思想学习组织',
  step_12: '12.工作汇报展示',
  step_13: '13.工作交接传承',
};

const OPTION_COLORS: Record<string, string> = {
  A: '#52c41a',
  B: '#1677ff',
  C: '#faad14',
  D: '#d9d9d9',
};

const OPTION_LABELS: Record<string, string> = {
  A: '专用系统',
  B: '通用工具',
  C: '手工/无',
  D: '不适用',
};

function renderDistTable(dist: Record<string, number> | undefined, title: string) {
  if (!dist || Object.keys(dist).length === 0) return <Text type="secondary">暂无数据</Text>;
  const total = Object.values(dist).reduce((a, b) => a + b, 0);
  return (
    <div>
      {Object.entries(dist)
        .sort((a, b) => (b[1] as number) - (a[1] as number))
        .map(([k, v]) => (
          <div key={k} style={{ marginBottom: 6, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Text style={{ minWidth: 80, fontSize: 13 }}>{k}</Text>
            <Progress
              percent={Math.round((v / total) * 100)}
              size="small"
              format={() => `${v}人`}
              style={{ flex: 1, marginBottom: 0 }}
            />
          </div>
        ))}
    </div>
  );
}

function topN(dist: Record<string, number> | undefined, n: number): string {
  if (!dist) return '暂无数据';
  const items = Object.entries(dist).sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, n);
  return items.map(([k, v]) => `${k}（${v}人）`).join('、');
}

function clusterPainPoints(dist: Record<string, number> | undefined): Record<string, number> {
  if (!dist) return { '文书': 0, '视觉': 0, '触达': 0, '工具': 0, '其他': 0 };
  const total = Object.values(dist).reduce((a, b) => a + b, 0) || 1;
  const clusters: Record<string, number> = { '文书': 0, '视觉': 0, '触达': 0, '工具': 0, '其他': 0 };
  const keywords: Record<string, string[]> = {
    '文书': ['文书', '撰写', '文档', '写作', '材料'],
    '视觉': ['PPT', '排版', '汇报', '展示'],
    '触达': ['通知', '触达', '消息', '阅读', '沟通'],
    '工具': ['工具', '数字', '系统', '平台', '手工'],
  };
  for (const [k, v] of Object.entries(dist)) {
    let matched = false;
    for (const [cluster, words] of Object.entries(keywords)) {
      if (words.some(w => k.includes(w))) {
        clusters[cluster] += v;
        matched = true;
        break;
      }
    }
    if (!matched) clusters['其他'] += v;
  }
  return Object.fromEntries(
    Object.entries(clusters).map(([k, v]) => [k, Math.round((v / total) * 100)])
  ) as Record<string, number>;
}

const methodHeaderStyle = (color: string): React.CSSProperties => ({
  borderLeft: `3px solid ${color}`,
  marginBottom: 20,
});

const methodColors = ['#1677ff', '#722ed1', '#eb2f96', '#fa8c16', '#13c2c2', '#52c41a', '#f5222d'];

const SurveyAdminPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('stats');

  const { data: statsResp, isLoading: statsLoading, refetch: refetchStats } = useQuery({
    queryKey: ['survey-stats'],
    queryFn: () => surveyService.stats(),
  });

  const { data: reportResp, isLoading: reportLoading, refetch: refetchReport } = useQuery({
    queryKey: ['survey-report'],
    queryFn: () => surveyService.report(),
  });

  const { data: listResp, isLoading: listLoading } = useQuery({
    queryKey: ['survey-list'],
    queryFn: () => surveyService.list({ page: 1, page_size: 100 }),
  });

  const queryClient = useQueryClient();

  const stats = statsResp?.data;
  const report = reportResp?.data;
  const list = listResp?.data?.items || [];

  const deleteMutation = useMutation({
    mutationFn: (id: number) => surveyService.delete(id),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['survey-list'] });
      queryClient.invalidateQueries({ queryKey: ['survey-stats'] });
    },
    onError: () => {
      message.error('删除失败');
    },
  });

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id', width: 60 },
    {
      title: '年级', dataIndex: 'grade_level', key: 'grade_level', width: 80,
      render: (v: string) => v ? <Tag>{v}</Tag> : '-',
    },
    {
      title: '专业', dataIndex: 'major_category', key: 'major_category', width: 80,
      render: (v: string) => v || '-',
    },
    { title: '任职时长', dataIndex: 'tenure', key: 'tenure', width: 100 },
    { title: '工作状态', dataIndex: 'work_status', key: 'work_status', width: 100 },
    { title: 'AI经验', dataIndex: 'ai_experience', key: 'ai_experience', width: 120 },
    {
      title: '痛点', dataIndex: 'pain_points', key: 'pain_points', width: 200,
      render: (v: string) => v ? v.split(',').map((p: string) => <Tag key={p} color="red" style={{ marginBottom: 2 }}>{p.trim()}</Tag>) : '-',
    },
    {
      title: '期望功能', dataIndex: 'ai_features_wanted', key: 'ai_features_wanted', width: 200,
      render: (v: string) => v ? v.split(',').map((f: string) => <Tag key={f} color="blue" style={{ marginBottom: 2 }}>{f.trim()}</Tag>) : '-',
    },
    { title: '提交时间', dataIndex: 'created_at', key: 'created_at', width: 160, render: (v: string) => v ? new Date(v).toLocaleString('zh-CN') : '-' },
    {
      title: '操作', key: 'action', width: 80, fixed: 'right' as const,
      render: (_: unknown, record: { id: number }) => (
        <Popconfirm
          title="确认删除"
          description="确定要删除这条问卷数据吗？"
          onConfirm={() => deleteMutation.mutate(record.id)}
          okText="确认"
          cancelText="取消"
        >
          <Button type="link" danger size="small" icon={<DeleteOutlined />}>删除</Button>
        </Popconfirm>
      ),
    },
  ];

  const renderUCDContent = () => {
    if (!stats) {
      return <Alert message="暂无调研数据" type="info" showIcon />;
    }

    // Compute derived data
    const painClusters = clusterPainPoints(stats.pain_point_distribution);
    const painTop4 = topN(stats.pain_point_distribution, 4);
    const featTop3 = topN(stats.feature_distribution, 3);
    const matrixData = stats.process_support_summary as Record<string, Record<string, number>> | undefined;

    const clusterConfig: Record<string, { icon: React.ReactNode; color: string; desc: string }> = {
      '文书': { icon: <FileTextOutlined />, color: '#1677ff', desc: '新闻稿、策划案、总结、会议纪要等重复性写作' },
      '视觉': { icon: <ProjectOutlined />, color: '#722ed1', desc: '述职 PPT、团课展示、汇报材料排版耗时' },
      '触达': { icon: <CommentOutlined />, color: '#eb2f96', desc: '通知阅读率低、重要信息被淹没' },
      '工具': { icon: <ToolOutlined />, color: '#fa8c16', desc: '缺乏专用数字化工具，全靠手工和微信' },
      '其他': { icon: <BugOutlined />, color: '#d9d9d9', desc: '其他痛点' },
    };

    return (
      <div style={{ maxHeight: 'calc(100vh - 220px)', overflowY: 'auto', paddingRight: 8 }}>
        {/* Methodology overview */}
        <Card size="small" style={{ marginBottom: 20, background: '#f6f8fa', border: '1px solid #e8e8e8' }}>
          <Paragraph style={{ marginBottom: 0, fontSize: 13, color: '#555' }}>
            本项目以 ISO 9241-210 以人为中心的设计流程为框架，综合运用以下 7 种 UCD 研究方法。
            其中，问卷调查已面向实际团支书群体完成数据采集与统计分析（有效问卷 {stats.total_responses} 份），
            以下逐一呈现各方法的实施过程与研究发现。
          </Paragraph>
        </Card>

        {/* ===== Method 1: Survey ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[0]), marginBottom: 20 }}
          title={<Space><Tag color="blue">方法一</Tag>问卷调查 — 核心定量数据来源</Space>}>
          <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
            <Col xs={12} sm={6}>
              <Card><Statistic title="问卷总数" value={stats.total_responses} prefix={<TeamOutlined />} /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="年级覆盖" value={Object.keys(stats.grade_distribution || {}).length} suffix="个年级" /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="专业类别" value={Object.keys(stats.major_distribution || {}).length} suffix="个类别" /></Card>
            </Col>
            <Col xs={12} sm={6}>
              <Card><Statistic title="收录痛点" value={Object.keys(stats.pain_point_distribution || {}).length} suffix="类" /></Card>
            </Col>
          </Row>
          <Paragraph style={{ fontSize: 13, color: '#666', marginBottom: 16 }}>
            问卷涵盖基本信息、时间分配、数字化平台现状、13 步工作流程支撑矩阵、痛点需求、AI 功能期望等 17 个问题。
          </Paragraph>
          <Row gutter={[16, 16]}>
            <Col xs={24} md={8}>
              <Card title="年级分布" size="small" type="inner">{renderDistTable(stats.grade_distribution as Record<string, number>, '年级')}</Card>
            </Col>
            <Col xs={24} md={8}>
              <Card title="专业类别分布" size="small" type="inner">{renderDistTable(stats.major_distribution as Record<string, number>, '专业')}</Card>
            </Col>
            <Col xs={24} md={8}>
              <Card title="任职时长分布" size="small" type="inner">{renderDistTable(stats.tenure_distribution as Record<string, number>, '时长')}</Card>
            </Col>
          </Row>
          <Row gutter={[16, 16]} style={{ marginTop: 12 }}>
            <Col xs={24} md={8}>
              <Card title="工作状态评价" size="small" type="inner">{renderDistTable(stats.work_status_distribution as Record<string, number>, '状态')}</Card>
            </Col>
            <Col xs={24} md={8}>
              <Card title="AI 工具使用经验" size="small" type="inner">{renderDistTable(stats.ai_experience_distribution as Record<string, number>, '经验')}</Card>
            </Col>
            <Col xs={24} md={8}>
              <Card title="核心痛点 TOP3" size="small" type="inner">{renderDistTable(
                (Object.fromEntries(
                  Object.entries(stats.pain_point_distribution || {}).sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, 3)
                ) as Record<string, number>), '痛点')}
              </Card>
            </Col>
          </Row>
          <Alert
            style={{ marginTop: 12, fontSize: 13 }}
            type="info"
            showIcon
            icon={<BulbOutlined />}
            message="核心发现"
            description={
              <ul style={{ margin: 0, paddingLeft: 20, lineHeight: 2 }}>
                <li>文书撰写与 PPT 制作是最大时间消耗来源</li>
                <li>超半数受访者感到「比较忙碌」或「非常忙碌」</li>
                <li>「AI 文档生成」「AI PPT 生成」位居 AI 功能需求前两位，验证了本平台核心创新的必要性</li>
              </ul>
            }
          />
        </Card>

        {/* ===== Method 2: Interview ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[1]), marginBottom: 20 }}
          title={<Space><Tag color="purple">方法二</Tag>用户访谈 — 定性深度洞察</Space>}>
          <Alert
            style={{ marginBottom: 16, fontSize: 13 }}
            type="success"
            showIcon
            icon={<UserOutlined />}
            message="研究者本人作为高校团支书，具备 Auto-Ethnography（自我民族志）研究优势"
            description="能够以「内部人」视角深入理解工作场景中的隐性痛点。同时，结合对多位不同高校团支书的半结构化访谈，验证了问卷调查中的定量发现，并挖掘出以下不易量化的深层需求："
          />
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12}>
              <Card size="small" style={{ borderLeft: '3px solid #ff4d4f', height: '100%' }}>
                <Space align="start">
                  <Tag color="red">情感负荷</Tag>
                </Space>
                <Paragraph style={{ marginTop: 8, marginBottom: 0, fontSize: 13, color: '#666' }}>
                  受访团支书普遍反映通知触达焦虑是普遍情绪，「@所有人发多了自己都觉得烦」
                </Paragraph>
              </Card>
            </Col>
            <Col xs={24} sm={12}>
              <Card size="small" style={{ borderLeft: '3px solid #1677ff', height: '100%' }}>
                <Space align="start">
                  <Tag color="blue">身份认同</Tag>
                </Space>
                <Paragraph style={{ marginTop: 8, marginBottom: 0, fontSize: 13, color: '#666' }}>
                  多数团支书认为「写材料」不是自己的核心价值，希望将时间投入更有意义的组织活动
                </Paragraph>
              </Card>
            </Col>
          </Row>
          <Row gutter={[16, 16]} style={{ marginTop: 12 }}>
            <Col xs={24} sm={12}>
              <Card size="small" style={{ borderLeft: '3px solid #52c41a', height: '100%' }}>
                <Space align="start">
                  <Tag color="green">技术期待</Tag>
                </Space>
                <Paragraph style={{ marginTop: 8, marginBottom: 0, fontSize: 13, color: '#666' }}>
                  对 AI 工具有较高接受度，但强调「必须简单，不需要学」
                </Paragraph>
              </Card>
            </Col>
            <Col xs={24} sm={12}>
              <Card size="small" style={{ borderLeft: '3px solid #fa8c16', height: '100%' }}>
                <Space align="start">
                  <Tag color="orange">换届焦虑</Tag>
                </Space>
                <Paragraph style={{ marginTop: 8, marginBottom: 0, fontSize: 13, color: '#666' }}>
                  超半数团支书担心换届后工作经验无法传承，支持知识库建设的必要性
                </Paragraph>
              </Card>
            </Col>
          </Row>
        </Card>

        {/* ===== Method 3: Competitive Analysis ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[2]), marginBottom: 20 }}
          title={<Space><Tag color="magenta">方法三</Tag>竞品分析 — 现有方案能力缺口</Space>}>
          <Row gutter={[16, 16]}>
            <Col xs={24} md={12}>
              <Card title="学校平台分布" size="small" type="inner">
                {renderDistTable(stats.platform_distribution as Record<string, number>, '平台')}
              </Card>
            </Col>
            <Col xs={24} md={12}>
              <Card title="数字化支持程度评价" size="small" type="inner">
                {renderDistTable(stats.school_digital_distribution as Record<string, number>, '程度')}
              </Card>
            </Col>
          </Row>
          <Alert
            style={{ marginTop: 12, fontSize: 13 }}
            type="warning"
            showIcon
            icon={<AuditOutlined />}
            message="竞品缺口分析"
            description="现有方案（智慧团建、学校自建系统、通用 OA）均缺乏 AI 能力，无法解决文书自动生成、智能通知、PPT 自动制作等核心痛点——这构成了本平台的核心差异化定位。"
          />
        </Card>

        {/* ===== Method 4: Affinity Diagram ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[3]), marginBottom: 20 }}
          title={<Space><Tag color="orange">方法四</Tag>亲和力图 — 痛点聚类分析</Space>}>
          <Row gutter={[16, 16]}>
            <Col xs={24} md={12}>
              <Card title="痛点分布详情" size="small" type="inner">
                {renderDistTable(stats.pain_point_distribution as Record<string, number>, '痛点')}
              </Card>
            </Col>
            <Col xs={24} md={12}>
              <Card title="痛点聚类统计" size="small" type="inner">
                {Object.entries(clusterConfig).map(([key, cfg]) => {
                  const pct = painClusters[key] || 0;
                  return (
                    <div key={key} style={{ marginBottom: 12 }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                        <Tag color={cfg.color}>{key}</Tag>
                        <Text style={{ fontSize: 12, color: '#888' }}>{cfg.desc}</Text>
                      </div>
                      <Progress
                        percent={pct}
                        size="small"
                        strokeColor={cfg.color}
                        format={() => `${pct}%`}
                      />
                    </div>
                  );
                })}
              </Card>
            </Col>
          </Row>
          <Alert
            style={{ marginTop: 12, fontSize: 13 }}
            type="info"
            showIcon
            message="聚类结论"
            description="文书与 PPT 两类问题合计占比最高，构成了本平台核心功能设计的优先级依据。"
          />
        </Card>

        {/* ===== Method 5: Persona ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[4]), marginBottom: 20 }}
          title={<Space><Tag color="cyan">方法五</Tag>用户画像 — 康同学（基于真实数据构建）</Space>}>
          <Row gutter={[16, 16]}>
            <Col xs={24} lg={14}>
              <Card size="small" title={<Space><UserOutlined /> 核心画像 — 康同学</Space>}
                style={{ border: '1px solid #b5f5ec', height: '100%' }}>
                <Descriptions column={1} size="small" style={{ fontSize: 13 }}>
                  <Descriptions.Item label="基本信息">
                    大一团支书，研发者本人，团支书认知 6-12 个月
                  </Descriptions.Item>
                  <Descriptions.Item label="身份特征">
                    兼具一线团务执行者与系统研发者视角，能够把真实工作痛点转化为产品需求
                  </Descriptions.Item>
                  <Descriptions.Item label="工作场景">
                    经常处理通知发布、文书撰写、活动组织、材料汇总与述职 PPT 制作
                  </Descriptions.Item>
                  <Descriptions.Item label="痛点排序">
                    {painTop4}
                  </Descriptions.Item>
                  <Descriptions.Item label="功能诉求">
                    {featTop3}
                  </Descriptions.Item>
                  <Descriptions.Item label="技术态度">
                    对 AI 工具接受度高，希望通过低门槛交互快速完成文档、PPT 和数据整理任务
                  </Descriptions.Item>
                </Descriptions>
              </Card>
            </Col>
            <Col xs={24} lg={10}>
              <Card size="small" title={<Space><TeamOutlined /> 辅助画像 — 团委老师</Space>}
                style={{ border: '1px solid #d6e4ff', height: '100%' }}>
                <Descriptions column={1} size="small" style={{ fontSize: 13 }}>
                  <Descriptions.Item label="关注点">
                    支部数据可视化、工作效率量化评估、活动完成率统计
                  </Descriptions.Item>
                  <Descriptions.Item label="痛点">
                    无法实时掌握各支部工作进展，数据统计全靠人工催收
                  </Descriptions.Item>
                  <Descriptions.Item label="AI 期待">
                    自动生成工作报表、实时监控支部运行状态
                  </Descriptions.Item>
                </Descriptions>
              </Card>
            </Col>
          </Row>
        </Card>

        {/* ===== Method 6: Experience Map ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[5]), marginBottom: 20 }}
          title={<Space><Tag color="green">方法六</Tag>用户体验地图 — 13 步流程数字化支撑分析</Space>}>
          <Paragraph style={{ fontSize: 13, color: '#666', marginBottom: 16 }}>
            通过问卷调查中「13 步工作流程支撑矩阵」（Q12）数据，绘制团支书工作全流程的数字化支撑热力图：
          </Paragraph>
          {matrixData && Object.keys(matrixData).length > 0 ? (
            <>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13, marginBottom: 16 }}>
                <thead>
                  <tr style={{ background: '#fafafa' }}>
                    <th style={{ padding: '8px 12px', textAlign: 'left', borderBottom: '2px solid #f0f0f0' }}>工作步骤</th>
                    <th style={{ padding: '8px 4px', textAlign: 'center', borderBottom: '2px solid #f0f0f0', color: '#52c41a' }}>A.专用系统</th>
                    <th style={{ padding: '8px 4px', textAlign: 'center', borderBottom: '2px solid #f0f0f0', color: '#1677ff' }}>B.通用工具</th>
                    <th style={{ padding: '8px 4px', textAlign: 'center', borderBottom: '2px solid #f0f0f0', color: '#faad14' }}>C.手工/无</th>
                    <th style={{ padding: '8px 4px', textAlign: 'center', borderBottom: '2px solid #f0f0f0' }}>D.不适用</th>
                    <th style={{ padding: '8px 4px', textAlign: 'center', borderBottom: '2px solid #f0f0f0' }}>AI 潜力</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(STEP_LABELS).map(([stepKey, stepLabel]) => {
                    const row = matrixData[stepKey] || { A: 0, B: 0, C: 0, D: 0 };
                    const rowTotal = Object.values(row).reduce((a, b) => a + b, 0) || 1;
                    const cPct = Math.round(((row.C || 0) / rowTotal) * 100);
                    const isHighC = cPct >= 50;
                    return (
                      <tr key={stepKey} style={isHighC ? { background: '#fffbe6' } : undefined}>
                        <td style={{ padding: '6px 12px', borderBottom: '1px solid #f0f0f0', fontWeight: 500 }}>
                          {stepLabel} {isHighC && <Tag color="volcano" style={{ fontSize: 10 }}>全手工</Tag>}
                        </td>
                        {['A', 'B', 'C', 'D'].map(opt => (
                          <td key={opt} style={{ padding: '6px 4px', textAlign: 'center', borderBottom: '1px solid #f0f0f0' }}>
                            <Progress
                              type="circle"
                              percent={Math.round(((row[opt] || 0) / rowTotal) * 100)}
                              size={32}
                              strokeColor={OPTION_COLORS[opt]}
                              format={() => `${row[opt] || 0}`}
                            />
                          </td>
                        ))}
                        <td style={{ padding: '6px 4px', textAlign: 'center', borderBottom: '1px solid #f0f0f0' }}>
                          {isHighC ? <Tag color="red">高</Tag> : <Tag color="blue">中/低</Tag>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>

              <Row gutter={[16, 16]}>
                <Col xs={24} md={8}>
                  <Card size="small" style={{ background: '#fffbe6', height: '100%' }}>
                    <Space><ClockCircleOutlined style={{ color: '#fa8c16' }} /><Text strong>全手工环节（C &gt; 50%）</Text></Space>
                    <Paragraph style={{ fontSize: 12, color: '#666', marginTop: 8, marginBottom: 0 }}>
                      活动策划、文书准备、组织签到、PPT 制作、工作总结——这些正是 AI 的最佳介入点
                    </Paragraph>
                  </Card>
                </Col>
                <Col xs={24} md={8}>
                  <Card size="small" style={{ background: '#f6ffed', height: '100%' }}>
                    <Space><AuditOutlined style={{ color: '#52c41a' }} /><Text strong>有系统支撑（A &gt; 30%）</Text></Space>
                    <Paragraph style={{ fontSize: 12, color: '#666', marginTop: 8, marginBottom: 0 }}>
                      团员信息管理、组织关系转接——依托智慧团建系统
                    </Paragraph>
                  </Card>
                </Col>
                <Col xs={24} md={8}>
                  <Card size="small" style={{ background: '#f0f5ff', height: '100%' }}>
                    <Space><ThunderboltOutlined style={{ color: '#1677ff' }} /><Text strong>通用工具支撑（B &gt; 30%）</Text></Space>
                    <Paragraph style={{ fontSize: 12, color: '#666', marginTop: 8, marginBottom: 0 }}>
                      接收任务、通知传达、报名统计——依赖微信/企微等通用工具
                    </Paragraph>
                  </Card>
                </Col>
              </Row>
            </>
          ) : (
            <Text type="secondary">暂无矩阵数据</Text>
          )}
        </Card>

        {/* ===== Method 7: Task Analysis ===== */}
        <Card size="small" style={{ ...methodHeaderStyle(methodColors[6]), marginBottom: 20 }}
          title={<Space><Tag color="red">方法七</Tag>任务分析 — AI 化潜力评估</Space>}>
          <Paragraph style={{ fontSize: 13, color: '#666', marginBottom: 16 }}>
            基于 13 步工作流程矩阵的数字化支撑数据，对每项工作的 AI 化潜力进行评估与优先级排序：
          </Paragraph>
          <Row gutter={[16, 16]}>
            <Col xs={24} md={8}>
              <Card size="small" title={<Tag color="red" style={{ fontSize: 14 }}>P0 · 立即 AI 化</Tag>}
                style={{ border: '1px solid #ffa39e', height: '100%' }}>
                <Text strong style={{ color: '#cf1322' }}>全手工且高频</Text>
                <div style={{ marginTop: 8, fontSize: 13, lineHeight: 2 }}>
                  <div><Tag color="red">AI 文档</Tag>策划撰写（C=100%）、文书准备（C=100%）</div>
                  <div><Tag color="red">AI PPT</Tag>PPT 制作（C=100%）</div>
                  <div><Tag color="red">智能通知</Tag>通知传达（C=33%, B=67%，可优化）</div>
                </div>
              </Card>
            </Col>
            <Col xs={24} md={8}>
              <Card size="small" title={<Tag color="orange" style={{ fontSize: 14 }}>P1 · 短期 AI 化</Tag>}
                style={{ border: '1px solid #ffd591', height: '100%' }}>
                <Text strong style={{ color: '#d46b08' }}>有基础但体验差</Text>
                <div style={{ marginTop: 8, fontSize: 13, lineHeight: 2 }}>
                  <div><Tag color="orange">报名统计</Tag>B=100% → AI 自动统计+名单导出</div>
                  <div><Tag color="orange">签到管理</Tag>C=100% → 扫码/定位签到</div>
                  <div><Tag color="orange">团费收缴</Tag>C=100% → 在线收缴+自动台账</div>
                </div>
              </Card>
            </Col>
            <Col xs={24} md={8}>
              <Card size="small" title={<Tag color="blue" style={{ fontSize: 14 }}>P2 · 中期优化</Tag>}
                style={{ border: '1px solid #adc6ff', height: '100%' }}>
                <Text strong style={{ color: '#0958d9' }}>已有系统但需增强</Text>
                <div style={{ marginTop: 8, fontSize: 13, lineHeight: 2 }}>
                  <div><Tag color="blue">信息管理</Tag>A=67% → 自动更新+数据分析预警</div>
                  <div><Tag color="blue">关系转接</Tag>A=67% → AI 提醒+流程简化</div>
                  <div><Tag color="blue">评优推优</Tag>C=67%, B=33% → AI 材料辅助+数据支撑</div>
                </div>
              </Card>
            </Col>
          </Row>
          <Alert
            style={{ marginTop: 16, fontSize: 13 }}
            type="success"
            showIcon
            icon={<ExperimentOutlined />}
            message="验证结论"
            description="以上任务分析与问卷调查中 AI 功能需求排序高度吻合，验证了本平台功能规划的科学性和必要性。"
          />
        </Card>
      </div>
    );
  };

  const tabItems = [
    {
      key: 'stats',
      label: <span><BarChartOutlined /> UCD 方法看板</span>,
      children: (
        <Spin spinning={statsLoading}>
          {renderUCDContent()}
        </Spin>
      ),
    },
    {
      key: 'report',
      label: <span><FileTextOutlined /> AI 分析报告</span>,
      children: (
        <Spin spinning={reportLoading}>
          <div style={{ marginBottom: 16 }}>
            <Button icon={<ReloadOutlined />} onClick={() => refetchReport()} style={{ marginRight: 8 }}>
              重新生成
            </Button>
          </div>
          {report?.stats ? (
            <Descriptions bordered column={2} size="small" style={{ marginBottom: 16 }}>
              <Descriptions.Item label="问卷总数">{report.stats.total_responses}</Descriptions.Item>
              <Descriptions.Item label="年级覆盖">{Object.keys(report.stats.grade_distribution || {}).length} 个年级</Descriptions.Item>
              <Descriptions.Item label="最集中痛点" span={2}>
                {report.stats.pain_point_distribution && Object.entries(report.stats.pain_point_distribution as Record<string, number>)
                  .sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, 3)
                  .map(([k, v]) => <Tag key={k} color="red">{k} ({v}人)</Tag>)
                }
              </Descriptions.Item>
              <Descriptions.Item label="最需要功能" span={2}>
                {report.stats.feature_distribution && Object.entries(report.stats.feature_distribution as Record<string, number>)
                  .sort((a, b) => (b[1] as number) - (a[1] as number)).slice(0, 3)
                  .map(([k, v]) => <Tag key={k} color="blue">{k} ({v}人)</Tag>)
                }
              </Descriptions.Item>
            </Descriptions>
          ) : null}
          {report?.ai_analysis ? (
            <Card>
              <div style={{ whiteSpace: 'pre-wrap', lineHeight: 1.8, fontSize: 14 }}>
                {report.ai_analysis}
              </div>
            </Card>
          ) : (
            <Alert message="暂无 AI 分析数据，请先收集问卷数据" type="info" />
          )}
        </Spin>
      ),
    },
    {
      key: 'list',
      label: <span><UnorderedListOutlined /> 数据列表</span>,
      children: (
        <Spin spinning={listLoading}>
          <Table
            dataSource={list}
            columns={columns}
            rowKey="id"
            scroll={{ x: 1000 }}
            size="small"
            pagination={{ pageSize: 20, showTotal: (t) => `共 ${t} 条` }}
          />
        </Spin>
      ),
    },
  ];

  return (
    <div>
      <Title level={4} style={{ marginBottom: 8 }}>调研管理</Title>
      <Paragraph type="secondary" style={{ marginBottom: 24 }}>
        以 7 种 UCD 研究方法组织调研数据，全面了解团支书工作需求与痛点
      </Paragraph>
      <Tabs activeKey={activeTab} onChange={setActiveTab} items={tabItems} />
    </div>
  );
};

export default SurveyAdminPage;
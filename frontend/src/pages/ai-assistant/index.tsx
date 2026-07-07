import React, { useState, useRef, useEffect } from 'react';
import { Card, Input, Button, Typography, Space, Select, message, Spin, Tag, List, Tabs } from 'antd';
import { RobotOutlined, SendOutlined, UserOutlined, FileTextOutlined, HistoryOutlined } from '@ant-design/icons';
import { aiService } from '@/services/aiService';
import { useQuery } from '@tanstack/react-query';

const { TextArea } = Input;
const { Title, Text } = Typography;

const generateTypes = [
  { value: 'news', label: '新闻稿' },
  { value: 'minutes', label: '会议纪要' },
  { value: 'plan', label: '活动策划' },
  { value: 'summary', label: '工作总结' },
  { value: 'recommend', label: '推优意见' },
];

const AiAssistantPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('chat');
  const [question, setQuestion] = useState('');
  const [chatHistory, setChatHistory] = useState<{ role: string; content: string }[]>([]);
  const [chatLoading, setChatLoading] = useState(false);

  // Generation
  const [genType, setGenType] = useState('news');
  const [genContext, setGenContext] = useState('');
  const [genResult, setGenResult] = useState('');
  const [genLoading, setGenLoading] = useState(false);

  const chatEndRef = useRef<HTMLDivElement>(null);

  const { data: historyData } = useQuery({
    queryKey: ['ai-history'],
    queryFn: () => aiService.history(),
  });

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  const handleChat = async () => {
    if (!question.trim()) return;
    const userMsg = { role: 'user', content: question };
    setChatHistory((prev) => [...prev, userMsg]);
    setChatLoading(true);
    setQuestion('');
    try {
      const res: any = await aiService.chat({ question });
      setChatHistory((prev) => [...prev, { role: 'assistant', content: res.data.answer }]);
    } catch {
      setChatHistory((prev) => [...prev, { role: 'assistant', content: '抱歉，我遇到了一些问题，请稍后再试。' }]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleGenerate = async () => {
    if (!genContext.trim()) {
      message.warning('请输入上下文信息');
      return;
    }
    setGenLoading(true);
    try {
      const res: any = await aiService.generate({ type: genType, context: genContext });
      setGenResult(res.data.content);
      message.success('生成成功');
    } catch {
      message.error('生成失败');
    } finally {
      setGenLoading(false);
    }
  };

  const historyItems = (historyData as any)?.data || [];

  return (
    <div>
      <Title level={4}><RobotOutlined /> AI 智能助手</Title>
      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'chat',
            label: <span><RobotOutlined /> 智能问答</span>,
            children: (
              <div style={{ height: 'calc(100vh - 280px)', display: 'flex', flexDirection: 'column' }}>
                <div style={{ flex: 1, overflow: 'auto', marginBottom: 16, padding: '0 8px' }}>
                  {chatHistory.length === 0 ? (
                    <div style={{ textAlign: 'center', paddingTop: 80, color: '#999' }}>
                      <RobotOutlined style={{ fontSize: 48, marginBottom: 16 }} />
                      <p>你好！我是 AI 团务助手，可以回答团务知识相关问题</p>
                      <p style={{ fontSize: 12 }}>例如：三会两制一课是什么？如何开展团日活动？团费标准是多少？</p>
                    </div>
                  ) : (
                    chatHistory.map((msg, idx) => (
                      <div
                        key={idx}
                        style={{
                          display: 'flex',
                          justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                          marginBottom: 12,
                        }}
                      >
                        <Card
                          size="small"
                          style={{
                            maxWidth: '75%',
                            background: msg.role === 'user' ? '#1677ff' : '#f5f5f5',
                            color: msg.role === 'user' ? '#fff' : '#000',
                          }}
                        >
                          {msg.content}
                        </Card>
                      </div>
                    ))
                  )}
                  {chatLoading && <Spin style={{ display: 'block', margin: '8px auto' }} />}
                  <div ref={chatEndRef} />
                </div>
                <div style={{ display: 'flex', gap: 8 }}>
                  <TextArea
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="输入你的团务问题..."
                    rows={2}
                    onPressEnter={(e) => { if (!e.shiftKey) { e.preventDefault(); handleChat(); } }}
                  />
                  <Button
                    type="primary"
                    icon={<SendOutlined />}
                    onClick={handleChat}
                    loading={chatLoading}
                    style={{ height: 52 }}
                  >
                    发送
                  </Button>
                </div>
              </div>
            ),
          },
          {
            key: 'generate',
            label: <span><FileTextOutlined /> 文档生成</span>,
            children: (
              <div style={{ maxWidth: 700, margin: '0 auto' }}>
                <Space direction="vertical" style={{ width: '100%' }} size="middle">
                  <div>
                    <Text strong>文档类型</Text>
                    <Select
                      value={genType}
                      onChange={setGenType}
                      style={{ width: '100%', marginTop: 8 }}
                      options={generateTypes}
                    />
                  </div>
                  <div>
                    <Text strong>上下文信息</Text>
                    <TextArea
                      value={genContext}
                      onChange={(e) => setGenContext(e.target.value)}
                      placeholder={`请输入相关信息...`}
                      rows={6}
                      style={{ marginTop: 8 }}
                    />
                  </div>
                  <Button
                    type="primary"
                    icon={<RobotOutlined />}
                    onClick={handleGenerate}
                    loading={genLoading}
                    block
                    size="large"
                  >
                    AI 生成
                  </Button>
                  {genResult && (
                    <Card title="生成结果" style={{ marginTop: 16 }}>
                      <div style={{ whiteSpace: 'pre-wrap' }}>{genResult}</div>
                    </Card>
                  )}
                </Space>
              </div>
            ),
          },
          {
            key: 'history',
            label: <span><HistoryOutlined /> 生成历史</span>,
            children: (
              <List
                dataSource={historyItems}
                renderItem={(item: any) => (
                  <List.Item>
                    <List.Item.Meta
                      title={item.title || generateTypes.find(t => t.value === item.type)?.label || item.type}
                      description={item.created_at}
                    />
                    <Tag>{generateTypes.find(t => t.value === item.type)?.label || item.type}</Tag>
                  </List.Item>
                )}
                locale={{ emptyText: '暂无生成历史' }}
              />
            ),
          },
        ]}
      />
    </div>
  );
};

export default AiAssistantPage;

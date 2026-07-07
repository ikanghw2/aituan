import React, { useState } from 'react';
import { Form, Input, Button, Card, Typography, message } from 'antd';
import { UserOutlined, LockOutlined, SafetyOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/stores/authStore';

const { Title, Text } = Typography;

const LoginPage: React.FC = () => {
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const login = useAuthStore((s) => s.login);

  const handleLogin = async (values: { student_id: string; password: string }) => {
    setLoading(true);
    try {
      await login(values.student_id, values.password);
      message.success('登录成功');
      navigate('/dashboard');
    } catch {
      message.error('学号或密码错误');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: '100vh',
      display: 'flex',
      background: '#f0f2f5',
    }}>
      {/* 左侧品牌区 */}
      <div style={{
        flex: '0 0 55%',
        background: 'linear-gradient(135deg, #c81010 0%, #8b0000 50%, #5c0000 100%)',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        position: 'relative',
        overflow: 'hidden',
        padding: '60px',
      }}>
        {/* 装饰性五角星 */}
        {[
          { size: 300, top: '10%', left: '5%', opacity: 0.08 },
          { size: 150, top: '60%', right: '10%', opacity: 0.06 },
          { size: 200, bottom: '15%', left: '30%', opacity: 0.05 },
        ].map((star, i) => (
          <div key={i} style={{
            position: 'absolute',
            width: star.size,
            height: star.size,
            top: star.top,
            left: star.left,
            right: (star as any).right,
            bottom: (star as any).bottom,
            opacity: star.opacity,
            fontSize: star.size,
            lineHeight: `${star.size}px`,
            color: '#FFD700',
            userSelect: 'none',
            pointerEvents: 'none',
          }}>
            ★
          </div>
        ))}

        {/* 装饰性圆形 */}
        {[
          { size: 400, top: '-10%', right: '-5%', opacity: 0.04 },
          { size: 250, bottom: '20%', left: '-8%', opacity: 0.03 },
        ].map((circle, i) => (
          <div key={`c${i}`} style={{
            position: 'absolute',
            width: circle.size,
            height: circle.size,
            borderRadius: '50%',
            border: '2px solid rgba(255,215,0,0.15)',
            top: circle.top,
            right: (circle as any).right,
            bottom: (circle as any).bottom,
            left: circle.left,
            opacity: circle.opacity,
            pointerEvents: 'none',
          }} />
        ))}

        {/* 内容 */}
        <div style={{ position: 'relative', zIndex: 1, textAlign: 'center' }}>
          <div style={{
            width: 90,
            height: 90,
            borderRadius: '50%',
            background: 'rgba(255,215,0,0.15)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 24px',
            border: '2px solid rgba(255,215,0,0.3)',
          }}>
            <span style={{ fontSize: 44, lineHeight: 1 }}>🇨🇳</span>
          </div>
          <Title level={2} style={{
            color: '#FFD700',
            margin: 0,
            fontSize: 36,
            fontWeight: 700,
            letterSpacing: 4,
          }}>
            AI 团务管理平台
          </Title>
          <div style={{
            width: 60,
            height: 3,
            background: 'linear-gradient(90deg, transparent, #FFD700, transparent)',
            margin: '20px auto',
          }} />
          <Text style={{
            color: 'rgba(255,255,255,0.85)',
            fontSize: 15,
            display: 'block',
            lineHeight: 1.8,
          }}>
            以用户为中心 · AI 赋能团务全流程
          </Text>
          <div style={{
            marginTop: 40,
            display: 'flex',
            gap: 40,
            justifyContent: 'center',
          }}>
            {[
              { icon: '📋', label: '团员管理' },
              { icon: '📊', label: '三会两制一课' },
              { icon: '🤖', label: 'AI 智能助手' },
            ].map((item, i) => (
              <div key={i} style={{
                textAlign: 'center',
                color: 'rgba(255,255,255,0.7)',
                fontSize: 13,
              }}>
                <div style={{
                  width: 48,
                  height: 48,
                  borderRadius: 12,
                  background: 'rgba(255,255,255,0.1)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 22,
                  margin: '0 auto 8px',
                  border: '1px solid rgba(255,255,255,0.08)',
                }}>
                  {item.icon}
                </div>
                {item.label}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 右侧登录区 */}
      <div style={{
        flex: '0 0 45%',
        display: 'flex',
        justifyContent: 'center',
        alignItems: 'center',
        padding: '40px',
        background: '#fff',
      }}>
        <div style={{ width: '100%', maxWidth: 400 }}>
          <div style={{ marginBottom: 36 }}>
            <Title level={3} style={{ margin: 0, fontSize: 22, fontWeight: 600 }}>
              欢迎回来
            </Title>
            <Text type="secondary" style={{ marginTop: 8, display: 'block', fontSize: 14 }}>
              请输入学号和密码登录系统
            </Text>
          </div>

          <Form
            onFinish={handleLogin}
            size="large"
            autoComplete="off"
            layout="vertical"
          >
            <Form.Item
              name="student_id"
              label="学号"
              rules={[{ required: true, message: '请输入学号' }]}
            >
              <Input
                prefix={<UserOutlined style={{ color: '#bfbfbf' }} />}
                placeholder="请输入学号"
                style={{ borderRadius: 8, height: 44 }}
              />
            </Form.Item>

            <Form.Item
              name="password"
              label="密码"
              rules={[{ required: true, message: '请输入密码' }]}
            >
              <Input.Password
                prefix={<LockOutlined style={{ color: '#bfbfbf' }} />}
                placeholder="请输入密码"
                style={{ borderRadius: 8, height: 44 }}
              />
            </Form.Item>

            <Form.Item style={{ marginTop: 4 }}>
              <Button
                type="primary"
                htmlType="submit"
                block
                loading={loading}
                style={{
                  height: 44,
                  borderRadius: 8,
                  fontSize: 15,
                  background: 'linear-gradient(135deg, #c81010, #e60000)',
                  border: 'none',
                  boxShadow: '0 2px 8px rgba(200,16,16,0.3)',
                }}
              >
                登 录
              </Button>
            </Form.Item>
          </Form>

          <div style={{
            textAlign: 'center',
            marginTop: 16,
            padding: '16px',
            background: '#fafafa',
            borderRadius: 8,
          }}>
            <Text type="secondary" style={{ fontSize: 12 }}>
              <SafetyOutlined style={{ marginRight: 4 }} />
              默认密码为学号，首次登录后请修改密码
            </Text>
          </div>

          <div style={{
            textAlign: 'center',
            marginTop: 24,
            borderTop: '1px solid #f0f0f0',
            paddingTop: 20,
          }}>
            <Text style={{ fontSize: 12, color: '#bbb' }}>
              基于 UCD 方法设计 · 研究 → 设计 → 验证
            </Text>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;

import React, { useState, useRef, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Card, Input, Button, Typography, Space, message, Spin, Tabs, Tag, Divider, Select, Tooltip, Slider, InputNumber } from 'antd';
import { RobotOutlined, SendOutlined, FilePptOutlined, BookOutlined, DownloadOutlined, AppstoreOutlined, PictureOutlined } from '@ant-design/icons';
import { agentService } from '@/services/agentService';
import { templateService } from '@/services/templateService';
import { logoService } from '@/services/logoService';
import { layoutTemplateService } from '@/services/layoutTemplateService';

const { TextArea } = Input;
const { Title, Text } = Typography;

const AgentPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('chat');

  return (
    <div>
      <Title level={4}><RobotOutlined /> AI Agent 智能助手</Title>
      <Text type="secondary" style={{ display: 'block', marginBottom: 16 }}>
        Agent 已学习知识库中的所有团建材料，可回答问题、生成 PPT 和每日一学内容
      </Text>

      <Tabs
        activeKey={activeTab}
        onChange={setActiveTab}
        items={[
          {
            key: 'chat',
            label: <span><RobotOutlined /> 知识问答</span>,
            children: <AgentChat />,
          },
          {
            key: 'ppt',
            label: <span><FilePptOutlined /> 生成 PPT</span>,
            children: <GeneratePpt />,
          },
          {
            key: 'ppt-image',
            label: <span><PictureOutlined /> 图片 PPT</span>,
            children: <GeneratePptImage />,
          },
        ]}
      />
    </div>
  );
};

const AgentChat: React.FC = () => {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<{ role: string; content: string }[]>([]);
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!question.trim()) return;
    const userMsg = { role: 'user', content: question };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);
    setQuestion('');
    try {
      const res: any = await agentService.chat(question);
      setMessages(prev => [...prev, { role: 'assistant', content: res.data.answer }]);
    } catch {
      setMessages(prev => [...prev, { role: 'assistant', content: '抱歉，回答失败，请稍后重试。' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ height: 'calc(100vh - 320px)', display: 'flex', flexDirection: 'column' }}>
      <div style={{ flex: 1, overflow: 'auto', marginBottom: 16, padding: '0 8px' }}>
        {messages.length === 0 ? (
          <div style={{ textAlign: 'center', paddingTop: 60, color: '#999' }}>
            <RobotOutlined style={{ fontSize: 48, marginBottom: 16 }} />
            <p>基于 Dify 知识库材料回答你的问题</p>
            <p style={{ fontSize: 12 }}>例如：如何开展五四主题团日活动？团费标准是多少？</p>
          </div>
        ) : (
          <div>
            {messages.map((msg, idx) => (
            <div key={idx} style={{
              display: 'flex', justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
              marginBottom: 12,
            }}>
              <Card size="small" style={{
                maxWidth: '75%',
                background: msg.role === 'user' ? '#1677ff' : '#f5f5f5',
                color: msg.role === 'user' ? '#fff' : '#000',
              }}>
                <div style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</div>
              </Card>
            </div>
          ))
        }
          </div>
        )}
        {loading && <Spin style={{ display: 'block', margin: '8px auto' }} />}
        <div ref={chatEndRef} />
      </div>
      <div style={{ display: 'flex', gap: 8 }}>
        <TextArea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="输入你的问题..."
          rows={2}
          onPressEnter={(e) => { if (!e.shiftKey) { e.preventDefault(); handleSend(); } }}
        />
        <Button type="primary" icon={<SendOutlined />} onClick={handleSend} loading={loading} style={{ height: 52 }}>发送</Button>
      </div>
    </div>
  );
};

const GeneratePpt: React.FC = () => {
  const [theme, setTheme] = useState('');
  const [requirements, setRequirements] = useState('');
  const [templateId, setTemplateId] = useState<number>(0);
  const [pageCount, setPageCount] = useState<number>(8);
  const [step, setStep] = useState<'input' | 'preview' | 'result'>('input');
  const [loading, setLoading] = useState(false);
  const [pptData, setPptData] = useState<any>(null);
  const [pptResult, setPptResult] = useState<any>(null);
  const [editablePages, setEditablePages] = useState<any[]>([]);
  // Template & Logo
  const [layoutTemplates, setLayoutTemplates] = useState<any[]>([]);
  const [selectedLayoutTemplateId, setSelectedLayoutTemplateId] = useState<number>(0);
  const [logos, setLogos] = useState<any[]>([]);
  const [selectedLogoId, setSelectedLogoId] = useState<number>(0);
  const [directGenerate, setDirectGenerate] = useState(false);

  useEffect(() => {
    layoutTemplateService.list().then((res: any) => setLayoutTemplates(res.data || [])).catch(() => {});
    logoService.list().then((res: any) => setLogos(res.data || [])).catch(() => {});
  }, []);

  const { data: templateData } = useQuery({
    queryKey: ['templates'],
    queryFn: () => templateService.list(),
  });
  const templates = (templateData as any)?.data || [];

  const handlePreview = async () => {
    if (!theme.trim()) { message.warning('请输入活动主题'); return; }
    // Direct generate mode: skip preview
    if (directGenerate) {
      setLoading(true);
      try {
        const res: any = await agentService.generatePpt(theme, requirements, selectedLayoutTemplateId, selectedLogoId, pageCount, null);
        const data = res.data || res;
        setPptResult(data);
        setStep('result');
        message.success('PPT 生成成功！');
      } catch (e: any) {
        message.error(e?.response?.data?.detail || 'PPT 生成失败');
      } finally {
        setLoading(false);
      }
      return;
    }
    // Preview mode
    setLoading(true);
    setStep('input');
    try {
      const res: any = await agentService.previewPpt(theme, requirements, pageCount);
      const data = res.data?.ppt_data || res.ppt_data;
      setPptData(data);
      setEditablePages(JSON.parse(JSON.stringify(data?.pages || [])));
      setStep('preview');
    } catch (e: any) {
      message.error(e?.response?.data?.detail || '大纲生成失败');
    } finally {
      setLoading(false);
    }
  };

  const updatePage = (index: number, field: string, value: any) => {
    const updated = [...editablePages];
    updated[index] = { ...updated[index], [field]: value };
    setEditablePages(updated);
  };

  const handleGenerate = async () => {
    setLoading(true);
    setPptResult(null);
    try {
      const res: any = await agentService.generatePpt(theme, requirements, selectedLayoutTemplateId, selectedLogoId, pageCount, { pages: editablePages });
      const data = res.data || res;
      setPptResult(data);
      setStep('result');
      message.success('PPT 生成成功！');
    } catch {
      message.error('PPT 生成失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 800, margin: '0 auto' }}>
      {step === 'input' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Text strong>活动主题</Text>
            <Input id="ppt-theme" name="ppt-theme" value={theme} onChange={(e) => setTheme(e.target.value)}
              placeholder="如：学习二十大精神、五四青年节、学雷锋志愿服务..."
              size="large" style={{ marginTop: 8 }} />
          </div>
          <div>
            <Text strong>额外要求（选填）</Text>
            <TextArea id="ppt-requirements" name="ppt-requirements" value={requirements} onChange={(e) => setRequirements(e.target.value)}
              placeholder="对 PPT 的额外要求，如：侧重互动环节、需要加入案例等..."
              rows={3} style={{ marginTop: 8 }} />
          </div>
          <div>
            <Text strong>PPT 页数：<span style={{ color: '#1677ff' }}>{pageCount}</span> 页</Text>
            <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
              <Slider min={5} max={15} value={pageCount} onChange={setPageCount} style={{ flex: 1 }} />
              <InputNumber min={5} max={15} value={pageCount} onChange={(v) => setPageCount(v || 8)} style={{ width: 70 }} />
            </div>
          </div>
          <Button type="primary" icon={<RobotOutlined />} onClick={handlePreview}
            loading={loading} block size="large">
            {loading ? 'AI 正在生成...' : (directGenerate ? 'AI 直接生成 PPT' : 'AI 生成大纲预览')}
          </Button>
          <div style={{ marginTop: 8 }}>
            <label>
              <input type="checkbox" checked={directGenerate} onChange={(e) => setDirectGenerate(e.target.checked)} style={{ marginRight: 8 }} />
              直接生成 PPT（跳过大纲预览步骤）
            </label>
          </div>
          {/* Direct generate toggle & template/logo selectors */}
          <Card size="small" title={<><AppstoreOutlined /> 布局模板（选填）</>} style={{ marginTop: 8 }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              <Tag
                color={selectedLayoutTemplateId === 0 ? 'blue' : 'default'}
                style={{ cursor: 'pointer', padding: '4px 12px' }}
                onClick={() => setSelectedLayoutTemplateId(0)}
              >默认风格</Tag>
              {layoutTemplates.map((t: any) => (
                <Tag
                  key={t.id}
                  color={selectedLayoutTemplateId === t.id ? 'blue' : 'default'}
                  style={{ cursor: 'pointer', padding: '4px 12px', borderLeft: `4px solid ${t.color_primary || '#d9d9d9'}` }}
                  onClick={() => setSelectedLayoutTemplateId(t.id)}
                >{t.label}</Tag>
              ))}
            </div>
          </Card>
          <Card size="small" title="叠加学校 Logo（选填）" style={{ marginTop: 4 }}>
            <Select
              value={selectedLogoId}
              onChange={setSelectedLogoId}
              placeholder="选择 Logo"
              style={{ width: '100%' }}
              allowClear
              options={[
                { value: 0, label: '不叠加 Logo' },
                ...logos.map((l: any) => ({ value: l.id, label: l.name })),
              ]}
            />
          </Card>
        </Space>
      )}

      {step === 'preview' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Title level={5} style={{ margin: 0 }}><FilePptOutlined /> 大纲预览（可编辑）</Title>
            <Space>
              <Button onClick={() => setStep('input')}>返回修改</Button>
              <Button type="primary" icon={<FilePptOutlined />} onClick={handleGenerate} loading={loading}>
                {loading ? '正在生成...' : '确认并生成 PPT'}
              </Button>
            </Space>
          </div>
          <Text type="secondary">可修改下方内容，确认后生成 PPT 文件</Text>
          {editablePages.map((page: any, idx: number) => {
            const pageLabel = page.type === 'cover' ? '封面' : page.type === 'toc' ? '目录' : page.type === 'end' ? '结束页' : `第 ${idx} 页`;
            return (
              <Card key={idx} size="small" title={<Space><Tag>{pageLabel}</Tag> 标题：{page.title}</Space>}
                extra={<Text type="secondary" style={{ fontSize: 12 }}>{page.type}</Text>}>
                <div style={{ marginBottom: 8 }}>
                  <Text style={{ fontSize: 12 }}>页面标题</Text>
                  <Input id={`ppt-page-title-${idx}`} name={`ppt-page-title-${idx}`} size="small" value={page.title} onChange={(e) => updatePage(idx, 'title', e.target.value)} />
                </div>
                {page.type !== 'section' && (
                  <div style={{ marginBottom: 8 }}>
                    <Text style={{ fontSize: 12 }}>内容描述</Text>
                    <TextArea id={`ppt-page-content-${idx}`} name={`ppt-page-content-${idx}`} size="small" rows={2} value={page.content || ''} onChange={(e) => updatePage(idx, 'content', e.target.value)} />
                  </div>
                )}
                {page.points && page.points.length > 0 && (
                  <div>
                    <Text style={{ fontSize: 12 }}>要点列表</Text>
                    {page.points.map((point: string, pi: number) => (
                      <Input key={pi} id={`ppt-page-point-${idx}-${pi}`} name={`ppt-page-point-${idx}-${pi}`} size="small" value={point}
                        onChange={(e) => { const np = [...page.points]; np[pi] = e.target.value; updatePage(idx, 'points', np); }}
                        style={{ marginTop: 4 }}
                        prefix={<Tag color="blue" style={{ fontSize: 10, lineHeight: '18px' }}>{pi + 1}</Tag>} />
                    ))}
                  </div>
                )}
              </Card>
            );
          })}
          <Button type="primary" icon={<FilePptOutlined />} onClick={handleGenerate} loading={loading} block size="large">
            {loading ? '正在生成...' : '确认并生成 PPT'}
          </Button>
        </Space>
      )}

      {step === 'result' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <Card title={`📊 ${pptResult?.title || '团日活动PPT'}`}
            extra={pptResult?.file_path ? (
              <Button type="primary" icon={<DownloadOutlined />}
                href={`/${pptResult.file_path.replace(/\\/g, '/')}`} target="_blank">下载 PPT</Button>
            ) : null}>
            <div style={{ marginBottom: 16 }}>
              {pptResult?.file_path && <Tag color="green">PPT 文件已生成</Tag>}
              {!pptResult?.file_path && <Tag color="red">文件生成失败</Tag>}
            </div>
            {pptResult?.markdown && (
              <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 8, whiteSpace: 'pre-wrap', fontFamily: 'monospace', fontSize: 13, maxHeight: 500, overflow: 'auto' }}>
                {pptResult.markdown}
              </div>
            )}
          </Card>
          <Button onClick={() => { setStep('input'); setPptResult(null); }} block>重新生成</Button>
        </Space>
      )}
    </div>
  );
};

const GeneratePptImage: React.FC = () => {
  const [theme, setTheme] = useState('');
  const [requirements, setRequirements] = useState('');
  const [style, setStyle] = useState('');
  const [presenter, setPresenter] = useState('');
  const [pageCount, setPageCount] = useState<number>(8);
  const [step, setStep] = useState<'input' | 'preview' | 'generating' | 'done'>('input');
  const [loading, setLoading] = useState(false);
  const [pptData, setPptData] = useState<any>(null);
  const [previewUrl, setPreviewUrl] = useState<string>('');
  const [outputDir, setOutputDir] = useState<string>('');
  const [progress, setProgress] = useState({ current: 0, total: 0 });
  const [coverUrl, setCoverUrl] = useState<string>('');
  const [contentUrl, setContentUrl] = useState<string>('');
  const [result, setResult] = useState<any>(null);
  const [converting, setConverting] = useState(false);
  const [logos, setLogos] = useState<any[]>([]);
  const [logoId, setLogoId] = useState<number>(0);

  useEffect(() => {
    logoService.list().then((res: any) => setLogos(res.data || [])).catch(() => {});
  }, []);

  const handlePreview = async () => {
    if (!theme.trim()) { message.warning('请输入主题'); return; }
    setLoading(true);
    try {
      const res: any = await agentService.generatePptImage(theme, requirements, style, presenter, undefined, pageCount, true, logoId);
      const data = res.data;
      setPptData(data.ppt_data);
      if (data.output_dir) {
        const dirParts = data.output_dir.split('/');
        const dirName = dirParts[dirParts.length - 1];
        setPreviewUrl(`/uploads/ppt_images/${dirName}/preview.png`);
        setOutputDir(`uploads/ppt_images/${dirName}`);
      }
      setStep('preview');
      message.success('预览已生成');
    } catch (e: any) {
      message.error(e?.response?.data?.detail || '预览生成失败');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    setStep('generating');
    setProgress({ current: 0, total: pageCount });
    try {
      const res: any = await agentService.generatePptImage(theme, requirements, style, presenter, undefined, pageCount, false, logoId);
      const data = res.data;
      setPptData(data.ppt_data);
      if (data.output_dir) {
        const dirParts = data.output_dir.split('/');
        const dirName = dirParts[dirParts.length - 1];
        setCoverUrl(`/uploads/ppt_images/${dirName}/slide_01.png`);
        setContentUrl(`/uploads/ppt_images/${dirName}/all_slides.png`);
        setOutputDir(`uploads/ppt_images/${dirName}`);
      }
      setResult(data);
      setProgress({ current: data.page_count || 0, total: data.page_count || 0 });
      setStep('done');
      message.success(`封面 + ${data.content_page_count || 0} 页内容生成成功！`);
    } catch (e: any) {
      message.error(e?.response?.data?.detail || '图片生成失败');
      setStep('preview');
    }
  };

  const handleConvertToPpt = async () => {
    if (!outputDir) return;
    setConverting(true);
    try {
      const res: any = await agentService.generatePptFromImages(outputDir, result?.page_count || pageCount);
      const pptPath = res.data.pptx_path;
      message.success('PPT 文件生成成功！');
      const link = document.createElement('a');
      link.href = `/${pptPath.replace(/\\/g, '/')}`;
      link.download = pptPath.split('/').pop() || 'presentation.pptx';
      link.click();
    } catch (e: any) {
      message.error(e?.response?.data?.detail || 'PPT 生成失败');
    } finally {
      setConverting(false);
    }
  };

  return (
    <div style={{ maxWidth: 900, margin: '0 auto' }}>
      {step === 'input' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div>
            <Text strong>活动主题</Text>
            <Input value={theme} onChange={(e) => setTheme(e.target.value)}
              placeholder="如：学习二十大精神、五四青年节、学雷锋志愿服务..."
              size="large" style={{ marginTop: 8 }} />
          </div>
          <div>
            <Text strong>额外要求（选填）</Text>
            <TextArea value={requirements} onChange={(e) => setRequirements(e.target.value)}
              placeholder="对 PPT 内容的额外要求..." rows={2} style={{ marginTop: 8 }} />
          </div>
          <div style={{ display: 'flex', gap: 12 }}>
            <div style={{ flex: 1 }}>
              <Text strong>风格（选填）</Text>
              <Input value={style} onChange={(e) => setStyle(e.target.value)}
                placeholder="如：政务风、科技风、国潮风..." style={{ marginTop: 4 }} />
            </div>
            <div style={{ flex: 1 }}>
              <Text strong>汇报人（选填）</Text>
              <Input value={presenter} onChange={(e) => setPresenter(e.target.value)}
                placeholder="默认使用你的姓名" style={{ marginTop: 4 }} />
            </div>
          </div>
          <div>
            <Text strong>PPT 页数：<span style={{ color: '#722ed1' }}>{pageCount}</span> 页</Text>
            <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
              <Slider min={5} max={15} value={pageCount} onChange={setPageCount} style={{ flex: 1 }} />
              <InputNumber min={5} max={15} value={pageCount} onChange={(v) => setPageCount(v || 8)} style={{ width: 70 }} />
            </div>
          </div>
          <Button type="primary" icon={<PictureOutlined />} onClick={handlePreview}
            loading={loading} block size="large"
            style={{ height: 48, background: '#722ed1', borderColor: '#722ed1' }}>
            {loading ? '正在生成预览...' : '生成预览'}
          </Button>
        </Space>
      )}
      {step === 'preview' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Title level={5} style={{ margin: 0 }}><PictureOutlined /> 全部页面预览</Title>
            <Button size="small" onClick={() => setStep('input')}>重新设置</Button>
          </div>
          {previewUrl && (
            <div style={{ textAlign: 'center' }}>
              <img src={previewUrl} alt="Preview" style={{ width: '100%', border: '1px solid #f0f0f0', borderRadius: 8 }} />
            </div>
          )}
          <Card size="small" title="内容大纲">
            {(pptData?.pages || []).map((page: any, idx: number) => {
              const label = page.type === 'cover' ? '封面' : page.type === 'toc' ? '目录' : page.type === 'end' ? '结束' : '内页';
              return <div key={idx} style={{ padding: '4px 0', display: 'flex', gap: 8, alignItems: 'center' }}>
                <Tag style={{ width: 48, textAlign: 'center' }}>{label}</Tag>
                <Text>{page.title}</Text>
              </div>;
            })}
          </Card>
          <Button type="primary" icon={<PictureOutlined />} onClick={handleGenerate}
            block size="large"
            style={{ height: 48, background: '#722ed1', borderColor: '#722ed1' }}>
            确认并生成全部页面
          </Button>
        </Space>
      )}
      {step === 'generating' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle" align="center">
          <div style={{ textAlign: 'center', padding: '60px 0' }}>
            <Spin size="large" />
            <Title level={5} style={{ marginTop: 24 }}>
              {progress.total > 0 ? `正在生成 ${progress.current}/${progress.total} 页...` : '正在生成...'}
            </Title>
          </div>
        </Space>
      )}
      {step === 'done' && (
        <Space direction="vertical" style={{ width: '100%' }} size="middle">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Title level={5} style={{ margin: 0 }}><PictureOutlined /> PPT 生成完成</Title>
            <Space>
              <Tag color="purple">共 {result?.page_count || 0} 页</Tag>
              <Button size="small" icon={<FilePptOutlined />} onClick={handleConvertToPpt} loading={converting}>
                {converting ? '生成中...' : '生成PPT'}
              </Button>
            </Space>
          </div>
          <Card size="small" title="封面预览">
            <div style={{ textAlign: 'center' }}>
              {coverUrl && <img src={coverUrl} alt="Cover" style={{ maxWidth: '100%', maxHeight: 500, border: '1px solid #f0f0f0', borderRadius: 8 }} />}
            </div>
          </Card>
          {contentUrl && (
            <Card size="small" title={`内容页预览（共 ${result?.content_page_count || 0} 页）`}>
              <div style={{ textAlign: 'center' }}>
                <img src={contentUrl} alt="Content" style={{ width: '100%', border: '1px solid #f0f0f0', borderRadius: 8 }} />
              </div>
            </Card>
          )}
          <Card size="small" title="内容大纲">
            {(pptData?.pages || []).map((page: any, idx: number) => {
              const label = page.type === 'cover' ? '封面' : page.type === 'toc' ? '目录' : page.type === 'end' ? '结束' : '内页';
              return <div key={idx} style={{ padding: '4px 0', display: 'flex', gap: 8, alignItems: 'center' }}>
                <Tag style={{ width: 48, textAlign: 'center' }}>{label}</Tag>
                <Text>{page.title}</Text>
              </div>;
            })}
          </Card>
          <Button onClick={() => { setStep('input'); setResult(null); setCoverUrl(''); setContentUrl(''); setOutputDir(''); setPptData(null); setPreviewUrl(''); }} block>重新生成</Button>
        </Space>
      )}
    </div>
  );
};

export default AgentPage;

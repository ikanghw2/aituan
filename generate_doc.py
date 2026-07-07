"""生成团务知识 Word 文档（内容源自中国共青团网 www.gqt.org.cn）"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

doc = Document()

# ========== 样式设置 ==========
style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(11)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ========== 封面 ==========
for _ in range(6):
    doc.add_paragraph('')

title_para = doc.add_paragraph()
title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_para.add_run('共青团团务知识手册')
run.font.size = Pt(28)
run.font.bold = True
run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)

doc.add_paragraph('')

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('（内容整理自中国共青团网 www.gqt.org.cn）')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

for _ in range(4):
    doc.add_paragraph('')

date_para = doc.add_paragraph()
date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = date_para.add_run('AI 团务管理平台 · 2025年6月整理')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)

doc.add_page_break()

# ========== 目录页 ==========
doc.add_heading('目 录', level=1)
toc_items = [
    '第一章 共青团性质与基本任务',
    '第二章 团员发展与管理',
    '第三章 "三会两制一课"实施细则',
    '第四章 团费收缴与管理',
    '第五章 推优入党工作',
    '第六章 团的组织关系转接',
    '第七章 团的标识规范（团旗、团徽、团歌、团员证）',
    '第八章 团章总则全文',
    '第九章 团务知识常见问答',
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.space_after = Pt(6)

doc.add_page_break()

# ========== 辅助函数 ==========
def add_section(title, content_pairs):
    """添加章节，content_pairs 为 (小标题, 正文) 列表"""
    doc.add_heading(title, level=1)
    for sub_title, body in content_pairs:
        if sub_title:
            doc.add_heading(sub_title, level=2)
        if isinstance(body, list):
            for item in body:
                doc.add_paragraph(item, style='List Bullet')
        else:
            for line in body.split('\n'):
                if line.strip():
                    p = doc.add_paragraph(line.strip())
                    p.paragraph_format.space_after = Pt(4)


# ========== 第一章 ==========
doc.add_heading('第一章 共青团性质与基本任务', level=1)

doc.add_heading('一、共青团的性质', level=2)
doc.add_paragraph(
    '中国共产主义青年团是中国共产党领导的先进青年的群团组织，'
    '是广大青年在实践中学习中国特色社会主义和共产主义的学校，'
    '是中国共产党的助手和后备军。'
)
doc.add_paragraph(
    '（来源：《中国共产主义青年团章程》总则）'
)

doc.add_heading('二、共青团在新时代的基本任务', level=2)
doc.add_paragraph(
    '高举中国特色社会主义伟大旗帜，以习近平新时代中国特色社会主义思想为指导，'
    '把培养社会主义建设者和接班人作为根本任务，把巩固和扩大党执政的青年群众基础'
    '作为政治责任，把围绕中心、服务大局作为工作主线。'
)

doc.add_heading('三、团支部的职责', level=2)
doc.add_paragraph(
    '团支部作为团的基础组织，担负直接教育团员、管理团员、监督团员和'
    '组织青年、宣传青年、凝聚青年、服务青年的职责。'
)

doc.add_page_break()

# ========== 第二章 ==========
doc.add_heading('第二章 团员发展与管理', level=1)

doc.add_heading('一、入团条件', level=2)
doc.add_paragraph(
    '年龄在十四周岁以上，二十八周岁以下的中国青年，承认团的章程，'
    '愿意参加团的一个组织并在其中积极工作、执行团的决议和按期交纳团费的，'
    '可以申请加入中国共产主义青年团。'
    '（来源：《团章》第一条）'
)

doc.add_heading('二、入团程序', level=2)
steps = [
    '申请入团的青年应有两名团员作介绍人',
    '介绍人负责地向被介绍人说明团章，向团组织说明被介绍人的思想、表现和经历',
    '向支部委员会提出申请，填写入团志愿书',
    '经支部大会讨论通过和上级委员会批准',
    '新团员必须参加入团仪式，在团旗下进行入团宣誓',
    '从支部大会通过之日起取得团籍、计算团龄，并交纳团费',
]
for i, step in enumerate(steps, 1):
    doc.add_paragraph(f'{i}. {step}')

doc.add_heading('三、团员义务与权利', level=2)
doc.add_paragraph('团员必须履行下列义务：')
duties = [
    '努力学习马克思列宁主义、毛泽东思想、邓小平理论、"三个代表"重要思想、科学发展观、习近平新时代中国特色社会主义思想',
    '宣传、执行党的基本路线和各项方针政策，积极参加改革开放和社会主义现代化建设',
    '自觉遵守国家的法律法规和团的纪律，执行团的决议',
    '接受国防教育，增强国防意识，积极履行保卫祖国的义务',
    '虚心向人民群众学习，热心帮助青年进步，及时反映青年的意见和要求',
    '开展批评和自我批评，勇于改正缺点和错误，自觉维护团结',
]
for d in duties:
    doc.add_paragraph(d, style='List Bullet')

doc.add_heading('四、团员发展工作要求', level=2)
doc.add_paragraph(
    '基层团组织应严格把控"三关"：\n'
    '1. 严把入口关：建立积分入团制度，规范发展程序\n'
    '2. 严把管理关：严格落实"三会两制一课"\n'
    '3. 严把成长关：做好推优入党、学社衔接'
)

doc.add_page_break()

# ========== 第三章 ==========
doc.add_heading('第三章 "三会两制一课"实施细则', level=1)

doc.add_paragraph(
    '《中国共产主义青年团基层组织"三会两制一课"实施细则（试行）》'
    '由共青团中央于2017年1月19日发布。'
)

doc.add_heading('一、支部大会', level=2)
doc.add_paragraph(
    '支部大会是指由团的支部委员会召集的支部全体团员参加的会议。'
    '支部大会是团支部的最高领导机构。'
)
items = [
    '召开时限：每季度至少召开1次',
    '会议内容：讨论接收新团员、表决团内重要事项、讨论支部工作计划等',
    '表决要求：讨论接收新团员的支部大会，有表决权的到会人数必须超过应到会有表决权人数的半数',
    '决议通过：赞成人数超过应到会有表决权团员的半数，才能通过决议',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('二、支部委员会', level=2)
doc.add_paragraph(
    '支部委员会由支部大会选举产生，是支部在大会闭会期间的领导机构，负责团支部的日常工作。'
)
items = [
    '召开时限：每月至少召开1次',
    '会议内容：研究支部工作计划、总结工作经验、分析团员思想动态',
    '任期：大、中学校学生支部委员会每届任期一年，其他每届任期三年',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('三、团小组会', level=2)
doc.add_paragraph(
    '团小组是团支部的组成部分，由支部委员会或支部大会决定设立。'
    '团小组会由团小组长负责召集，可根据工作需要随时召开。'
)
items = [
    '组织团员学习党的路线方针政策',
    '落实支部决议，分配工作任务',
    '开展批评和自我批评',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('四、团员教育评议制度', level=2)
doc.add_paragraph(
    '团员教育评议制度是团的组织生活的重要组成部分，是对团员进行教育、管理和服务的重要形式。'
)
items = [
    '开展频次：每年至少开展1次',
    '评议等级：优秀、合格、基本合格、不合格',
    '评议方式：团员自我总结、民主评议、组织评价相结合',
    '结果运用：评议结果作为团籍注册、评优评先、推优入党的主要依据',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('五、团员年度团籍注册制度', level=2)
items = [
    '注册时间：每年1月办理',
    '注册方式：结合团员教育评议进行',
    '注册管理：依托"智慧团建"系统开展网上团务管理',
    '对评议不合格的团员，暂缓注册或不予注册',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('六、团课', level=2)
items = [
    '开展频次：每季度至少开展1次',
    '学习对象：面向全体团员和入团积极分子',
    '学时要求：入团积极分子在发展入团前须参加不少于8学时的团课学习',
    '内容范围：党的理论、团章知识、时事政策、优良传统等',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ========== 第四章 ==========
doc.add_heading('第四章 团费收缴与管理', level=1)

doc.add_heading('一、团费收缴依据', level=2)
doc.add_paragraph(
    '《中国共产主义青年团章程》第九章第四十一条规定：团的经费来源主要是：'
)
items = [
    '团员交纳的团费',
    '党和政府以及企事业单位关于青少年事业的经费和团的工作经费',
    '正当的社会资助',
    '团组织的其它合法收入',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('二、团员交纳团费的义务', level=2)
items = [
    '团员有按期交纳团费的义务（团章第一条、第二条）',
    '团员没有正当理由，连续六个月不交纳团费、不过团的组织生活，或连续六个月不做团组织分配的工作，均被认为是自行脱团（团章第八条）',
    '被批准入团的青年，从支部大会通过之日起取得团籍、计算团龄，并交纳团费',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('三、团费管理要求', level=2)
items = [
    '团费收缴是四项基础团务之一',
    '各级团组织应做好经常性团费收缴工作',
    '做好团费使用情况的公示',
    '办理超龄团员的离团手续',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ========== 第五章 ==========
doc.add_heading('第五章 推优入党工作', level=1)

doc.add_heading('一、推优入党的法律依据', level=2)
doc.add_paragraph(
    '《中国共产主义青年团章程》第二十四条第（七）项规定，团的基层组织的基本任务之一是：'
    '"对团员进行党的基本知识和党的历史教育，推荐优秀团员作党的发展对象；'
    '发现和培养青年中的优秀人才，推荐他们进入更重要的生产和工作岗位。"'
)

doc.add_heading('二、推优入党的意义', level=2)
items = [
    '共青团作为党的助手和后备军，推优入党是党对共青团提出的重要要求',
    '是团组织向党组织输送新鲜血液的重要途径',
    '是党对共青团领导的具体体现',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('三、推优对象基本条件', level=2)
items = [
    '认真学习马克思主义理论，有坚定的共产主义信念',
    '入党动机端正，积极拥护并认真贯彻党的路线、方针、政策',
    '在政治学习和组织生活中表现积极，起表率作用',
    '学习成绩良好，工作积极肯干',
    '递交入党申请书期满3个月以上',
    '定期向党组织书面汇报思想',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('四、推优工作程序', level=2)
steps = [
    '资格审核：团支部对申请入党的团员进行资格审查，提出大名单',
    '民主评议：召开团员支部大会或支部委员会，对申请入党的团员进行民主评议',
    '确定推荐对象：团支部讨论确定推荐名单，向学院分团委推荐',
    '培养考察：分团委对推荐对象进行培养、考察，初定推优对象',
    '正式推荐：填写《优秀团员入党推荐表》，向学生党支部推荐',
    '党组织接续培养：条件成熟的确定为发展对象，需要进一步培养的确定为入党积极分子',
]
for i, step in enumerate(steps, 1):
    doc.add_paragraph(f'{i}. {step}')

doc.add_heading('五、推优工作重要原则', level=2)
items = [
    '坚持党章规定的基本条件和标准，保证质量',
    '未经"推优"及未填写推荐对象登记表的团员，一律不予吸收入党',
    '坚持党建带团建，团建促"推优"',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ========== 第六章 ==========
doc.add_heading('第六章 团的组织关系转接', level=1)

doc.add_heading('一、转接基本要求', level=2)
doc.add_paragraph(
    '团员由一个基层组织转移到另一个基层组织，必须及时办理组织关系转接手续。'
)
doc.add_paragraph('主要转接场景：')
items = [
    '升学：从高中升入大学，由原学校团组织转至大学团组织',
    '毕业：从学校转入工作单位或户籍地团组织（学社衔接）',
    '转学：因转学需要转移团组织关系',
    '工作调动：因就业或工作变动需要转移',
]
for item in items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('二、"学社衔接"要求', level=2)
doc.add_paragraph(
    '学社衔接是指毕业学生团员从学校团组织转移到社会基层团组织的工作。'
    '依托"智慧团建"系统进行线上转接，要求转接率达到100%。'
)

doc.add_heading('三、转接流程', level=2)
steps = [
    '团员向原团组织提出转接申请',
    '原团组织在"智慧团建"系统发起转出',
    '目标团组织审核接收',
    '转入后纳入新的团组织管理',
]
for i, step in enumerate(steps, 1):
    doc.add_paragraph(f'{i}. {step}')

doc.add_page_break()

# ========== 第七章 ==========
doc.add_heading('第七章 团的标识规范', level=1)

doc.add_heading('一、团旗', level=2)
doc.add_paragraph(
    '旗面为红色，象征革命胜利；左上角缀黄色五角星，周围环绕黄色圆圈，'
    '象征中国青年一代紧密团结在中国共产党周围。'
)

doc.add_heading('二、团徽', level=2)
doc.add_paragraph(
    '内容为团旗、齿轮、麦穗、初升的太阳及其光芒，写有"中国共青团"五字的绶带。'
    '象征着共青团在党的思想的光辉照耀下，团结各族青年，朝着党所指引的方向奋勇前进。'
)

doc.add_heading('三、团歌', level=2)
doc.add_paragraph('《光荣啊，中国共青团》——胡宏伟作词，雷雨声作曲。')

doc.add_heading('四、团员证', level=2)
doc.add_paragraph(
    '封面为墨绿色，象征着青春和朝气蓬勃的青年运动；'
    '封面上方印有红色烫金团徽。'
)

doc.add_page_break()

# ========== 第八章 ==========
doc.add_heading('第八章 团章总则（全文）', level=1)
doc.add_paragraph('（摘自《中国共产主义青年团章程》总则部分）')
doc.add_paragraph(
    '中国共产主义青年团是中国共产党领导的先进青年的群团组织，'
    '是广大青年在实践中学习中国特色社会主义和共产主义的学校，'
    '是中国共产党的助手和后备军。'
)
doc.add_paragraph('')
doc.add_paragraph(
    '中国共产党领导是中国特色社会主义最本质的特征，是中国社会主义'
    '现代化建设的根本保证。中国共产主义青年团坚决拥护中国共产党的纲领，'
    '以马克思列宁主义、毛泽东思想、邓小平理论、"三个代表"重要思想、'
    '科学发展观、习近平新时代中国特色社会主义思想为行动指南。'
)

doc.add_page_break()

# ========== 第九章 ==========
doc.add_heading('第九章 团务知识常见问答', level=1)

qa_list = [
    ('什么是"3214基础团务"？',
     '"3"指三会（支部大会、支部委员会、团小组会），"2"指两制（团员教育评议制度、团员年度团籍注册制度），"1"指一课（团课），"4"指四项基础团务（团员发展、团费收缴、团组织关系转接、推优入党）。'),
    ('多长时间召开一次支部大会？',
     '支部大会每季度至少召开1次，是团支部的最高领导机构。'),
    ('多长时间召开一次支部委员会？',
     '支部委员会每月至少召开1次，是支部在大会闭会期间的领导机构。'),
    ('多长时间上一次团课？',
     '团课每季度至少开展1次。入团积极分子在入团前须参加不少于8学时的团课学习。'),
    ('团员没有正当理由不交纳团费会有什么后果？',
     '连续六个月不交纳团费、不过团的组织生活，或连续六个月不做团组织分配的工作，均被认为是自行脱团。'),
    ('入团的年龄条件是什么？',
     '年龄在十四周岁以上，二十八周岁以下的中国青年可以申请入团。'),
    ('推优入党的基本程序是什么？',
     '资格审核→民主评议→确定推荐对象→培养考察→正式推荐→党组织接续培养。'),
    ('团组织关系转接有哪些情形？',
     '升学、毕业、转学、工作调动等情形均需要及时办理组织关系转接。'),
    ('"学社衔接"是指什么？',
     '指毕业学生团员从学校团组织转移到社会基层团组织的工作，依托"智慧团建"系统进行线上转接。'),
    ('团员教育评议每年开展几次？结果如何运用？',
     '每年至少开展1次，分优秀、合格、基本合格、不合格四个等次。评议结果作为团籍注册、评优评先、推优入党的主要依据。'),
]

for q, a in qa_list:
    doc.add_heading(q, level=2)
    doc.add_paragraph(a)

# ========== 保存 ==========
output_path = 'd:/大学学习/vscode/AI+团建/团务知识手册.docx'
doc.save(output_path)
print(f'>>> 文档已生成：{output_path}')

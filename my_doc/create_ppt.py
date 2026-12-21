from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ---------- colors ----------
WHITE       = RGBColor(0xFF,0xFF,0xFF)
BLACK       = RGBColor(0x1A,0x1A,0x1A)
DARK        = RGBColor(0x33,0x33,0x33)
MID         = RGBColor(0x66,0x66,0x66)
LIGHT       = RGBColor(0x99,0x99,0x99)
BLUE        = RGBColor(0x1A,0x73,0xE8)
TEAL        = RGBColor(0x00,0x7B,0x7F)
RED         = RGBColor(0xC5,0x22,0x1F)
ORANGE      = RGBColor(0xE3,0x74,0x00)
GREEN       = RGBColor(0x34,0xA8,0x53)
BORDER      = RGBColor(0xDD,0xDD,0xDD)
LIGHT_BG    = RGBColor(0xF5,0xF5,0xF5)
SECTION_BG  = RGBColor(0xFA,0xFA,0xFA)
HL_BG       = RGBColor(0xE8,0xF0,0xFE)
PH_BG       = RGBColor(0xF8,0xF9,0xFA)
PH_BORDER   = RGBColor(0xBB,0xBB,0xBB)
FONT        = 'Microsoft YaHei'

# ---------- helpers ----------
def bg(slide, c=WHITE):
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = c

def rect(slide, l, t, w, h, fill=None, border=None, bw=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    if fill: s.fill.solid(); s.fill.fore_color.rgb = fill
    else: s.fill.background()
    if border: s.line.color.rgb = border; s.line.width = Pt(bw if bw else 0.5)
    else: s.line.fill.background()
    return s

def rrect(slide, l, t, w, h, fill=None, border=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    if fill: s.fill.solid(); s.fill.fore_color.rgb = fill
    else: s.fill.background()
    if border: s.line.color.rgb = border; s.line.width = Pt(0.5)
    else: s.line.fill.background()
    return s

def tb(slide, l, t, w, h, text, fs=18, c=BLACK, bold=False, align=PP_ALIGN.LEFT):
    bx = slide.shapes.add_textbox(l, t, w, h)
    tf = bx.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text; p.font.size = Pt(fs); p.font.color.rgb = c
    p.font.bold = bold; p.font.name = FONT; p.alignment = align
    return bx

def ml(slide, l, t, w, h, lines):
    bx = slide.shapes.add_textbox(l, t, w, h)
    tf = bx.text_frame; tf.word_wrap = True
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i==0 else tf.add_paragraph()
        if isinstance(ln, str):
            p.text = ln; p.font.size = Pt(13); p.font.color.rgb = DARK
        else:
            p.text = ln[0]; p.font.size = Pt(ln[1] if len(ln)>1 else 13)
            p.font.color.rgb = ln[2] if len(ln)>2 else DARK
            p.font.bold = ln[3] if len(ln)>3 else False
        p.font.name = FONT; p.space_after = Pt(3)
    return bx

def pn(slide, n):
    tb(slide, Inches(12.3), Inches(7.1), Inches(0.8), Inches(0.25), str(n), fs=9, c=LIGHT, align=PP_ALIGN.RIGHT)

def stitle(slide, title, subtitle=None):
    rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.04), fill=BLUE)
    tb(slide, Inches(0.8), Inches(0.25), Inches(11.5), Inches(0.5), title, fs=23, c=BLACK, bold=True)
    if subtitle:
        tb(slide, Inches(0.8), Inches(0.72), Inches(11.5), Inches(0.3), subtitle, fs=11, c=MID)
    rect(slide, Inches(0.8), Inches(1.12), Inches(0.04), Inches(0.26), fill=BLUE)

def acard(slide, l, t, w, h, accent, bg=WHITE):
    rect(slide, l, t, w, h, fill=bg, border=BORDER)
    rect(slide, l, t, w, Inches(0.04), fill=accent)

def section(n, title, sub):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg(slide)
    rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=SECTION_BG)
    rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), fill=BLUE)
    tb(slide, Inches(0.8), Inches(2.5), Inches(1.8), Inches(1.1), f'0{n}', fs=60, c=BLUE, bold=True)
    tb(slide, Inches(2.8), Inches(2.65), Inches(9), Inches(0.8), title, fs=38, c=BLACK, bold=True)
    rect(slide, Inches(2.8), Inches(3.55), Inches(2.5), Inches(0.03), fill=BLUE)
    tb(slide, Inches(2.8), Inches(3.8), Inches(9), Inches(0.45), sub, fs=15, c=MID)

def placeholder(slide, l, t, w, h, label):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = PH_BG
    s.line.color.rgb = PH_BORDER; s.line.width = Pt(1.5)
    s.line.dash_style = 2
    cy = t + h/2 - Inches(0.35)
    tb(slide, l+Inches(0.15), cy, w-Inches(0.3), Inches(0.3), '📷', fs=18, c=PH_BORDER, align=PP_ALIGN.CENTER)
    tb(slide, l+Inches(0.15), cy+Inches(0.3), w-Inches(0.3), Inches(0.3), label, fs=10, c=MID, bold=True, align=PP_ALIGN.CENTER)

# ============================================================
# SLIDE 1 — COVER
# ============================================================
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s)
rect(s, Inches(0), Inches(0), Inches(13.333), Inches(0.06), fill=BLUE)
tb(s, Inches(1.5), Inches(1.8), Inches(10.3), Inches(1.2), '医疗废物智能识别\n与自动分拣系统', fs=42, c=BLACK, bold=True, align=PP_ALIGN.CENTER)
tb(s, Inches(1.5), Inches(3.35), Inches(10.3), Inches(0.5), '基于 YOLOv11n + SmolVLA 端到端具身智能', fs=18, c=MID, align=PP_ALIGN.CENTER)
rect(s, Inches(5.5), Inches(4.05), Inches(2.3), Inches(0.025), fill=BLUE)
tb(s, Inches(1.5), Inches(4.4), Inches(10.3), Inches(0.4), '睿抗机器人开发者大赛 · CAIR赛道 · AI视觉应用', fs=15, c=LIGHT, align=PP_ALIGN.CENTER)
tb(s, Inches(1.5), Inches(5.1), Inches(10.3), Inches(0.4), '"感知—识别—决策—执行" 全链路闭环    |    低成本 · 可离线 · 易部署', fs=14, c=LIGHT, align=PP_ALIGN.CENTER)

# ============================================================
# 01 项目背景
# ============================================================
section(1, '项目背景', '医疗废物前端分类的行业痛点与政策驱动')

# --- S3: 什么是医疗废物 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '什么是医疗废物？', '医疗废物的定义、危害途径与五大类别体系')
pn(s, 3)
# left text
acard(s, Inches(0.8), Inches(1.55), Inches(6.0), Inches(3.2), RED)
tb(s, Inches(1.0), Inches(1.65), Inches(5.5), Inches(0.22), '医疗废物的危害', fs=14, c=RED, bold=True)
ml(s, Inches(1.0), Inches(1.95), Inches(5.5), Inches(2.6), [
    '医疗废物是指医疗卫生机构在诊疗、预防、保健等活动中产生',
    '的具有直接或间接感染性、毒性及其他危害性的废物。',
    '',
    '• WHO 指出不规范处置的医疗废物可传播超过 20 种危险病原体',
    '• 包括 HIV、乙型肝炎病毒、丙型肝炎病毒等',
    '• 可通过直接接触、气溶胶吸入、污染水源等多种途径危害人体',
    '• 危害等级远超普通生活垃圾，可能成为传染病扩散的载体',
    '',
    ('国家法规体系：', 11, BLACK, True),
    '• 2003年《医疗废物管理条例》奠定基本法律框架',
    '• 2021年《医疗废物分类目录》时隔18年修订',
    '• 五大类别：感染性 | 损伤性 | 病理性 | 药物性 | 化学性',
])
# right image
placeholder(s, Inches(7.2), Inches(1.55), Inches(5.3), Inches(3.2), '【插入图片】医疗废物危害途径 & 五大类别体系图')
# bottom
rect(s, Inches(0.8), Inches(4.95), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(5.05), Inches(11.7), Inches(0.55),
   '我国医疗废物产生量持续增长：2019年118万吨 → 2024年282.1万吨，预计2026年突破300万吨。前端分类规范化管理愈发迫切。',
   fs=11, c=MID)

# --- S4: 现状和政策 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '医疗废物现状和政策规定', '产生量增长趋势 + 政策法规体系演进')
pn(s, 4)
placeholder(s, Inches(0.8), Inches(1.55), Inches(5.8), Inches(3.5), '【插入图片】2019-2026年全国医疗废物产生量及预测')
acard(s, Inches(7.0), Inches(1.55), Inches(5.5), Inches(3.5), BLUE)
tb(s, Inches(7.2), Inches(1.65), Inches(5.1), Inches(0.22), '政策法规体系', fs=14, c=BLUE, bold=True)
ml(s, Inches(7.2), Inches(1.95), Inches(5.1), Inches(2.8), [
    '国家医疗废物监管体系已从单一末端处置管理向全链条',
    '精细化管控转型，法规体系日趋完善：',
    '',
    '• 2003年《医疗废物管理条例》— 基本法律框架',
    '• 《医疗卫生机构医疗废物管理办法》— 细化操作规范',
    '• 2021年《医疗废物分类目录（2021年版）》— 五大类别',
    '  及豁免清单，对安瓿瓶等收集方式作出专项说明',
    '',
    ('"十四五"核心要求：', 11, BLACK, True),
    '• 县级以上城市医疗废物无害化处置率达 99% 以上',
    '• 各县（市）建成完整收集转运处置体系',
    '• "无废城市"试点将源头减量和规范分类列为核心指标',
])
rect(s, Inches(0.8), Inches(5.25), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(5.35), Inches(11.7), Inches(0.5),
   '行业合规压力显著上升，倒逼各医疗机构加快前端分类管理的规范化进程。', fs=11, c=MID)

# --- S5: 全链路 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '医疗废物处理的全链路', '前端分类 — 最薄弱、最关键的环节')
pn(s, 5)
placeholder(s, Inches(0.8), Inches(1.55), Inches(5.8), Inches(2.6), '【插入图片】医疗废物全链条管理流程图')
acard(s, Inches(7.0), Inches(1.55), Inches(5.5), Inches(2.6), RED)
tb(s, Inches(7.2), Inches(1.65), Inches(5.1), Inches(0.22), '前端分类面临的五大困难', fs=14, c=RED, bold=True)
ml(s, Inches(7.2), Inches(1.95), Inches(5.1), Inches(2.0), [
    '1. 高频操作下的认知疲劳 — 每日数十至数百次重复',
    '2. 分类规则理解门槛 — 五大类别及豁免清单',
    '3. 基层机构管理薄弱 — 超100万家，人员流动大',
    '4. 混装错误难以纠正 — 封口后几乎无法逆转',
    '5. 过程记录与追溯能力缺失 — 无记录手段',
])
# bottom: 安全隐患
acard(s, Inches(0.8), Inches(4.4), Inches(11.7), Inches(1.6), ORANGE)
tb(s, Inches(1.0), Inches(4.5), Inches(11.3), Inches(0.22), '造成的安全隐患 — 职业暴露', fs=14, c=ORANGE, bold=True)
ml(s, Inches(1.0), Inches(4.8), Inches(11.3), Inches(1.0), [
    '• WHO统计：全球每天约300万名卫生工作者因针刺或锐器伤接触血液/体液',
    '• 国内研究：锐器损伤占全部暴露事件 85.95%，护理人员占受伤群体 67.75%',
    '• 三个典型来源：废弃注射器处理不规范 → 安瓿瓶玻璃碎片混入 → 二次分拣（最高频场景）',
    '• 医护人员针刺伤终身患病率超 37% — 引入智能视觉识别系统是系统性降低此风险的有效路径',
])

# --- S6: 桌面系统概述 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '桌面级医疗废物智能识别与自动分拣系统', '面向医疗机构注射/换药场景，"感知—识别—决策—执行"全链路闭环')
pn(s, 6)
placeholder(s, Inches(0.8), Inches(1.55), Inches(5.8), Inches(3.0), '【插入图片】系统实验台全景 / 工作流程图')
acard(s, Inches(7.0), Inches(1.55), Inches(5.5), Inches(1.45), BLUE)
tb(s, Inches(7.2), Inches(1.65), Inches(5.1), Inches(0.2), '服务对象和场景', fs=14, c=BLUE, bold=True)
ml(s, Inches(7.2), Inches(1.9), Inches(5.1), Inches(0.95), [
    '• 核心用户：一线护理人员（注射室/输液室/换药室）',
    '• 次级用户：小微机构操作人员（诊所/口腔/医美）',
    '• 延伸用户：院内后勤人员（收集与转运）',
])
acard(s, Inches(7.0), Inches(3.2), Inches(5.5), Inches(1.35), TEAL)
tb(s, Inches(7.2), Inches(3.3), Inches(5.1), Inches(0.2), '应用价值', fs=14, c=TEAL, bold=True)
ml(s, Inches(7.2), Inches(3.55), Inches(5.1), Inches(0.85), [
    ('安全', 11, RED, True), ' — 阻断二次分拣接触，降低职业暴露；安瓿瓶红色警示，消除玻璃混入隐患',
    ('合规', 11, BLUE, True), ' — 识别结果挂钩《医疗废物分类目录》，自动记录操作日志',
    ('效率', 11, TEAL, True), ' — 零培训门槛，浏览器即用，全程离线，人员流动频繁场景适用',
])

# ============================================================
# 02 系统设计
# ============================================================
section(2, '系统设计', '三进程并行架构 · ZeroMQ解耦通信 · GUI ∥ LeRobot 并行运行')

# --- S8: 总体架构 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '总体架构 — 三进程并行', '相机服务 ZMQ PUB 广播双路图，GUI 与 LeRobot 同时订阅、独立运行、互不阻塞')
pn(s, 8)

# top camera
ct = Inches(1.35); ch = Inches(0.85)
rrect(s, Inches(1.5), ct, Inches(10.3), ch, fill=RGBColor(0xE3,0xF2,0xFD), border=BLUE)
rect(s, Inches(1.5), ct, Inches(10.3), Inches(0.04), fill=BLUE)
tb(s, Inches(1.7), ct+Inches(0.04), Inches(9.8), Inches(0.2), '相机图像发布服务 — multi_camera_server.py', fs=12, c=BLACK, bold=True)
tb(s, Inches(1.7), ct+Inches(0.28), Inches(9.8), Inches(0.5),
   'D405: pyrealsense2 SDK → 640×480@15 RGB8  |  ZED: OpenCV V4L2 → 1344×376@15 YUYV  |  JPEG编码 → ZMQ PUB tcp://*:5555  |  唯一USB硬件独占方',
   fs=9, c=DARK)

# ZMQ fork
rect(s, Inches(6.55), Inches(2.18), Inches(0.012), Inches(0.16), fill=BLUE)
rect(s, Inches(4.8), Inches(2.26), Inches(3.7), Inches(0.012), fill=BLUE)
rect(s, Inches(4.8), Inches(2.26), Inches(0.012), Inches(0.13), fill=BLUE)
rect(s, Inches(8.5), Inches(2.26), Inches(0.012), Inches(0.13), fill=BLUE)
tb(s, Inches(5.5), Inches(2.06), Inches(2.3), Inches(0.18), 'ZMQ PUB → ∥ 并行广播', fs=9, c=BLUE, bold=True, align=PP_ALIGN.CENTER)

# bottom-left GUI
gt = Inches(2.5); gh = Inches(2.4)
rrect(s, Inches(0.8), gt, Inches(5.6), gh, fill=WHITE, border=TEAL)
rect(s, Inches(0.8), gt, Inches(5.6), Inches(0.04), fill=TEAL)
tb(s, Inches(1.0), gt+Inches(0.06), Inches(5.2), Inches(0.2), 'GUI 展示进程 — main.py (FastAPI)', fs=11, c=BLACK, bold=True)
ml(s, Inches(1.0), gt+Inches(0.3), Inches(5.2), Inches(1.95), [
    ('输入', 9, TEAL, True), '  ZMQ SUB ← ZED 全局图像 → BGR 解码', '',
    ('处理', 9, TEAL, True), '  YOLOv11n (best.pt) 实时检测 → PIL+Noto 中文标签渲染',
    '  延迟 5.9ms/帧 → WebSocket 推流至前端', '',
    ('输出', 9, TEAL, True), '  localhost:8000 浏览器 Web UI',
    '  实时画面+检测框 | 20张智能抓图 | 历史回看 | 专家评审',
])

# bottom-right LeRobot
rrect(s, Inches(6.9), gt, Inches(5.6), gh, fill=WHITE, border=ORANGE)
rect(s, Inches(6.9), gt, Inches(5.6), Inches(0.04), fill=ORANGE)
tb(s, Inches(7.1), gt+Inches(0.06), Inches(5.2), Inches(0.2), 'LeRobot 控制进程 — lerobot-record', fs=11, c=BLACK, bold=True)
ml(s, Inches(7.1), gt+Inches(0.3), Inches(5.2), Inches(1.95), [
    ('输入', 9, ORANGE, True), '  ZMQCamera ×2 → ZMQ SUB 双路图 (D405腕部+ZED全局)',
    '  + SO101 编码器回传六轴关节状态', '',
    ('处理', 9, ORANGE, True), '  SmolVLA → 双路图+关节状态 → 端到端推理',
    '  → 动作块(Action Chunk)缓存队列 → 异步执行', '',
    ('输出', 9, ORANGE, True), '  /dev/ttyACM0 → SO101 舵机 → 抓取/移动/投放',
    '  编码器反馈 → 策略网络闭环修正 → 自适应纠偏',
])

# bottom targets
et = Inches(5.15)
rrect(s, Inches(1.5), et, Inches(4.0), Inches(0.65), fill=RGBColor(0xE8,0xF5,0xE9), border=TEAL)
tb(s, Inches(1.7), et+Inches(0.04), Inches(3.6), Inches(0.18), '↳ 浏览器 Web UI (localhost:8000)', fs=10, c=TEAL, bold=True)
tb(s, Inches(1.7), et+Inches(0.24), Inches(3.6), Inches(0.35), '实时画面+检测框+标签 · 自动抓图 · 全程离线运行', fs=9, c=DARK)

rrect(s, Inches(7.5), et, Inches(4.0), Inches(0.65), fill=RGBColor(0xFF,0xF3,0xE0), border=ORANGE)
tb(s, Inches(7.7), et+Inches(0.04), Inches(3.6), Inches(0.18), '↳ SO101 Follower 物理执行', fs=10, c=ORANGE, bold=True)
tb(s, Inches(7.7), et+Inches(0.24), Inches(3.6), Inches(0.35), '6DOF 位置伺服(P=16) → 抓取→移动→投放 → 编码器闭环', fs=9, c=DARK)

rect(s, Inches(0.8), Inches(6.1), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(6.15), Inches(11.7), Inches(0.3),
   '硬件：SO101执行臂(6DOF,STS3215) + SO101主臂(遥操作) + D405(腕部) + ZED双目(全局) + RTX 3050 GPU · 全程离线',
   fs=8, c=LIGHT)

# --- S9: 视觉识别模块实现 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '视觉识别模块实现', '数据集构建 · 模型微调训练 · 性能评估')
pn(s, 9)

# top row: 2 placeholders
placeholder(s, Inches(0.8), Inches(1.5), Inches(3.8), Inches(2.4), '【插入图片】LabelImg 数据标注示例')
placeholder(s, Inches(4.9), Inches(1.5), Inches(3.8), Inches(2.4), '【插入图片】自建数据集统计\n（类别分布 · 位置热力图 · 尺寸分布）')

# right text
acard(s, Inches(9.0), Inches(1.5), Inches(3.5), Inches(2.4), BLUE)
tb(s, Inches(9.2), Inches(1.6), Inches(3.1), Inches(0.2), '数据集构建', fs=13, c=BLUE, bold=True)
ml(s, Inches(9.2), Inches(1.85), Inches(3.1), Inches(1.9), [
    '• 固定摄像头支架俯拍视角',
    '• 三类实物：注射器、安瓿瓶、棉球',
    '• 多维变量：位置随机 + 多朝向',
    '  + 不同光照条件',
    '• LabelImg → YOLO格式标注',
    '• 80% / 20% 训练验证划分',
    '',
    ('标注实例总计：2,626', 11, BLACK, True),
    '  cotton_ball: 1,083',
    '  ampoule: 844',
    '  syringe: 699',
])

# bottom: training
acard(s, Inches(0.8), Inches(4.15), Inches(11.7), Inches(1.6), TEAL)
tb(s, Inches(1.0), Inches(4.25), Inches(11.3), Inches(0.2), 'YOLOv11n 模型微调训练', fs=13, c=TEAL, bold=True)
ml(s, Inches(1.0), Inches(4.5), Inches(11.3), Inches(1.1), [
    '• 以YOLOv11n公开预训练权重为起点，在自建数据集上执行迁移微调，使模型快速适应医疗废物特定场景',
    '• 训练配置：100 epochs / imgsz=640 / batch=16 / AdamW / RTX 3050 GPU / 目标 mAP50 ≥ 90%',
    '• 训练结果：各项Loss稳定下降，mAP50约20 epoch后收敛至高位保持稳定，Precision与Recall曲线同步趋近1.0',
    ('• 验证集性能：mAP@0.5=0.995 | Precision=0.991 | Recall=0.998 | F1 Score=0.99 | 推理延迟 5.9ms | 参数量 2.6M', 11, BLUE, True),
])

# --- S10: 交互展示模块 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '交互展示模块', '基于 FastAPI + WebSocket 的 Web 交互界面 — 所见即所得')
pn(s, 10)
placeholder(s, Inches(0.8), Inches(1.55), Inches(7.5), Inches(3.5), '【插入图片】Web UI 完整界面截图\n（实时推理视窗 · 缩略图列表 · 专家评审打分区域）')
acard(s, Inches(8.8), Inches(1.55), Inches(3.7), Inches(3.5), BLUE)
tb(s, Inches(9.0), Inches(1.65), Inches(3.3), Inches(0.2), '核心功能', fs=13, c=BLUE, bold=True)
ml(s, Inches(9.0), Inches(1.92), Inches(3.3), Inches(2.9), [
    ('实时推理视窗', 11, BLACK, True),
    '  WebSocket视频流推送',
    '  YOLO检测框+中文标签+置信度',
    '  GPU占用率+FPS实时显示',
    '',
    ('自动抓图', 11, BLACK, True),
    '  智能检测目标自动截图',
    '  类别均衡控制，目标20张',
    '  缩略图列表实时展示',
    '',
    ('专家评审模式', 11, BLACK, True),
    '  逐张"正确/错误"判定',
    '  实时累计得分，边框变色标注',
    '  一键导出结构化评分报告',
])
rect(s, Inches(0.8), Inches(5.3), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(5.4), Inches(11.7), Inches(0.5),
   '交互展示模块采用前后端分离架构：FastAPI 后端 + HTML/JS 前端，WebSocket 长连接 + REST API 双通道。浏览器访问即用，全程离线运行。',
   fs=11, c=MID)

# --- S11: 具身智能模块 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '具身智能模块的实现', '主从臂遥操作数据采集 · SmolVLA 策略网络训练')
pn(s, 11)
# left placeholder
placeholder(s, Inches(0.8), Inches(1.55), Inches(5.8), Inches(2.7), '【插入图片】主从臂遥操作演示数据采集实拍')
# right card
acard(s, Inches(7.0), Inches(1.55), Inches(5.5), Inches(2.7), ORANGE)
tb(s, Inches(7.2), Inches(1.65), Inches(5.1), Inches(0.2), '演示数据采集', fs=13, c=ORANGE, bold=True)
ml(s, Inches(7.2), Inches(1.92), Inches(5.1), Inches(2.1), [
    '• 主从臂遥操作：操作者持SO101主臂示范分拣',
    '  执行臂通过串口实时同步复现',
    '• 15fps 同步记录双路摄像头图像 + 六轴关节状态',
    '• 每条轨迹：12秒操作窗口 + 10秒重置间隔',
    '• 多维变量控制：随机位置 + 多朝向 + 不同光照',
    '',
    ('当前已采集约100条演示轨迹，目标200条以上', 11, BLACK, True),
    '  棉球→蓝色小盒：100条',
    '  安瓿瓶→红色小盒：100条',
    '  注射器→黄色小盒：100条',
])
# bottom training
acard(s, Inches(0.8), Inches(4.5), Inches(11.7), Inches(1.45), TEAL)
tb(s, Inches(1.0), Inches(4.6), Inches(11.3), Inches(0.2), 'SmolVLA 策略网络训练', fs=13, c=TEAL, bold=True)
ml(s, Inches(1.0), Inches(4.88), Inches(11.3), Inches(0.9), [
    '• 端到端训练范式：双路摄像头图像 + 执行臂当前关节状态 → 预测连续多步关节角度序列',
    '• 直接在像素空间与关节空间之间建立映射，无需显式的坐标系变换与逆运动学求解',
    '• 以 SmolVLA 社区预训练权重为基础进行迁移微调：5000 steps / lr=2e-5 / batch=8 / 图像分辨率 640×480',
    '• 预训练阶段已在大规模公开机器人操作数据集上建立丰富的物理操作先验知识，针对本任务以较少数据量高效收敛',
])

# --- S12: 实现流程 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '项目具体实现流程', '端到端分拣执行 — 从视觉感知到物理投放的五阶段闭环')
pn(s, 12)
placeholder(s, Inches(0.8), Inches(1.55), Inches(7.5), Inches(3.8), '【插入图片】端到端分拣执行五阶段闭环流程图')
acard(s, Inches(8.8), Inches(1.55), Inches(3.7), Inches(3.8), BLUE)
tb(s, Inches(9.0), Inches(1.65), Inches(3.3), Inches(0.2), '五阶段闭环', fs=13, c=BLUE, bold=True)
ml(s, Inches(9.0), Inches(1.92), Inches(3.3), Inches(3.2), [
    ('阶段一：图像采集', 11, BLACK, True),
    '  相机服务 15fps 采集双路图',
    '  JPEG编码 → ZMQ PUB 广播',
    '',
    ('阶段二：目标检测', 11, BLACK, True),
    '  GUI进程 YOLOv11n 实时推理',
    '  输出类别+置信度+像素坐标',
    '',
    ('阶段三：策略推理', 11, BLACK, True),
    '  双路图+关节状态 → SmolVLA',
    '  → 动作块(Action Chunk)',
    '',
    ('阶段四：关节执行', 11, BLACK, True),
    '  动作块缓存 → 串口逐帧下发',
    '  → Feetech 舵机控制板',
    '',
    ('阶段五：状态反馈', 11, BLACK, True),
    '  编码器回传关节位置+电流',
    '  → 策略网络闭环修正',
])
rect(s, Inches(0.8), Inches(5.6), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(5.7), Inches(11.7), Inches(0.5),
   '全程无需手眼标定 — 策略网络通过大量真实示范轨迹的模仿学习，将感知与控制的全部空间几何关系隐式编码于网络参数中。',
   fs=11, c=MID)

# ============================================================
# 03 技术创新
# ============================================================
section(3, '技术创新', '数据驱动选型 · 端到端具身智能 · 无标定分拣 · 并行解耦架构')

# --- S14: 模型选型 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '数据驱动的模型选型', '8个YOLO变体横向对比 → 自建数据集场景对齐 → mAP@0.5=0.995')
pn(s, 14)

rect(s, Inches(0.8), Inches(1.5), Inches(5.8), Inches(3.0), fill=WHITE, border=BORDER)
tb(s, Inches(1.0), Inches(1.57), Inches(5.2), Inches(0.22), '公开数据集 8模型横向对比 (Roboflow)', fs=13, c=BLACK, bold=True)
rect(s, Inches(1.0), Inches(1.82), Inches(5.4), Inches(0.006), fill=BORDER)

models = [
    ['模型', 'mAP50', 'mAP50-95', '延迟ms', '参数量M'],
    ['YOLOv8n', '0.979', '0.717', '8.1', '3.0'],
    ['YOLOv11n ★', '0.993', '0.737', '9.5', '2.6'],
    ['YOLOv11s', '0.988', '0.728', '13.1', '9.4'],
    ['YOLOv12n', '0.984', '0.719', '13.2', '2.6'],
    ['YOLOv26n', '0.986', '0.737', '12.4', '2.4'],
    ['YOLOv26s', '0.982', '0.739', '14.7', '9.5'],
]
for i, row in enumerate(models):
    y = Inches(1.88 + i * 0.33)
    if i == 0: rect(s, Inches(1.0), y, Inches(5.4), Inches(0.29), fill=LIGHT_BG)
    if i == 2: rect(s, Inches(1.0), y, Inches(5.4), Inches(0.29), fill=HL_BG)
    for j, cell in enumerate(row):
        c = BLACK if i==0 else (BLUE if i==2 else DARK)
        b = i==0 or i==2
        tb(s, Inches(1.05+j*1.08), y+Inches(0.02), Inches(1.02), Inches(0.24), cell, fs=10, c=c, bold=b)

rect(s, Inches(7.0), Inches(1.5), Inches(5.5), Inches(3.0), fill=WHITE, border=BORDER)
rect(s, Inches(7.0), Inches(1.5), Inches(0.04), Inches(3.0), fill=BLUE)
tb(s, Inches(7.2), Inches(1.57), Inches(5.0), Inches(0.22), '自建数据集验证 (YOLOv11n微调)', fs=13, c=BLACK, bold=True)
rect(s, Inches(7.2), Inches(1.82), Inches(5.1), Inches(0.006), fill=BORDER)

metrics = [
    ('mAP@0.5', '0.995', '超越公开基准0.993'), ('Precision', '0.991', '误报率极低'),
    ('Recall', '0.998', '漏检率接近零'), ('F1 Score', '0.99', '精确率与召回率均衡'),
    ('推理延迟(RTX3050)', '5.9ms', '较公开基准提速38%'), ('参数量', '2.6M', '轻量化部署无压力'),
    ('标注实例总数', '2,626', 'cotton_ball:1083 ampoule:844 syringe:699'),
]
for i, (metric, value, note) in enumerate(metrics):
    y = Inches(1.9 + i * 0.33)
    tb(s, Inches(7.3), y, Inches(1.6), Inches(0.24), metric, fs=10, c=DARK)
    tb(s, Inches(9.0), y, Inches(0.9), Inches(0.24), value, fs=11, c=BLUE, bold=True)
    tb(s, Inches(9.9), y, Inches(2.4), Inches(0.24), note, fs=9, c=LIGHT)

rect(s, Inches(0.8), Inches(4.75), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(4.85), Inches(11.7), Inches(0.22), '关键结论', fs=13, c=BLACK, bold=True)
ml(s, Inches(0.8), Inches(5.1), Inches(11.7), Inches(1.15), [
    '• 更大模型不一定更好：s系列参数量是n系列3-4倍，延迟增30%-90%，精度提升仅0.002-0.005',
    '• 场景对齐价值显著：自建数据集 mAP@0.5=0.995 超越公开基准，推理延迟从9.5ms压缩至5.9ms，提速38%',
    '• 训练视角与推理视角严格对齐 → 模型无需额外计算应对分布偏移，既提升精度上限也释放推理效率',
])

# --- S15: SmolVLA ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, 'SmolVLA 端到端具身智能', '"数据驱动"替代"规则驱动"，从像素直接映射到关节空间')
pn(s, 15)

rect(s, Inches(0.8), Inches(1.5), Inches(5.8), Inches(1.7), fill=WHITE, border=BORDER)
rect(s, Inches(0.8), Inches(1.5), Inches(5.8), Inches(0.04), fill=RED)
tb(s, Inches(1.0), Inches(1.57), Inches(5.2), Inches(0.2), '传统方案：割裂流水线', fs=12, c=RED, bold=True)
ml(s, Inches(1.0), Inches(1.85), Inches(5.4), Inches(1.2), [
    '摄像头 → 感知(像素坐标) → 手眼标定矩阵(坐标变换)',
    '→ 运动规划器(逆运动学) → 执行器', '',
    ('✗ 每个模块引入误差，沿链条级联放大', 10, RED),
    ('✗ 手眼标定繁琐，对安装位置高度敏感，轻微位移即需重新标定', 10, RED),
    ('✗ 对非结构化场景废物位姿变化极为脆弱', 10, RED),
])

rect(s, Inches(7.0), Inches(1.5), Inches(5.5), Inches(1.7), fill=WHITE, border=BORDER)
rect(s, Inches(7.0), Inches(1.5), Inches(0.04), Inches(1.7), fill=TEAL)
tb(s, Inches(7.2), Inches(1.57), Inches(5.0), Inches(0.2), '本系统：端到端 VLA', fs=12, c=TEAL, bold=True)
ml(s, Inches(7.2), Inches(1.85), Inches(5.1), Inches(1.2), [
    '双路摄像头图像 + 关节状态 → SmolVLA',
    '→ 连续多步关节角度序列 (动作块)', '',
    ('✓ 感知、规划、控制全部隐式编码于网络参数中', 10, TEAL),
    ('✓ 无需手眼标定，无需逆运动学求解', 10, TEAL),
    ('✓ 对废物位姿变化具备自适应泛化能力', 10, TEAL),
])

rect(s, Inches(0.8), Inches(3.45), Inches(11.7), Inches(2.55), fill=WHITE, border=BORDER)
tb(s, Inches(1.0), Inches(3.53), Inches(11.3), Inches(0.2), 'SmolVLA 模型架构（HuggingFace 2025）', fs=13, c=BLACK, bold=True)
cols = [
    (BLUE, 'VLM 视觉语言主干', ['SigLIP → 多路RGB特征提取', 'Pixel Shuffle → 每帧仅64个Token', '关节状态 → 线性投影 → 状态Token', '视觉+状态+语言Token → SmolLM2', '仅用前L/2层，LLM计算量削减50%']),
    (TEAL, '动作专家网络', ['接收VLM融合特征表示', 'Cross-Attention → 语义对齐', 'Causal Self-Attention → 时序连贯', 'Flow Matching → 预测动作块', '训练更稳定，推理步数更少']),
    (ORANGE, '异步推理栈', ['感知推理线程 → 动作块队列', '执行线程 → 高频取出下发', '两线程异步并行互不等待', '解耦大模型延迟vs高频控制', '保证动作输出连续流畅']),
]
for i, (c, title, lines) in enumerate(cols):
    left = Inches(1.0 + i * 3.95)
    tb(s, left, Inches(3.85), Inches(3.6), Inches(0.2), title, fs=11, c=c, bold=True)
    ml(s, left, Inches(4.1), Inches(3.6), Inches(1.8), [f'• {l}' for l in lines])

# --- S16: 双摄像头协同 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '双摄像头协同的具身感知', '"全局定位 + 局部操控" — ZED 固定俯视 + D405 腕部随动')
pn(s, 16)
placeholder(s, Inches(0.8), Inches(1.55), Inches(6.0), Inches(3.5), '【插入图片】双摄像头协同感知示意图\n（ZED 全局视角 + D405 腕部视角）')
acard(s, Inches(7.2), Inches(1.55), Inches(5.3), Inches(1.6), BLUE)
tb(s, Inches(7.4), Inches(1.65), Inches(4.9), Inches(0.2), 'ZED 摄像头（眼在手外）', fs=13, c=BLUE, bold=True)
ml(s, Inches(7.4), Inches(1.92), Inches(4.9), Inches(1.1), [
    '• 固定于工作台支架上方，稳定全局俯视图',
    '• 覆盖整个操作区域，为 SmolVLA 提供废物全局位置',
    '• 作为 YOLOv11n 目标检测的主输入源',
    '• 提供稳定的世界坐标系参考',
])
acard(s, Inches(7.2), Inches(3.35), Inches(5.3), Inches(1.7), TEAL)
tb(s, Inches(7.4), Inches(3.45), Inches(4.9), Inches(0.2), 'RealSense D405（眼在手上）', fs=13, c=TEAL, bold=True)
ml(s, Inches(7.4), Inches(3.72), Inches(4.9), Inches(1.2), [
    '• 固定于 SO101 机械臂末端，随夹爪同步移动',
    '• 提供 5-10cm 近距离高分辨率细节视角',
    '• 精确感知废物局部形态、材质与位姿',
    '• 眼在手上天然规避固定视角自遮挡问题',
])
rect(s, Inches(0.8), Inches(5.3), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(5.4), Inches(11.7), Inches(0.55),
   '两路图像流经相机图像发布服务以 ZeroMQ Pub-Sub 模式广播，视觉推理进程与控制执行进程并行订阅，各自以最优频率独立处理，实现感知资源高效复用与进程间彻底解耦。',
   fs=11, c=MID)

# --- S17: 三大设计决策 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '三大关键设计决策', '从架构层面解决问题，而非表面优化')
pn(s, 17)

decisions = [
    (BLUE, '"数据驱动" 替代 "规则驱动"',
     '手眼标定繁琐、对位置敏感 → SmolVLA端到端学习：演示数据→模仿学习→图像直出关节序列，几何关系隐式编码于参数，无需标定'),
    (TEAL, '"并行解耦" 替代 "串行流水线"',
     '感知→规划→执行顺序等待、延迟累积 → 相机ZMQ PUB广播双路图，GUI检测 ∥ LeRobot控制同时订阅、独立运行、互不阻塞'),
    (ORANGE, '"双摄协同" 覆盖全局+局部',
     '单目全局/局部二选一 → ZED固定俯视(全局+YOLO) + D405腕部随动(5-10cm精细感知+天然规避自遮挡)，宏观到微观完整覆盖'),
]
for i, (color, title, desc) in enumerate(decisions):
    y = Inches(1.65 + i * 1.7)
    acard(s, Inches(0.8), y, Inches(11.7), Inches(1.5), color)
    tb(s, Inches(1.1), y+Inches(0.1), Inches(11.2), Inches(0.24), title, fs=15, c=BLACK, bold=True)
    tb(s, Inches(1.1), y+Inches(0.5), Inches(1.3), Inches(0.2), '传统痛点', fs=10, c=RED, bold=True)
    tb(s, Inches(1.1), y+Inches(0.75), Inches(1.3), Inches(0.2), '系统方案', fs=10, c=color, bold=True)
    tb(s, Inches(2.5), y+Inches(0.5), Inches(9.7), Inches(0.2),
       '手眼标定繁琐、对安装位置高度敏感、轻微位移需重新标定' if i==0
       else '感知→规划→执行顺序等待，大模型推理延迟严重拖慢控制频率' if i==1
       else '单摄像头全局/局部二选一：固定视角分辨率不足，腕部视角无法覆盖全局', fs=10, c=DARK)
    tb(s, Inches(2.5), y+Inches(0.75), Inches(9.7), Inches(0.55), desc, fs=10, c=BLACK)

# ============================================================
# 04 结果展示
# ============================================================
section(4, '结果展示', '视觉识别模型训练 · 性能评估 · 检测效果 · 硬件部署 · 分拣结果')

# --- S19: 视觉识别结果 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '视觉识别模块 — 训练与评估结果', '训练曲线 + PR曲线 — 接近理论极限的检测性能')
pn(s, 19)
placeholder(s, Inches(0.5), Inches(1.6), Inches(6.2), Inches(2.65), '【插入图片】YOLOv11n 训练过程 Loss / Precision / Recall / mAP50 收敛曲线')
placeholder(s, Inches(7.1), Inches(1.6), Inches(5.8), Inches(2.65), '【插入图片】验证集 精确率-召回率曲线（三类 mAP@0.5=0.995）')
acard(s, Inches(0.5), Inches(4.5), Inches(12.4), Inches(1.25), BLUE)
tb(s, Inches(0.7), Inches(4.6), Inches(11.8), Inches(0.2), '训练结果分析', fs=13, c=BLUE, bold=True)
ml(s, Inches(0.7), Inches(4.85), Inches(11.8), Inches(0.75), [
    '• 100 epochs 充分收敛，各项Loss稳定下降，mAP50约20 epoch后收敛至高位 | Precision与Recall曲线同步趋近1.0',
    '• PR曲线三类废物高度重合，召回率达1.0前精确率保持1.0，mAP@0.5=0.995接近理论上限 | 模型在验证集上几乎不存在漏检与误报',
])

# --- S20: 具身分拣结果 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '具身分拣模块 — 测试结果', '分拣成功率 + 泛化能力测试 + 三色容器归位验证')
pn(s, 20)
placeholder(s, Inches(0.5), Inches(1.6), Inches(6.2), Inches(2.65), '【插入图片】机械臂分拣动作关键帧序列\n（识别定位→接近目标→夹取废物→投入对应小盒）')
placeholder(s, Inches(7.1), Inches(1.6), Inches(5.8), Inches(2.65), '【插入图片】分拣任务完成结果\n（三类废物正确归入对应颜色容器）')
acard(s, Inches(0.5), Inches(4.5), Inches(12.4), Inches(1.5), ORANGE)
tb(s, Inches(0.7), Inches(4.6), Inches(11.8), Inches(0.2), '分拣测试结果汇总', fs=13, c=ORANGE, bold=True)
ml(s, Inches(0.7), Inches(4.88), Inches(5.5), Inches(1.0), [
    ('分拣成功率（固定位置，20次/类）', 10, BLACK, True),
    '  棉球 → 蓝色小盒：90% (18/20)', '  安瓿瓶 → 红色小盒：75% (15/20)',
    '  注射器 → 黄色小盒：85% (17/20)', '  综合成功率：83.33% (50/60)',
])
ml(s, Inches(6.5), Inches(4.88), Inches(5.5), Inches(1.0), [
    ('泛化能力测试', 10, BLACK, True),
    '  位置泛化（9个不同位置）：75%', '  朝向泛化（4种不同朝向）：43%',
    '  综合泛化（随机位置+朝向）：61%',
    '  朝向泛化为后续数据扩充重点方向',
])

# --- S21: GUI界面展示 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, 'GUI 界面展示 — 抓图和专家评审', '智能自动抓图 · 类别均衡控制 · 专家逐张评审 · 评分报告导出')
pn(s, 21)
placeholder(s, Inches(0.5), Inches(1.6), Inches(6.2), Inches(2.65), '【插入图片】Web UI 自动抓图界面\n（实时推理视窗 + 20张缩略图列表）')
placeholder(s, Inches(7.1), Inches(1.6), Inches(5.8), Inches(2.65), '【插入图片】专家评审模式界面\n（截图放大查看 + 正确/错误判定 + 得分实时累计）')
acard(s, Inches(0.5), Inches(4.5), Inches(5.8), Inches(1.35), TEAL)
tb(s, Inches(0.7), Inches(4.6), Inches(5.4), Inches(0.2), '自动抓图功能', fs=13, c=TEAL, bold=True)
ml(s, Inches(0.7), Inches(4.85), Inches(5.4), Inches(0.85), [
    '• 检测到目标且置信度超阈值时自动截图',
    '• 智能监控类别分布，优先补充少数类',
    '• 确保20张截图均衡覆盖全部三类废物',
    '• 目标完成：20张 | 重复率极低',
])
acard(s, Inches(7.1), Inches(4.5), Inches(5.8), Inches(1.35), BLUE)
tb(s, Inches(7.3), Inches(4.6), Inches(5.4), Inches(0.2), '专家评审功能', fs=13, c=BLUE, bold=True)
ml(s, Inches(7.3), Inches(4.85), Inches(5.4), Inches(0.85), [
    '• 点击缩略图放大查看完整检测细节',
    '• "正确/错误"判定 → 边框即时变色标注',
    '• 实时计分：每张1.75分，满分35分',
    '• 一键导出：总分+逐张结果+推理用时',
])

# --- S22: 性能指标汇总 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '系统性能指标汇总')
pn(s, 22)

rect(s, Inches(0.8), Inches(1.5), Inches(11.7), Inches(0.38), fill=LIGHT_BG)
phs = ['模块', '核心指标', '测试结果', '目标值', '状态']
pw = [Inches(2.2), Inches(3.5), Inches(3.0), Inches(2.0), Inches(1.0)]
px = [Inches(0.8)]
for w in pw[:-1]: px.append(px[-1] + w)
for j, (hd, cx) in enumerate(zip(phs, px)):
    tb(s, cx+Inches(0.05), Inches(1.54), pw[j]-Inches(0.1), Inches(0.26), hd, fs=11, c=BLACK, bold=True)

prows = [
    ('视觉识别', 'mAP@0.5 (验证集)', '0.995', '≥ 0.90', '✓'),
    ('视觉识别', '三类识别率', '均达 1.00', '≥ 0.90', '✓'),
    ('视觉识别', '推理延迟 (RTX 3050)', '5.9ms', '≤ 50ms', '✓'),
    ('具身分拣', '综合分拣成功率', '83.33%', '≥ 80%', '✓'),
    ('具身分拣', '位置泛化成功率 (9位置)', '75%', '≥ 70%', '✓'),
    ('具身分拣', '朝向泛化成功率 (4朝向)', '43%', '—', '—'),
    ('交互展示', '自动抓图完成率', '20/20', '20/20', '✓'),
    ('交互展示', '评审计分准确率', '100%', '100%', '✓'),
    ('系统整体', '全流程断网运行', '全功能正常', '全功能正常', '✓'),
]
for i, row in enumerate(prows):
    y = Inches(1.95 + i * 0.33)
    if i % 2 == 0: rect(s, Inches(0.8), y, Inches(11.7), Inches(0.31), fill=LIGHT_BG)
    for j, (cell, cx) in enumerate(zip(row, px)):
        c = GREEN if cell=='✓' else (BLACK if j==0 else DARK); b = j==0
        tb(s, cx+Inches(0.05), y+Inches(0.03), pw[j]-Inches(0.1), Inches(0.24), cell, fs=10, c=c, bold=b)

rect(s, Inches(0.8), Inches(5.25), Inches(11.7), Inches(0.006), fill=BORDER)
ml(s, Inches(0.8), Inches(5.35), Inches(11.7), Inches(1.0), [
    ('测试环境：RTX 3050 GPU / Python 3.10 / PyTorch cu121 / Ultralytics YOLOv11 / LeRobot + SmolVLA / pyrealsense2 + OpenCV V4L2', 10, MID),
    '',
    ('关键发现：', 10, BLACK, True),
    '视觉识别模块以 mAP@0.5=0.995、三类识别率1.00表现最优 | 分拣综合成功率83.33%达预期 | 朝向泛化(43%)为后续数据扩充重点',
    '全程断网运行验证通过，所有功能均可离线正常运行，无外部网络依赖，满足比赛现场及基层医疗场景的部署要求。',
])

# ============================================================
# 05 总结展望
# ============================================================
section(5, '总结展望', '安全 · 合规 · 效率  |  横向扩展品类 · 纵向无人化升级')

# --- S24: 核心价值 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '核心价值与作品特色', '安全 · 合规 · 效率 — 推动医疗废物前端分类规范化')
pn(s, 24)

vals = [
    (RED, '安全价值', '阻断二次分拣接触\n显著降低职业暴露风险\n安瓿瓶红色警示\n消除玻璃碎片混入隐患'),
    (BLUE, '合规价值', '识别结果直接挂钩法规\n输出2021版分类目录类别\n自动记录操作时间与结果\n提供可查询的分类日志'),
    (TEAL, '效率价值', '零培训门槛\n无需专业背景即可操作\n浏览器访问即用\n人员流动频繁场景适用'),
]
for i, (color, title, desc) in enumerate(vals):
    left = Inches(0.8 + i * 4.1)
    acard(s, left, Inches(1.5), Inches(3.8), Inches(2.1), color)
    tb(s, left+Inches(0.2), Inches(1.62), Inches(3.4), Inches(0.26), title, fs=17, c=color, bold=True)
    ml(s, left+Inches(0.2), Inches(1.95), Inches(3.4), Inches(1.45), desc.split('\n'))

rect(s, Inches(0.8), Inches(3.85), Inches(11.7), Inches(0.006), fill=BORDER)
tb(s, Inches(0.8), Inches(3.95), Inches(11.7), Inches(0.2), '五大创新点', fs=13, c=BLACK, bold=True)

invs = [
    (BLUE, '1. 场景定位精准', '以医疗废物前端分类为切入点，精准定位分类错误、职业暴露、追溯缺失三大核心痛点'),
    (TEAL, '2. 系统性模型选型', '8个YOLO变体横向对比，数据驱动决策，YOLOv11n综合最优（mAP=0.993, 2.6M, 9.5ms）'),
    (ORANGE, '3. 端到端无标定分拣', 'SmolVLA直接从图像+关节状态映射至动作序列，无需手眼标定；双摄协同覆盖全局+局部'),
    (RED, '4. 三进程并行解耦', 'ZMQ PUB广播 → GUI ∥ LeRobot并行订阅，独立运行互不阻塞，全链路离线部署'),
    (BLUE, '5. 合规输出+评审闭环', '识别结果与《医疗废物分类目录》挂钩，专家逐张评审、实时计分、一键导出报告'),
]
for i, (color, title, desc) in enumerate(invs):
    y = Inches(4.2 + i * 0.46)
    tb(s, Inches(1.0), y, Inches(2.0), Inches(0.2), title, fs=11, c=color, bold=True)
    tb(s, Inches(3.1), y, Inches(9.3), Inches(0.2), desc, fs=10, c=DARK)

# --- S25: 展望 ---
s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
stitle(s, '展望 — 横向扩展与纵向升级')
pn(s, 25)

acard(s, Inches(0.8), Inches(1.5), Inches(5.8), Inches(2.05), BLUE)
tb(s, Inches(1.0), Inches(1.6), Inches(5.2), Inches(0.2), '横向扩展：品类延伸', fs=15, c=BLACK, bold=True)
ml(s, Inches(1.0), Inches(1.9), Inches(5.2), Inches(1.45), [
    ('当前', 11, BLUE, True), '  3类废物（棉球、安瓿瓶、注射器）→ 注射/换药场景', '',
    ('扩展路径', 11, BLUE, True),
    '  • 手套、输液袋、针头帽、纱布等更多品类', '  • 覆盖手术室、检验科、口腔科等更多场景',
    '  • 从单一节点延伸至全院各产废节点', '  • 持续扩充自建数据集，提升跨品类泛化',
])

acard(s, Inches(7.0), Inches(1.5), Inches(5.5), Inches(2.05), TEAL)
tb(s, Inches(7.2), Inches(1.6), Inches(5.0), Inches(0.2), '纵向升级：能力跃迁', fs=15, c=BLACK, bold=True)
ml(s, Inches(7.2), Inches(1.9), Inches(5.0), Inches(1.45), [
    ('当前', 11, TEAL, True), '  「识别+提示」辅助模式', '',
    ('升级路径', 11, TEAL, True),
    '  • 「识别+自动投放」无人化前端分类闭环', '  • 演示轨迹100条 → 200条以上',
    '  • 策略网络稳定性与泛化能力持续提升', '  • 彻底解除人工接触，职业暴露趋近零',
])

acard(s, Inches(0.8), Inches(3.8), Inches(11.7), Inches(2.05), ORANGE)
tb(s, Inches(1.0), Inches(3.9), Inches(11.3), Inches(0.2), '技术范式与行业影响', fs=15, c=BLACK, bold=True)
ml(s, Inches(1.0), Inches(4.18), Inches(11.3), Inches(1.45), [
    ('本系统构建的「低成本、可离线、易部署」技术范式，为基层医疗废物管理智能化升级提供了可复制的解决方案。', 12, BLACK, True),
    '',
    '  • 技术路径：以"源头分类"替代"末端治理"，契合国家医疗废物管理政策转型方向',
    '  • 推广价值：全国超100万家基层医疗机构（诊所、卫生室、口腔门诊、医美机构），智能化改造需求巨大',
    '  • 生态延伸：识别数据可与医院HIS/LIS系统对接，实现全链条数字化管理与责任追溯',
    '  • 产业前景：消费级硬件即可部署，商业模式灵活（单机版/网络版/SaaS订阅）',
])

# ============================================================
# CLOSING (26)
# ============================================================
s = prs.slides.add_slide(prs.slide_layouts[6])
bg(s)
rect(s, Inches(0), Inches(0), Inches(13.333), Inches(0.06), fill=BLUE)
tb(s, Inches(1.5), Inches(2.0), Inches(10.3), Inches(1.0), '感谢观看', fs=48, c=BLACK, bold=True, align=PP_ALIGN.CENTER)
tb(s, Inches(1.5), Inches(3.2), Inches(10.3), Inches(0.5), '医疗废物智能识别与自动分拣系统', fs=20, c=MID, align=PP_ALIGN.CENTER)
rect(s, Inches(5.5), Inches(3.9), Inches(2.3), Inches(0.025), fill=BLUE)
ml(s, Inches(2.0), Inches(4.3), Inches(9.3), Inches(1.5), [
    ('核心能力：感知 — 识别 — 决策 — 执行 全链路闭环', 15, DARK),
    ('技术栈：YOLOv11n (mAP@0.5=0.995) + SmolVLA 端到端策略 + ZeroMQ ∥ 三进程并行架构', 15, DARK),
    ('部署特点：低成本 · 完全离线 · 浏览器即用 · 零培训门槛', 15, DARK),
])

out = '/disk2/lerobot/doc/医疗废物智能分拣系统_演示PPT.pptx'
prs.save(out)
print(f"Saved: {out}")
print(f"Slides: {len(prs.slides)}")

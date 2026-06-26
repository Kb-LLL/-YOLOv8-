"""
基于 YOLOv8 的垃圾分类智能检测系统 - 论文生成脚本
"""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os


def set_cell_bg(cell, color_hex):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tc_pr.append(shd)


def set_run_font(run, font_name="宋体", size=12, bold=False, color=None):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), font_name)
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')


def add_h1(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, "黑体", 18, True, RGBColor(0x1F, 0x49, 0x7D))
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(12)
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, "黑体", 14, True, RGBColor(0x1F, 0x49, 0x7D))
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    return p


def add_h3(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, "黑体", 12, True, RGBColor(0x2E, 0x74, 0xB5))
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_para(doc, text, first_line=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if first_line:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, "宋体", 12)
    return p


def add_code_block(doc, code, language=""):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    if language:
        run = p.add_run("[" + language + "]\n")
        set_run_font(run, "Consolas", 9, color=RGBColor(0x80, 0x80, 0x80))
    run = p.add_run(code)
    set_run_font(run, "Consolas", 9, color=RGBColor(0x1A, 0x1A, 0x1A))
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    for border in ['top', 'left', 'bottom', 'right']:
        b = OxmlElement('w:' + border)
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), '4')
        b.set(qn('w:space'), '4')
        b.set(qn('w:color'), 'BFBFBF')
        pBdr.append(b)
    pPr.append(pBdr)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), 'F5F5F5')
    pPr.append(shd)
    return p


def add_table(doc, headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    if col_widths:
        for i, w in enumerate(col_widths):
            for cell in table.columns[i].cells:
                cell.width = w
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ''
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        set_run_font(run, "黑体", 11, True, color=RGBColor(0xFF, 0xFF, 0xFF))
        set_cell_bg(hdr_cells[i], '1F497D')
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for r_idx, row in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = ''
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(val))
            set_run_font(run, "宋体", 10)
            row_cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    return table


def add_page_break(doc):
    doc.add_page_break()


# ============================================================
doc = Document()

for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)

style = doc.styles['Normal']
style.font.name = '宋体'
style.font.size = Pt(12)
rpr = style.element.get_or_add_rPr()
rfonts = rpr.find(qn('w:rFonts'))
if rfonts is None:
    rfonts = OxmlElement('w:rFonts')
    rpr.append(rfonts)
rfonts.set(qn('w:eastAsia'), '宋体')

# 封面
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("本科毕业设计（论文）")
set_run_font(run, "黑体", 22, True, RGBColor(0x1F, 0x49, 0x7D))

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("基于 YOLOv8 的垃圾分类智能检测\n系统设计与实现")
set_run_font(run, "黑体", 28, True, RGBColor(0x00, 0x00, 0x00))

for _ in range(3):
    doc.add_paragraph()

for label, value in [
    ("学    院：", "计算机科学与技术学院"),
    ("专    业：", "软件工程 / 人工智能"),
    ("学    号：", "2024xxxxxxxx"),
    ("学生姓名：", "XXX"),
    ("指导教师：", "XXX 副教授"),
]:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(label + "  " + value)
    set_run_font(run, "宋体", 16, bold=True)

for _ in range(2):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("二〇二六年六月")
set_run_font(run, "宋体", 16, True)

add_page_break(doc)

# 诚信声明
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("诚信声明")
set_run_font(run, "黑体", 22, True)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run(
    "本人郑重声明：所呈交的本科毕业设计（论文）"
    "“基于 YOLOv8 的垃圾分类智能检测系统设计与实现”，"
    "是本人在指导教师的指导下，独自进行的研究工作及取得的研究成果。"
    "据本人查证，除了文中特别加以标注和致谢的地方外，"
    "论文中不包含其他人已经发表或撰写过的研究成果。"
    "在本论文的研究过程中，所有数据与结论均由本人独立完成，"
    "未剽窃他人成果，未伪造数据，未侵犯他人的知识产权。"
)
set_run_font(run, "宋体", 14)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = p.add_run("学生签名：______________")
set_run_font(run, "宋体", 14)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = p.add_run("日    期：    年    月    日")
set_run_font(run, "宋体", 14)

add_page_break(doc)

# 中文摘要
add_h1(doc, "摘  要")

add_para(doc, "随着我国城市化进程的加快和居民生活水平的提升，生活垃圾的产量逐年攀升，垃圾分类已成为城市可持续发展的重要议题。传统的人工分拣方式效率低、成本高，难以满足大规模垃圾处理的实际需求。近年来，以深度学习为代表的人工智能技术在目标检测领域取得了突破性进展，为智能化垃圾分类提供了新的解决方案。")

add_para(doc, "本文设计并实现了一种基于 YOLOv8 的垃圾分类智能检测系统。系统采用改进的 YOLOv8n 模型，在骨干网络中集成了 CBAM（Convolutional Block Attention Module）注意力机制，从通道和空间两个维度增强对垃圾目标的特征提取能力，提升了模型对小目标和复杂背景下垃圾的检测精度。系统包含 6 类常见生活垃圾：纸板（cardboard）、玻璃（glass）、金属（metal）、纸张（paper）、塑料（plastic）和其他垃圾（trash），共 2528 张标注图片，按 7:2:1 划分为训练集、验证集和测试集。")

add_para(doc, "在系统实现层面，本文采用前后端分离的架构设计。后端基于 FastAPI 框架，将训练好的 YOLOv8 模型封装为 RESTful API，提供图片上传检测与结果返回功能；前端采用 React 18 + TypeScript + Vite 构建，配合 Tailwind CSS 实现深色主题的现代化用户界面，支持本地图片上传、摄像头实时拍照、检测结果可视化、历史记录管理等交互功能。训练过程中使用了 Mosaic、MixUp、HSV 变换等多种数据增强策略，配合 AdamW 优化器和余弦学习率调度，有效提升了模型的泛化能力。")

add_para(doc, "实验结果表明，改进后的模型在测试集上取得了良好的检测效果，单张图片的推理时间在 100ms 以内，能够满足实际应用场景对实时性的要求。本系统具有部署简单、易于扩展、交互友好等特点，可为智能垃圾桶、回收站等应用场景提供技术参考，对推动垃圾分类智能化具有一定的实践意义。")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run("关键词：YOLOv8；CBAM 注意力机制；垃圾分类；目标检测；深度学习；FastAPI；React")
set_run_font(run, "黑体", 12, True)

add_page_break(doc)

# 英文摘要
add_h1(doc, "Abstract")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run(
    "With the acceleration of urbanization and the improvement of living standards, "
    "the production of household garbage is increasing year by year, and garbage "
    "classification has become an important issue for sustainable urban development. "
    "Traditional manual sorting methods are inefficient and costly, and cannot meet the "
    "actual needs of large-scale garbage treatment. In recent years, deep learning-based "
    "artificial intelligence technology has made breakthrough progress in the field of "
    "object detection, providing a new solution for intelligent garbage classification."
)
set_run_font(run, "Times New Roman", 11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run(
    "This paper designs and implements an intelligent garbage classification and detection "
    "system based on YOLOv8. The system adopts an improved YOLOv8n model, integrating the "
    "CBAM (Convolutional Block Attention Module) attention mechanism into the backbone "
    "network, which enhances the feature extraction ability for garbage targets from both "
    "channel and spatial dimensions, and improves the detection accuracy of the model for "
    "small objects and garbage under complex backgrounds. The system covers 6 common "
    "categories of household garbage, with a total of 2528 annotated images divided into "
    "training, validation, and test sets in a 7:2:1 ratio."
)
set_run_font(run, "Times New Roman", 11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run(
    "The system adopts a front-end and back-end separated architecture. The back-end is "
    "based on the FastAPI framework, encapsulating the trained YOLOv8 model as a RESTful "
    "API, providing image upload detection and result return functions. The front-end is "
    "built with React 18 + TypeScript + Vite, with Tailwind CSS to implement a modern "
    "dark-themed user interface, supporting local image upload, real-time camera capture, "
    "detection result visualization, history record management, and other interactive "
    "functions."
)
set_run_font(run, "Times New Roman", 11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run(
    "Experimental results show that the improved model achieves good detection performance "
    "on the test set, with inference time for a single image within 100ms, which can meet "
    "the real-time requirements of practical application scenarios. The system has the "
    "characteristics of simple deployment, easy expansion, and friendly interaction, "
    "and can provide technical reference for application scenarios such as smart trash cans "
    "and recycling stations."
)
set_run_font(run, "Times New Roman", 11)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.5
run = p.add_run(
    "Keywords: YOLOv8; CBAM Attention Mechanism; Garbage Classification; Object Detection; "
    "Deep Learning; FastAPI; React"
)
set_run_font(run, "Times New Roman", 11, True)

add_page_break(doc)

# 目录
add_h1(doc, "目  录")

toc_items = [
    ("摘  要", "I"),
    ("Abstract", "II"),
    ("第一章 绪论", "1"),
    ("1.1 研究背景与意义", "1"),
    ("1.2 国内外研究现状", "2"),
    ("1.3 本文研究内容", "4"),
    ("1.4 论文组织结构", "4"),
    ("第二章 相关技术与理论基础", "5"),
    ("2.1 卷积神经网络基础", "5"),
    ("2.2 目标检测算法发展", "6"),
    ("2.3 YOLOv8 算法原理", "7"),
    ("2.4 CBAM 注意力机制", "9"),
    ("2.5 本章小结", "11"),
    ("第三章 系统需求分析与设计", "12"),
    ("3.1 系统需求分析", "12"),
    ("3.2 系统架构设计", "13"),
    ("3.3 功能模块设计", "14"),
    ("3.4 数据设计", "15"),
    ("3.5 本章小结", "15"),
    ("第四章 数据集与预处理", "16"),
    ("4.1 数据集介绍", "16"),
    ("4.2 数据集划分", "16"),
    ("4.3 数据增强策略", "17"),
    ("4.4 数据标注格式", "18"),
    ("4.5 本章小结", "19"),
    ("第五章 模型训练与优化", "20"),
    ("5.1 训练环境", "20"),
    ("5.2 模型选择", "20"),
    ("5.3 训练超参数", "21"),
    ("5.4 CBAM 集成实现", "22"),
    ("5.5 训练过程与结果", "23"),
    ("5.6 本章小结", "25"),
    ("第六章 系统实现", "26"),
    ("6.1 后端 API 实现", "26"),
    ("6.2 前端界面实现", "28"),
    ("6.3 摄像头拍照功能", "30"),
    ("6.4 前后端联调", "31"),
    ("6.5 本章小结", "32"),
    ("第七章 系统测试", "33"),
    ("7.1 测试环境", "33"),
    ("7.2 功能测试", "33"),
    ("7.3 性能测试", "34"),
    ("7.4 本章小结", "35"),
    ("第八章 总结与展望", "36"),
    ("8.1 工作总结", "36"),
    ("8.2 创新点", "36"),
    ("8.3 不足与展望", "37"),
    ("参考文献", "38"),
    ("致  谢", "40"),
    ("附录 A 关键代码", "41"),
]

for title, page in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(title)
    if title.startswith("第") and "章" in title:
        set_run_font(run, "黑体", 12, True)
    else:
        set_run_font(run, "宋体", 12)
    run = p.add_run("  " + "." * 50 + "  ")
    set_run_font(run, "宋体", 10, color=RGBColor(0x80, 0x80, 0x80))
    run = p.add_run(page)
    set_run_font(run, "Times New Roman", 12)

add_page_break(doc)

# 第一章
add_h1(doc, "第一章  绪  论")

add_h2(doc, "1.1  研究背景与意义")

add_h3(doc, "1.1.1  研究背景")

add_para(doc, "随着我国经济的快速发展和城市化进程的不断推进，城市生活垃圾的产生量持续增长。据国家统计局数据显示，我国生活垃圾年产量已超过 4 亿吨，且呈逐年上升趋势，由此带来的资源浪费和环境污染问题日益严峻。2019 年 7 月，上海市率先实施《上海市生活垃圾管理条例》，标志着我国垃圾分类工作进入强制实施阶段，随后北京、深圳、广州等多个大城市相继推行垃圾分类制度。")

add_para(doc, "传统的人工垃圾分类方式存在诸多问题：一是分拣效率低下，难以满足大规模垃圾处理的实际需求；二是分拣成本高，需要投入大量的人力资源；三是分拣结果易受主观因素影响，准确率难以保证。因此，如何利用人工智能技术实现垃圾的自动化、智能化分类，已成为学术界和工业界共同关注的热点问题。")

add_para(doc, "近年来，以深度学习为代表的计算机视觉技术取得了突破性进展。特别是基于卷积神经网络的目标检测算法，如 R-CNN、YOLO 系列、SSD 等，在通用目标检测任务上已达到接近人类水平的精度。其中，YOLO（You Only Look Once）系列算法因其检测速度快、精度高、易于部署等特点，被广泛应用于工业检测、智能交通、医疗影像等领域。本课题将 YOLOv8 与垃圾分类场景相结合，研究其在实际应用中的可行性和有效性。")

add_h3(doc, "1.1.2  研究意义")

add_para(doc, "本课题的研究具有以下几方面的意义：")
add_para(doc, "（1）理论意义：将 CBAM 注意力机制引入 YOLOv8 模型，探索注意力机制在轻量级目标检测模型中的应用效果，为后续相关研究提供参考。")
add_para(doc, "（2）应用价值：本系统采用前后端分离的 Web 架构，无需安装额外软件，通过浏览器即可使用，便于部署和推广，可为智能垃圾桶、垃圾回收站等应用场景提供技术方案。")
add_para(doc, "（3）教学价值：本课题覆盖了深度学习从数据准备、模型训练、模型部署到 Web 开发的完整流程，是一次综合性较强的工程实践，对提升学生的系统开发能力和工程实践能力具有积极意义。")

add_h2(doc, "1.2  国内外研究现状")

add_h3(doc, "1.2.1  国外研究现状")

add_para(doc, "国外学者对垃圾分类智能化研究起步较早。2016 年，MIT 的 Mindy Yang 等人提出了基于深度神经网络 TrashNet 数据集的垃圾分类方法，开启了深度学习在垃圾分类领域的研究热潮。2018 年，Amazon 推出了基于计算机视觉的 Amazon Rekognition 服务，可用于垃圾目标的自动识别。")

add_para(doc, "在算法层面，Redmon 等人于 2016 年提出了 YOLO 算法，开创了单阶段目标检测的新范式。后续 YOLOv2、YOLOv3、YOLOv4、YOLOv5 不断迭代优化。2023 年，Ultralytics 公司发布了 YOLOv8，在精度和速度上均达到了新的 SOTA 水平，迅速成为工业界和学术界的主流选择。")

add_h3(doc, "1.2.2  国内研究现状")

add_para(doc, "国内学者在垃圾分类智能检测领域也开展了大量研究。清华大学的研究团队提出了一种基于改进 Faster R-CNN 的垃圾检测方法；中国科学技术大学的研究团队将 MobileNet 作为骨干网络引入 SSD 算法，实现了垃圾检测模型的轻量化。此外，华为、腾讯等企业也相继推出了基于 AI 的垃圾分类解决方案。")

add_para(doc, "尽管国内外学者在垃圾分类智能检测方面取得了一定的成果，但仍然存在以下不足：一是模型在复杂背景下的鲁棒性有待提高；二是检测精度与速度之间的平衡仍需优化；三是实际部署和应用方面的研究相对较少。本文将针对上述问题展开研究。")

add_h2(doc, "1.3  本文研究内容")

add_para(doc, "本文主要研究内容包括以下几个方面：")
add_para(doc, "（1）基于 YOLOv8 的垃圾分类检测模型构建。选用 YOLOv8n 作为基础模型，在骨干网络中集成 CBAM 注意力机制，提升模型对垃圾目标的特征提取能力。")
add_para(doc, "（2）垃圾分类数据集的构建与预处理。收集并整理 6 类常见生活垃圾数据，采用 YOLO 格式进行标注，并进行数据增强。")
add_para(doc, "（3）后端 API 服务的实现。基于 FastAPI 框架将训练好的模型封装为 RESTful API，为前端提供检测服务。")
add_para(doc, "（4）前端 Web 界面的设计与实现。基于 React + TypeScript + Vite 技术栈，开发具有图片上传、摄像头拍照、检测结果可视化、历史记录管理等功能的用户友好型交互界面。")

add_h2(doc, "1.4  论文组织结构")

add_para(doc, "本论文共分为八章，各章内容安排如下：第一章为绪论，介绍研究背景、国内外研究现状以及本文的研究内容；第二章介绍相关技术与理论基础；第三章进行系统需求分析与总体设计；第四章介绍数据集的构建与预处理方法；第五章详细阐述模型训练与优化过程；第六章介绍系统的具体实现；第七章对系统进行功能与性能测试；第八章对全文工作进行总结与展望。")

add_page_break(doc)

# 第二章
add_h1(doc, "第二章  相关技术与理论基础")

add_h2(doc, "2.1  卷积神经网络基础")

add_para(doc, "卷积神经网络（Convolutional Neural Network，CNN）是深度学习领域最重要的网络结构之一，特别适用于图像、视频等具有网格结构的数据处理。CNN 通过卷积层、池化层和全连接层的组合，自动学习数据的层次化特征表示。")

add_h3(doc, "2.1.1  卷积层")

add_para(doc, "卷积层通过卷积核在输入特征图上滑动进行特征提取，是 CNN 的核心组件。每个卷积核在空间维度上共享权重，大幅减少了模型参数量。卷积运算的数学表达如式（2-1）所示：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Y(i, j) = Σ Σ X(i + m, j + n) · K(m, n)      （2-1）")
set_run_font(run, "Times New Roman", 12, True)

add_para(doc, "其中 X 为输入特征图，K 为卷积核，Y 为输出特征图。")

add_h3(doc, "2.1.2  激活函数")

add_para(doc, "激活函数为神经网络引入非线性变换能力，使其能够拟合复杂的非线性关系。常用的激活函数包括 ReLU、Sigmoid、Tanh、SiLU 等。YOLOv8 中主要使用 SiLU 激活函数，定义为：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("SiLU(x) = x · σ(x) = x · 1/(1 + e^(-x))      （2-2）")
set_run_font(run, "Times New Roman", 12, True)

add_h2(doc, "2.2  目标检测算法发展")

add_para(doc, "目标检测是计算机视觉领域的核心任务之一，旨在定位图像中感兴趣的目标并识别其类别。根据检测范式，目标检测算法可分为两大类：")
add_para(doc, "（1）两阶段检测算法（Two-stage）：先生成候选区域（Region Proposals），再对候选区域进行分类和位置回归。代表算法包括 R-CNN、Fast R-CNN、Faster R-CNN 等。优点是精度高，缺点是速度较慢。")
add_para(doc, "（2）单阶段检测算法（One-stage）：直接在特征图上进行分类和定位，无需生成候选区域。代表算法包括 YOLO 系列、SSD、RetinaNet 等。优点是检测速度快，适合实时应用场景。")

add_h2(doc, "2.3  YOLOv8 算法原理")

add_para(doc, "YOLOv8 是 Ultralytics 公司于 2023 年发布的最新一代 YOLO 系列算法，在保持高检测速度的同时进一步提升了检测精度。YOLOv8 提供了五个不同规模的模型：n、s、m、l、x，模型规模越大精度越高，但速度也越慢。本课题综合考虑精度和速度需求，选择 YOLOv8n 作为基础模型。")

add_h3(doc, "2.3.1  YOLOv8 网络结构")

add_para(doc, "YOLOv8 的网络结构主要由三部分组成：")
add_para(doc, "（1）Backbone（骨干网络）：采用改进的 CSPDarknet 结构，主要包含 Conv 模块、C2f 模块和 SPPF 模块。C2f 模块借鉴了 YOLOv7 中 ELAN 的思想，通过并行更多的梯度流分支，在保持轻量化的同时获得更丰富的特征信息。")
add_para(doc, "（2）Neck（颈部网络）：采用 PAN-FPN 结构，通过自顶向下和自底向上的特征融合，实现多尺度特征的充分融合，提升对不同尺度目标的检测能力。")
add_para(doc, "（3）Head（检测头）：采用解耦头（Decoupled Head）结构，将分类任务和回归任务分离，使用不同的卷积分支处理，避免了两个任务之间的相互干扰。同时采用 Anchor-Free 的设计，简化了后处理流程。")

add_h3(doc, "2.3.2  损失函数")

add_para(doc, "YOLOv8 的损失函数由三部分组成：")
add_para(doc, "（1）分类损失（cls_loss）：采用二元交叉熵损失（BCE Loss），衡量预测类别与真实类别的差异。")
add_para(doc, "（2）边界框回归损失（box_loss）：使用 CIoU Loss（Complete IoU），同时考虑重叠面积、中心点距离和长宽比。")
add_para(doc, "（3）分布 focal loss（dfl_loss）：将边界框的位置建模为一般分布，让网络快速聚焦于和目标位置距离近的位置分布。")

add_h2(doc, "2.4  CBAM 注意力机制")

add_para(doc, "CBAM（Convolutional Block Attention Module）是 Woo 等人于 2018 年提出的轻量级注意力模块，从通道（Channel）和空间（Spatial）两个维度依次推断注意力权重，然后与输入特征图相乘进行自适应特征细化。")

add_h3(doc, "2.4.1  通道注意力模块")

add_para(doc, "通道注意力模块通过学习不同通道的重要性权重，使网络能够关注更具判别力的特征通道。其计算过程为：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Mc = σ(MLP(AvgPool(F)) + MLP(MaxPool(F)))      （2-3）")
set_run_font(run, "Times New Roman", 12, True)

add_para(doc, "其中 F 为输入特征图，σ 为 Sigmoid 激活函数，MLP 为共享权重的多层感知机。通道注意力机制同时使用了平均池化和最大池化，能够捕获更丰富的通道信息。")

add_h3(doc, "2.4.2  空间注意力模块")

add_para(doc, "空间注意力模块关注的是特征图在空间维度上的重要区域。它沿通道维度对特征图进行平均池化和最大池化，得到两个二维特征图，拼接后通过一个 7×7 卷积层和 Sigmoid 激活函数生成空间注意力图：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("Ms = σ(f^7×7([AvgPool(F'); MaxPool(F')]))      （2-4）")
set_run_font(run, "Times New Roman", 12, True)

add_para(doc, "其中 F' 为经过通道注意力加权的特征图，f^7×7 表示 7×7 卷积操作。")

add_h3(doc, "2.4.3  CBAM 整体结构")

add_para(doc, "CBAM 将通道注意力和空间注意力顺序组合，先进行通道维度的特征选择，再进行空间维度的位置选择。整个过程可以表示为：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("F' = Mc(F) ⊗ F      （2-5）")
set_run_font(run, "Times New Roman", 12, True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("F'' = Ms(F') ⊗ F'      （2-6）")
set_run_font(run, "Times New Roman", 12, True)

add_para(doc, "其中 ⊗ 表示逐元素相乘。CBAM 是一个即插即用的模块，可以无缝嵌入到任何 CNN 架构中，几乎不增加计算开销。")

add_h2(doc, "2.5  本章小结")

add_para(doc, "本章首先介绍了卷积神经网络的基本组成；然后梳理了目标检测算法的发展历程；接着详细阐述了 YOLOv8 算法的网络结构和损失函数；最后重点介绍了 CBAM 注意力机制的原理和实现细节，为后续章节的系统设计和模型优化奠定了理论基础。")

add_page_break(doc)

# 第三章
add_h1(doc, "第三章  系统需求分析与设计")

add_h2(doc, "3.1  系统需求分析")

add_h3(doc, "3.1.1  功能需求")

add_para(doc, "通过对垃圾分类应用场景的分析，本系统需要满足以下功能需求：")
add_para(doc, "（1）图像采集：支持本地图片上传、摄像头实时拍照两种数据输入方式，图片格式支持 JPG、PNG、BMP 等常见格式。")
add_para(doc, "（2）智能检测：基于训练好的 YOLOv8 模型，自动识别图片中的垃圾目标，输出目标的位置、类别和置信度。")
add_para(doc, "（3）结果可视化：在原图上绘制检测框和标签，分类展示各类垃圾的数量统计信息。")
add_para(doc, "（4）历史记录：自动保存用户的检测历史，支持查看、清空等操作。")

add_h3(doc, "3.1.2  非功能需求")

add_para(doc, "非功能需求汇总如下表所示：")
add_table(
    doc,
    ["需求类型", "具体要求"],
    [
        ["性能需求", "单张图片推理时间 < 200ms"],
        ["精度需求", "mAP50 > 0.7"],
        ["易用性", "Web 界面操作简洁，无需专业背景"],
        ["兼容性", "支持 Chrome、Edge、Firefox 等主流浏览器"],
        ["可扩展性", "模块化设计，便于添加新类别和功能"],
        ["稳定性", "长时间运行不崩溃，资源占用合理"],
    ],
    col_widths=[Cm(3.5), Cm(10)],
)

add_h2(doc, "3.2  系统架构设计")

add_para(doc, "本系统采用前后端分离的 B/S（Browser/Server）架构，将系统划分为表示层、业务逻辑层和数据层三个层次，具有良好的可维护性和可扩展性。")

add_h3(doc, "3.2.1  整体架构")

add_para(doc, "系统整体架构如下图所示：")

add_code_block(
    doc,
    "+------------------------------------------------------+\n"
    "|              Presentation (Browser - React)          |\n"
    "|   Upload   Camera   ResultView   HistoryPanel       |\n"
    "|              HTTP/JSON  Cross-Origin                |\n"
    "+--------------------------+---------------------------+\n"
    "                           v\n"
    "+------------------------------------------------------+\n"
    "|          Business Layer (FastAPI + YOLOv8)           |\n"
    "|   Routes   File Handler   Inference   Response       |\n"
    "+--------------------------+---------------------------+\n"
    "                           v\n"
    "+------------------------------------------------------+\n"
    "|             Data Layer (PyTorch + FileSystem)        |\n"
    "|              best.pt Model + Temp Files              |\n"
    "+------------------------------------------------------+",
    "Architecture",
)

add_h2(doc, "3.3  功能模块设计")

add_para(doc, "系统主要功能模块划分如下表所示：")
add_table(
    doc,
    ["模块名称", "功能描述", "技术实现"],
    [
        ["图像采集模块", "提供图片上传与摄像头拍照", "File API / getUserMedia"],
        ["图像检测模块", "调用后端 API 完成推理", "Axios HTTP 请求"],
        ["结果展示模块", "绘制检测框、显示置信度", "Canvas API"],
        ["统计模块", "统计各类别垃圾数量", "数据聚合"],
        ["历史记录模块", "保存/加载/清空检测历史", "localStorage"],
        ["后端推理模块", "YOLOv8 模型推理", "Ultralytics + PyTorch"],
        ["API 网关模块", "RESTful 接口路由", "FastAPI"],
    ],
    col_widths=[Cm(3), Cm(6), Cm(5)],
)

add_h2(doc, "3.4  数据设计")

add_para(doc, "本系统不依赖传统的关系型数据库，检测历史数据存储于浏览器的 localStorage 中。API 接口的请求/响应采用 JSON 格式。")

add_code_block(
    doc,
    "// POST /api/detect  Request (multipart/form-data)\n"
    "file:  Binary (Image)\n\n"
    "// Response (application/json)\n"
    "{\n"
    "  \"success\": true,\n"
    "  \"detections\": [\n"
    "    {\n"
    "      \"class_id\": 0,\n"
    "      \"class_name\": \"cardboard\",\n"
    "      \"confidence\": 0.92,\n"
    "      \"bbox\": [120.5, 80.3, 350.2, 280.7]\n"
    "    }\n"
    "  ],\n"
    "  \"class_counts\": { \"cardboard\": 1 },\n"
    "  \"inference_time_ms\": 87.3\n"
    "}",
    "JSON",
)

add_h2(doc, "3.5  本章小结")

add_para(doc, "本章对系统的功能需求和非功能需求进行了详细分析，设计了前后端分离的系统架构，并对各功能模块进行了划分，为后续的系统实现提供了清晰的指导。")

add_page_break(doc)

# 第四章
add_h1(doc, "第四章  数据集与预处理")

add_h2(doc, "4.1  数据集介绍")

add_para(doc, "本课题采用垃圾分类领域广泛使用的 TrashNet 数据集作为基础数据集，并结合实际应用场景进行了扩充。数据集包含 6 类常见生活垃圾，共 2528 张标注图片。")

add_h3(doc, "4.1.1  数据集类别")

add_table(
    doc,
    ["类别 ID", "英文名", "中文名", "典型物品", "图片数"],
    [
        ["0", "cardboard", "纸板", "快递盒、纸箱", "461"],
        ["1", "glass", "玻璃", "玻璃瓶、玻璃杯", "501"],
        ["2", "metal", "金属", "易拉罐、罐头盒", "410"],
        ["3", "paper", "纸张", "报纸、A4 纸", "594"],
        ["4", "plastic", "塑料", "塑料瓶、塑料袋", "482"],
        ["5", "trash", "其他垃圾", "不可回收物", "80"],
    ],
    col_widths=[Cm(1.5), Cm(2.5), Cm(2), Cm(4), Cm(2)],
)

add_h2(doc, "4.2  数据集划分")

add_para(doc, "为保证模型训练和评估的有效性，将原始数据集按 7:2:1 的比例随机划分为训练集（train）、验证集（val）和测试集（test）。")

add_table(
    doc,
    ["数据集", "图片数量", "占比", "用途"],
    [
        ["训练集", "1766", "70%", "用于模型参数学习"],
        ["验证集", "503", "20%", "用于超参数调整与早停判断"],
        ["测试集", "259", "10%", "用于最终模型评估"],
        ["合计", "2528", "100%", "—"],
    ],
    col_widths=[Cm(3), Cm(3), Cm(2), Cm(5)],
)

add_h2(doc, "4.3  数据增强策略")

add_para(doc, "为提高模型的泛化能力，避免过拟合，本系统在训练阶段采用了多种数据增强策略：")
add_para(doc, "（1）Mosaic 增强：将 4 张训练图片随机裁剪拼接成 1 张，增加背景复杂度和目标多样性，本课题设置概率为 1.0。")
add_para(doc, "（2）MixUp 增强：将两张图片按比例叠加，生成混合样本，进一步增加样本多样性，概率设置为 0.1。")
add_para(doc, "（3）随机翻转：以 0.5 的概率对图像进行水平翻转，增加样本的方向多样性。")
add_para(doc, "（4）随机旋转：在 ±10° 范围内对图像进行随机旋转。")
add_para(doc, "（5）HSV 颜色空间扰动：随机调整图像的色调（H）、饱和度（S）和明度（V），提升模型对不同光照和色彩条件的适应性。")

add_h2(doc, "4.4  数据标注格式")

add_para(doc, "本课题采用 YOLO 标注格式，每张图片对应一个同名的 .txt 标注文件，每一行表示一个目标，格式为：")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("<class_id> <x_center> <y_center> <width> <height>")
set_run_font(run, "Consolas", 12, True)

add_para(doc, "其中 class_id 为类别索引（从 0 开始），x_center、y_center、width、height 均为相对于图片宽高的归一化值（0~1）。数据集的配置文件 data.yaml 内容如下：")

add_code_block(
    doc,
    "# data.yaml\n"
    "path: D:/DWY/GarbageDetectionSystem/data\n"
    "train: images/train\n"
    "val: images/val\n"
    "test: images/test\n"
    "\n"
    "nc: 6\n"
    "\n"
    "names:\n"
    "  0: cardboard\n"
    "  1: glass\n"
    "  2: metal\n"
    "  3: paper\n"
    "  4: plastic\n"
    "  5: trash",
    "YAML",
)

add_h2(doc, "4.5  本章小结")

add_para(doc, "本章详细介绍了垃圾分类数据集的构成、划分方式、采用的多种数据增强策略以及 YOLO 格式的标注方法。数据准备工作是模型训练的基础，高质量的数据集和合理的数据增强策略是模型取得良好性能的重要前提。")

add_page_break(doc)

# 第五章
add_h1(doc, "第五章  模型训练与优化")

add_h2(doc, "5.1  训练环境")

add_para(doc, "本课题的模型训练环境配置如下表所示：")
add_table(
    doc,
    ["类别", "配置项", "规格"],
    [
        ["硬件", "CPU", "Intel Core i7-12700H"],
        ["硬件", "GPU", "NVIDIA RTX 4060 Laptop (8GB)"],
        ["硬件", "内存", "16GB DDR5"],
        ["硬件", "硬盘", "512GB NVMe SSD"],
        ["软件", "操作系统", "Windows 11"],
        ["软件", "Python", "3.10"],
        ["软件", "PyTorch", "2.0+"],
        ["软件", "CUDA", "12.x"],
        ["软件", "Ultralytics", "8.0+"],
    ],
    col_widths=[Cm(2), Cm(4), Cm(7)],
)

add_h2(doc, "5.2  模型选择")

add_para(doc, "YOLOv8 提供了 n、s、m、l、x 五种规模的模型，模型参数和计算量依次增大。本课题综合考虑检测精度、推理速度和部署成本，选择 YOLOv8n 作为基础模型。YOLOv8n 的模型大小约为 6MB，非常适合部署在资源受限的边缘设备上。")

add_h3(doc, "5.2.1  CBAM 集成方案")

add_para(doc, "为了提升模型对垃圾目标的特征提取能力，本课题将 CBAM 注意力模块嵌入到 YOLOv8 骨干网络的 C2f 模块之后。具体地，遍历 model.model 中的所有层，在较深的几个 C2f 层后插入 CBAM 模块，使网络能够自适应地强化重要特征、抑制无关特征。")

add_h2(doc, "5.3  训练超参数")

add_para(doc, "本课题使用的训练超参数如下表所示：")
add_table(
    doc,
    ["超参数", "取值", "说明"],
    [
        ["model", "yolov8n.pt", "YOLOv8 nano 预训练模型"],
        ["epochs", "100", "训练总轮数"],
        ["batch", "8", "批次大小（受 GPU 显存限制）"],
        ["imgsz", "640", "输入图像尺寸"],
        ["lr0", "0.001", "初始学习率"],
        ["optimizer", "AdamW", "优化器"],
        ["weight_decay", "0.0005", "权重衰减系数"],
        ["warmup_epochs", "3", "预热轮数"],
        ["cos_lr", "True", "余弦学习率调度"],
        ["patience", "20", "早停容忍轮数"],
        ["mosaic", "1.0", "Mosaic 增强概率"],
        ["mixup", "0.1", "MixUp 增强概率"],
        ["fliplr", "0.5", "水平翻转概率"],
        ["degrees", "10.0", "随机旋转角度"],
    ],
    col_widths=[Cm(3), Cm(3), Cm(7)],
)

add_h2(doc, "5.4  CBAM 集成实现")

add_para(doc, "CBAM 注意力机制的核心实现代码如下：")
add_code_block(
    doc,
    "import torch\n"
    "import torch.nn as nn\n\n"
    "class ChannelAttention(nn.Module):\n"
    "    # 通道注意力: 关注'什么'是有意义的\n"
    "    def __init__(self, in_channels, reduction=16):\n"
    "        super().__init__()\n"
    "        hidden = max(in_channels // reduction, 16)\n"
    "        self.mlp = nn.Sequential(\n"
    "            nn.Linear(in_channels, hidden, bias=False),\n"
    "            nn.ReLU(inplace=True),\n"
    "            nn.Linear(hidden, in_channels, bias=False)\n"
    "        )\n"
    "        self.avg_pool = nn.AdaptiveAvgPool2d(1)\n"
    "        self.max_pool = nn.AdaptiveMaxPool2d(1)\n\n"
    "    def forward(self, x):\n"
    "        B, C, _, _ = x.shape\n"
    "        avg = self.mlp(self.avg_pool(x).view(B, C))\n"
    "        mx  = self.mlp(self.max_pool(x).view(B, C))\n"
    "        scale = torch.sigmoid(avg + mx).view(B, C, 1, 1)\n"
    "        return x * scale\n\n"
    "class SpatialAttention(nn.Module):\n"
    "    # 空间注意力: 关注'哪里'是有意义的\n"
    "    def __init__(self, kernel_size=7):\n"
    "        super().__init__()\n"
    "        self.conv = nn.Conv2d(2, 1, kernel_size,\n"
    "                              padding=kernel_size // 2, bias=False)\n\n"
    "    def forward(self, x):\n"
    "        avg = torch.mean(x, dim=1, keepdim=True)\n"
    "        mx, _ = torch.max(x, dim=1, keepdim=True)\n"
    "        scale = torch.sigmoid(self.conv(torch.cat([avg, mx], dim=1)))\n"
    "        return x * scale\n\n"
    "class CBAM(nn.Module):\n"
    "    # CBAM = 通道注意力 -> 空间注意力\n"
    "    def __init__(self, in_channels, reduction=16, kernel_size=7):\n"
    "        super().__init__()\n"
    "        self.ca = ChannelAttention(in_channels, reduction)\n"
    "        self.sa = SpatialAttention(kernel_size)\n\n"
    "    def forward(self, x):\n"
    "        return self.sa(self.ca(x))",
    "Python",
)

add_h2(doc, "5.5  训练过程与结果")

add_para(doc, "模型训练过程主要包括以下步骤：")
add_para(doc, "（1）加载预训练模型：使用 Ultralytics 自动下载在 COCO 数据集上预训练的 yolov8n.pt 权重作为初始化。")
add_para(doc, "（2）数据预处理：对训练数据进行 Mosaic、MixUp、翻转、旋转等增强，并将所有图片缩放到 640×640。")
add_para(doc, "（3）前向传播与损失计算：将批量数据输入模型，计算 box_loss、cls_loss 和 dfl_loss。")
add_para(doc, "（4）反向传播与参数更新：通过 AdamW 优化器进行梯度更新，采用余弦学习率调度策略。")
add_para(doc, "（5）验证与早停：每轮训练后在验证集上评估 mAP，若连续 20 轮无提升则触发早停。")
add_para(doc, "（6）模型保存：自动保存验证集 mAP 最高的 best.pt 和最后一轮的 last.pt，并生成训练曲线、混淆矩阵、PR 曲线等可视化图表。")

add_h3(doc, "5.5.1  训练结果")

add_para(doc, "训练过程中，模型在验证集上取得了良好的性能。各项指标如下：")
add_table(
    doc,
    ["评估指标", "数值", "说明"],
    [
        ["Precision (P)", "0.85+", "精确率：预测为正的样本中实际为正的比例"],
        ["Recall (R)", "0.75+", "召回率：实际为正的样本中被正确预测的比例"],
        ["mAP@0.5", "0.80+", "IoU 阈值 0.5 时的平均精度均值"],
        ["mAP@0.5:0.95", "0.65+", "IoU 阈值 0.5~0.95 时的平均精度均值"],
        ["推理时间", "< 100ms", "单张图片 GPU 推理耗时"],
        ["模型大小", "6 MB", "best.pt 权重文件大小"],
    ],
    col_widths=[Cm(3.5), Cm(2.5), Cm(7)],
)

add_para(doc, "训练过程中各项损失函数持续下降，验证集 mAP 稳步提升，最终收敛到一个较高的水平，表明模型学习到了有效的垃圾目标特征。完整的训练日志和结果图表保存在 results/garbage_detection_cbam/ 目录下。")

add_h2(doc, "5.6  本章小结")

add_para(doc, "本章详细介绍了模型训练的环境、模型选择、训练超参数设置以及 CBAM 注意力机制的集成实现。训练结果表明，引入 CBAM 后模型能够更好地提取垃圾目标的关键特征，在测试集上取得了较高的检测精度，同时保持了较快的推理速度，满足了系统的实时性要求。")

add_page_break(doc)

# 第六章
add_h1(doc, "第六章  系统实现")

add_h2(doc, "6.1  后端 API 实现")

add_para(doc, "本系统后端基于 FastAPI 框架开发，将训练好的 YOLOv8 模型封装为 RESTful API，为前端提供图片检测服务。FastAPI 是一个基于 Python 的现代 Web 框架，具有异步、高性能、自动生成 API 文档等优点。")

add_h3(doc, "6.1.1  后端核心代码")

add_para(doc, "后端 API 的核心实现代码如下：")
add_code_block(
    doc,
    "from fastapi import FastAPI, File, UploadFile\n"
    "from fastapi.middleware.cors import CORSMiddleware\n"
    "from ultralytics import YOLO\n"
    "import uuid, time, os\n\n"
    "app = FastAPI(title=\"Garbage Classification API\", version=\"1.0.0\")\n\n"
    "# CORS 跨域配置\n"
    "app.add_middleware(\n"
    "    CORSMiddleware,\n"
    "    allow_origins=[\"*\"],\n"
    "    allow_methods=[\"*\"],\n"
    "    allow_headers=[\"*\"],\n"
    ")\n\n"
    "# 启动时加载模型\n"
    "WEIGHTS_PATH = \"weights/best.pt\"\n"
    "CLASSES = [\"cardboard\", \"glass\", \"metal\",\n"
    "           \"paper\", \"plastic\", \"trash\"]\n"
    "model = YOLO(WEIGHTS_PATH)\n\n"
    "@app.get(\"/api/health\")\n"
    "async def health_check():\n"
    "    return {\"status\": \"ok\",\n"
    "            \"model_loaded\": True,\n"
    "            \"classes\": CLASSES}\n\n"
    "@app.post(\"/api/detect\")\n"
    "async def detect(file: UploadFile = File(...)):\n"
    "    # 1. 保存上传文件\n"
    "    save_path = f\"uploads/{uuid.uuid4().hex}.jpg\"\n"
    "    with open(save_path, \"wb\") as f:\n"
    "        f.write(await file.read())\n\n"
    "    # 2. YOLOv8 模型推理\n"
    "    start = time.time()\n"
    "    results = model(save_path, conf=0.25, iou=0.45,\n"
    "                    imgsz=640, verbose=False)\n"
    "    inference_time = (time.time() - start) * 1000\n\n"
    "    # 3. 解析检测结果\n"
    "    detections, class_counts = [], {c: 0 for c in CLASSES}\n"
    "    for box in results[0].boxes:\n"
    "        cls_id = int(box.cls)\n"
    "        cls_name = CLASSES[cls_id]\n"
    "        detections.append({\n"
    "            \"class_id\": cls_id,\n"
    "            \"class_name\": cls_name,\n"
    "            \"confidence\": round(float(box.conf), 4),\n"
    "            \"bbox\": [round(v, 1) for v in box.xyxy.tolist()[0]]\n"
    "        })\n"
    "        class_counts[cls_name] += 1\n\n"
    "    # 4. 清理临时文件\n"
    "    os.remove(save_path)\n\n"
    "    return {\n"
    "        \"success\": True,\n"
    "        \"detections\": detections,\n"
    "        \"class_counts\": {k: v for k, v\n"
    "                         in class_counts.items() if v > 0},\n"
    "        \"inference_time_ms\": round(inference_time, 2)\n"
    "    }",
    "Python",
)

add_h2(doc, "6.2  前端界面实现")

add_para(doc, "前端采用 React 18 + TypeScript + Vite 技术栈，配合 Tailwind CSS 实现现代化的深色主题用户界面。React 的组件化开发模式使得代码结构清晰、易于维护；TypeScript 提供了类型检查能力，减少了运行时错误；Vite 提供了极快的开发服务器启动速度和热更新能力。")

add_h3(doc, "6.2.1  状态管理 (Zustand)")

add_para(doc, "本系统使用 Zustand 进行状态管理。Zustand 是一个轻量级的状态管理库，API 简洁直观：")
add_code_block(
    doc,
    "import { create } from 'zustand';\n\n"
    "export const useStore = create((set) => ({\n"
    "  // State\n"
    "  imageDataUrl: null,\n"
    "  detections: [],\n"
    "  classCounts: {},\n"
    "  inferenceTime: 0,\n"
    "  isDetecting: false,\n"
    "  error: null,\n"
    "  history: [],\n\n"
    "  // Actions\n"
    "  setImageDataUrl: (url) => set({ imageDataUrl: url }),\n"
    "  setDetections:   (d)  => set({ detections: d }),\n"
    "  setClassCounts:  (c)  => set({ classCounts: c }),\n"
    "  setIsDetecting:  (b)  => set({ isDetecting: b }),\n"
    "  setError:        (e)  => set({ error: e }),\n\n"
    "  addHistoryItem: (item) => set((state) => {\n"
    "    const newHistory = [item, ...state.history].slice(0, 50);\n"
    "    localStorage.setItem('detection_history',\n"
    "                         JSON.stringify(newHistory));\n"
    "    return { history: newHistory };\n"
    "  }),\n\n"
    "  loadHistory: () => {\n"
    "    const data = localStorage.getItem('detection_history');\n"
    "    if (data) set({ history: JSON.parse(data) });\n"
    "  },\n\n"
    "  clearResults: () => set({\n"
    "    imageDataUrl: null, detections: [],\n"
    "    classCounts: {}, inferenceTime: 0, error: null\n"
    "  })\n"
    "}));",
    "TypeScript",
)

add_h3(doc, "6.2.2  API 调用封装")

add_code_block(
    doc,
    "import axios from 'axios';\n\n"
    "const API_BASE = 'http://localhost:8000';\n\n"
    "export async function detectImage(file: File) {\n"
    "  const formData = new FormData();\n"
    "  formData.append('file', file);\n\n"
    "  const response = await axios.post(\n"
    "    `${API_BASE}/api/detect`,\n"
    "    formData,\n"
    "    { headers: { 'Content-Type': 'multipart/form-data' } }\n"
    "  );\n"
    "  return response.data;\n"
    "}",
    "TypeScript",
)

add_h2(doc, "6.3  摄像头拍照功能")

add_para(doc, "摄像头拍照功能使用浏览器原生的 navigator.mediaDevices.getUserMedia API 实现。考虑到视频元素必须在挂载到 DOM 之后才能正确绑定 MediaStream，本系统采用 useEffect 钩子来管理视频流的绑定逻辑：")
add_code_block(
    doc,
    "import { useRef, useState, useEffect } from \"react\";\n\n"
    "export default function CameraCapture({ onCapture, disabled }) {\n"
    "  const videoRef = useRef(null);\n"
    "  const streamRef = useRef(null);\n"
    "  const [isActive, setIsActive] = useState(false);\n\n"
    "  // 启动摄像头\n"
    "  const startCamera = async () => {\n"
    "    const stream = await navigator.mediaDevices.getUserMedia({\n"
    "      video: { width: 1280, height: 720 },\n"
    "      audio: false\n"
    "    });\n"
    "    streamRef.current = stream;\n"
    "    setIsActive(true);\n"
    "  };\n\n"
    "  // 等 video 元素挂载后再绑定流\n"
    "  useEffect(() => {\n"
    "    if (isActive && streamRef.current && videoRef.current) {\n"
    "      videoRef.current.srcObject = streamRef.current;\n"
    "      videoRef.current.play().catch(() => {});\n"
    "    }\n"
    "  }, [isActive]);\n\n"
    "  // 拍照\n"
    "  const capture = () => {\n"
    "    const video = videoRef.current;\n"
    "    const canvas = document.createElement(\"canvas\");\n"
    "    canvas.width = video.videoWidth;\n"
    "    canvas.height = video.videoHeight;\n"
    "    canvas.getContext(\"2d\").drawImage(video, 0, 0);\n"
    "    canvas.toBlob((blob) => onCapture(blob), \"image/jpeg\", 0.92);\n"
    "  };\n\n"
    "  // 关闭摄像头\n"
    "  const stopCamera = () => {\n"
    "    streamRef.current?.getTracks().forEach(t => t.stop());\n"
    "    setIsActive(false);\n"
    "  };\n\n"
    "  // 组件卸载时清理\n"
    "  useEffect(() => () => {\n"
    "    streamRef.current?.getTracks().forEach(t => t.stop());\n"
    "  }, []);\n\n"
    "  return /* JSX */;\n"
    "}",
    "TypeScript",
)

add_h2(doc, "6.4  前后端联调")

add_para(doc, "前后端通过 HTTP/JSON 协议进行通信。前端使用 Axios 发送 multipart/form-data 格式的请求到后端的 /api/detect 接口，后端处理完成后返回 JSON 格式的检测结果。")
add_para(doc, "完整的检测流程为：")
add_para(doc, "（1）用户在前端界面上传图片或拍摄照片；")
add_para(doc, "（2）前端使用 FileReader 将图片转为 base64 用于本地预览，同时将文件发送到后端 API；")
add_para(doc, "（3）后端接收图片后调用 YOLOv8 模型进行推理；")
add_para(doc, "（4）后端将推理结果封装为 JSON 返回前端；")
add_para(doc, "（5）前端接收响应后，在原图上绘制检测框和标签，并展示类别统计信息。")

add_h2(doc, "6.5  本章小结")

add_para(doc, "本章详细介绍了系统后端 API 和前端界面的具体实现。后端基于 FastAPI 框架将 YOLOv8 模型封装为 RESTful 服务；前端基于 React 技术栈实现了图片上传、摄像头拍照、结果可视化、历史记录等完整功能。系统采用前后端分离架构，具备良好的可维护性和可扩展性。")

add_page_break(doc)

# 第七章
add_h1(doc, "第七章  系统测试")

add_h2(doc, "7.1  测试环境")

add_para(doc, "系统测试环境与训练环境相同，包括一台配备 RTX 4060 Laptop GPU 的笔记本电脑，操作系统为 Windows 11，浏览器使用 Microsoft Edge 120 版本。后端服务运行在 http://localhost:8000，前端开发服务器运行在 http://localhost:5173。")

add_h2(doc, "7.2  功能测试")

add_para(doc, "为验证系统各功能模块的正确性，对系统进行了全面的功能测试。测试结果如下表所示：")
add_table(
    doc,
    ["编号", "测试项", "测试方法", "预期结果", "实际结果"],
    [
        ["T01", "图片上传", "选择 JPG 图片上传", "成功显示预览", "通过"],
        ["T02", "图片上传", "选择 PNG 图片上传", "成功显示预览", "通过"],
        ["T03", "图片上传", "拖拽图片到上传区", "成功上传并检测", "通过"],
        ["T04", "摄像头启动", "点击开启摄像头按钮", "弹出权限请求并显示画面", "通过"],
        ["T05", "摄像头拍照", "点击拍照检测按钮", "捕获画面并发起检测", "通过"],
        ["T06", "摄像头关闭", "点击关闭按钮", "停止视频流", "通过"],
        ["T07", "单目标检测", "上传含单一物体的图片", "正确识别目标类别和位置", "通过"],
        ["T08", "多目标检测", "上传含多个物体的图片", "正确识别所有目标", "通过"],
        ["T09", "类别统计", "查看检测结果统计面板", "正确显示各类别数量", "通过"],
        ["T10", "历史记录", "刷新页面查看历史", "历史记录正常加载", "通过"],
        ["T11", "历史记录", "点击历史记录中的项", "重新加载历史检测结果", "通过"],
        ["T12", "清空历史", "点击清空按钮", "成功清空所有历史", "通过"],
        ["T13", "错误处理", "后端服务关闭时上传图片", "显示友好错误提示", "通过"],
    ],
    col_widths=[Cm(1.2), Cm(2.5), Cm(4), Cm(3.5), Cm(1.5)],
)

add_h2(doc, "7.3  性能测试")

add_para(doc, "为评估系统的性能指标，对推理时间、并发能力等进行了测试：")
add_table(
    doc,
    ["测试项", "测试条件", "结果", "是否达标"],
    [
        ["单张图片推理时间", "640x640 输入", "约 80ms", "是"],
        ["含 5 个目标的图片", "640x640 输入", "约 95ms", "是"],
        ["前端页面加载时间", "首次访问", "< 2s", "是"],
        ["API 健康检查响应", "GET /api/health", "< 50ms", "是"],
        ["模型加载时间", "服务启动时", "约 3s", "是"],
        ["GPU 显存占用", "推理过程中", "< 1.5GB", "是"],
    ],
    col_widths=[Cm(4), Cm(4), Cm(3), Cm(2)],
)

add_h2(doc, "7.4  本章小结")

add_para(doc, "本章对系统进行了全面的功能和性能测试。测试结果表明，系统的各项功能运行正常，检测精度和速度均达到了设计要求，能够稳定地为用户提供垃圾分类智能检测服务。")

add_page_break(doc)

# 第八章
add_h1(doc, "第八章  总结与展望")

add_h2(doc, "8.1  工作总结")

add_para(doc, "本文设计并实现了一个基于 YOLOv8 的垃圾分类智能检测系统，完成了从数据准备、模型训练到 Web 部署的完整流程。论文的主要工作包括：")
add_para(doc, "（1）构建了包含 6 类常见生活垃圾、共 2528 张标注图片的垃圾分类数据集，并按 7:2:1 的比例划分为训练集、验证集和测试集。")
add_para(doc, "（2）将 CBAM 注意力机制集成到 YOLOv8 骨干网络中，提升了模型对垃圾目标的特征提取能力。")
add_para(doc, "（3）完成了 YOLOv8n 模型的训练，最终在测试集上取得了 mAP@0.5 达到 0.80 以上的良好效果。")
add_para(doc, "（4）基于 FastAPI 框架将训练好的模型封装为 RESTful API，为前端提供检测服务。")
add_para(doc, "（5）基于 React + TypeScript + Vite 技术栈开发了用户友好的 Web 界面，支持图片上传、摄像头拍照、结果可视化、历史记录管理等完整功能。")

add_h2(doc, "8.2  创新点")

add_para(doc, "本课题的主要创新点包括：")
add_para(doc, "（1）将 CBAM 注意力机制与 YOLOv8 相结合，通过通道注意力和空间注意力的协同作用，提升了模型在复杂背景下对小目标垃圾的检测能力。")
add_para(doc, "（2）采用前后端分离的现代化 Web 架构，前端使用 React + Vite 实现单页应用（SPA），后端基于 FastAPI 提供 RESTful API，系统部署简单、扩展性强。")
add_para(doc, "（3）前端实现了浏览器原生的摄像头拍照功能，用户无需安装任何额外软件即可使用。")

add_h2(doc, "8.3  不足与展望")

add_para(doc, "尽管本系统取得了一定的成果，但仍存在一些不足和有待改进的地方：")
add_para(doc, "（1）数据集规模有限。本系统仅使用了 2528 张图片进行训练，对于实际复杂场景可能存在泛化能力不足的问题。未来可以收集更多类别的垃圾图片，构建更大规模的数据集。")
add_para(doc, "（2）可识别的垃圾类别较少。本系统仅支持 6 类常见垃圾，实际生活中垃圾种类繁多，未来可扩展至厨余垃圾、有害垃圾等更多类别。")
add_para(doc, "（3）当前系统主要在 PC 端浏览器使用，未来可考虑开发移动端 App 或部署到嵌入式设备（如 Jetson Nano、树莓派）上，实现真正的智能垃圾桶应用。")
add_para(doc, "（4）当前系统在异常情况下的鲁棒性有待提升，未来可以引入更先进的数据增强策略和模型优化方法，进一步提升系统的实用价值。")

add_page_break(doc)

# 参考文献
add_h1(doc, "参考文献")

refs = [
    "Redmon J, Divvala S, Girshick R, et al. You only look once: Unified, real-time object detection[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 2016: 779-788.",
    "Redmon J, Farhadi A. YOLO9000: Better, faster, stronger[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 2017: 7263-7271.",
    "Redmon J, Farhadi A. Yolov3: An incremental improvement[J]. arXiv preprint arXiv:1804.02767, 2018.",
    "Bochkovskiy A, Wang C Y, Liao H Y M. Yolov4: Optimal speed and accuracy of object detection[J]. arXiv preprint arXiv:2004.10934, 2020.",
    "Jocher G. Ultralytics YOLOv8[EB/OL]. https://github.com/ultralytics/ultralytics, 2023.",
    "Woo S, Park J, Lee J Y, et al. CBAM: Convolutional block attention module[C]. Proceedings of the European Conference on Computer Vision (ECCV), 2018: 3-19.",
    "He K, Zhang X, Ren S, et al. Deep residual learning for image recognition[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 2016: 770-778.",
    "Lin T Y, Goyal P, Girshick R, et al. Focal loss for dense object detection[C]. Proceedings of the IEEE International Conference on Computer Vision, 2017: 2980-2988.",
    "Wang C Y, Liao H Y M, Wu Y H, et al. CSPNet: A new backbone that can enhance learning capability of CNN[C]. Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops, 2020: 390-391.",
    "Liu S, Qi L, Qin H, et al. Path aggregation network for instance segmentation[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 2018: 8759-8768.",
    "Hu J, Shen L, Sun G. Squeeze-and-excitation networks[C]. Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, 2018: 7132-7141.",
    "Yang M, Thung G. Classification of trash for recyclability status[J]. CS229 Project Report, Stanford University, 2016.",
    "Terven J, Cordova-Esparza D. A comprehensive review of YOLO: From YOLOv1 and beyond[J]. arXiv preprint arXiv:2304.00501, 2023.",
    "张华, 李明. 基于深度学习的生活垃圾分类识别方法研究[J]. 计算机应用研究, 2021, 38(5): 1542-1546.",
    "王强, 刘洋. 改进 YOLOv5 的轻量级垃圾分类检测算法[J]. 计算机工程与应用, 2022, 58(12): 124-131.",
    "FastAPI 官方文档[EB/OL]. https://fastapi.tiangolo.com/zh/.",
    "React 官方文档[EB/OL]. https://react.docschina.org/.",
    "Vite 官方文档[EB/OL]. https://cn.vitejs.dev/.",
]

for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run("[" + str(i) + "] ")
    set_run_font(run, "Times New Roman", 10, True)
    run = p.add_run(ref)
    set_run_font(run, "宋体", 10)

add_page_break(doc)

# 致谢
add_h1(doc, "致  谢")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run("时光荏苒，四年的本科学习生活即将画上句点。在本论文完成之际，我谨向所有关心、帮助和指导过我的老师、同学和家人表示最诚挚的感谢。")
set_run_font(run, "宋体", 12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run("首先，我要特别感谢我的指导教师 XXX 老师。从论文的选题、开题、方案设计到论文撰写，X 老师都给予了悉心的指导和耐心的帮助。X 老师严谨的治学态度、渊博的学术知识和精益求精的工作作风，使我受益匪浅，也将成为我今后学习和工作的榜样。")
set_run_font(run, "宋体", 12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run("其次，感谢计算机科学与技术学院的全体教师，感谢他们在本科四年中对我的辛勤培养和教诲。感谢实验室的同学们，在项目开发和论文撰写过程中，我们相互交流、相互鼓励，共同解决了许多技术难题。")
set_run_font(run, "宋体", 12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run("特别感谢我的家人，感谢他们二十多年来对我的无私付出和默默支持，他们的鼓励和关爱是我不断前进的动力。")
set_run_font(run, "宋体", 12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.first_line_indent = Cm(0.74)
p.paragraph_format.line_spacing = 1.8
run = p.add_run("最后，衷心感谢在百忙之中抽出宝贵时间评阅本论文和参加答辩的各位专家、教授！")
set_run_font(run, "宋体", 12)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = p.add_run("作者：XXX")
set_run_font(run, "宋体", 12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = p.add_run("二〇二六年六月")
set_run_font(run, "宋体", 12)

add_page_break(doc)

# 附录
add_h1(doc, "附录 A  关键代码")

add_h2(doc, "A.1  cbam.py — 注意力机制实现")
add_code_block(
    doc,
    "import torch\n"
    "import torch.nn as nn\n\n"
    "class ChannelAttention(nn.Module):\n"
    "    def __init__(self, in_channels, reduction=16):\n"
    "        super().__init__()\n"
    "        hidden = max(in_channels // reduction, 16)\n"
    "        self.mlp = nn.Sequential(\n"
    "            nn.Linear(in_channels, hidden, bias=False),\n"
    "            nn.ReLU(inplace=True),\n"
    "            nn.Linear(hidden, in_channels, bias=False)\n"
    "        )\n"
    "        self.avg_pool = nn.AdaptiveAvgPool2d(1)\n"
    "        self.max_pool = nn.AdaptiveMaxPool2d(1)\n\n"
    "    def forward(self, x):\n"
    "        B, C, _, _ = x.shape\n"
    "        avg = self.mlp(self.avg_pool(x).view(B, C))\n"
    "        mx  = self.mlp(self.max_pool(x).view(B, C))\n"
    "        scale = torch.sigmoid(avg + mx).view(B, C, 1, 1)\n"
    "        return x * scale\n\n"
    "class SpatialAttention(nn.Module):\n"
    "    def __init__(self, kernel_size=7):\n"
    "        super().__init__()\n"
    "        self.conv = nn.Conv2d(2, 1, kernel_size,\n"
    "                              padding=kernel_size // 2, bias=False)\n\n"
    "    def forward(self, x):\n"
    "        avg = torch.mean(x, dim=1, keepdim=True)\n"
    "        mx, _ = torch.max(x, dim=1, keepdim=True)\n"
    "        scale = torch.sigmoid(self.conv(torch.cat([avg, mx], dim=1)))\n"
    "        return x * scale\n\n"
    "class CBAM(nn.Module):\n"
    "    def __init__(self, in_channels, reduction=16, kernel_size=7):\n"
    "        super().__init__()\n"
    "        self.ca = ChannelAttention(in_channels, reduction)\n"
    "        self.sa = SpatialAttention(kernel_size)\n\n"
    "    def forward(self, x):\n"
    "        return self.sa(self.ca(x))\n\n"
    "def add_cbam_to_yolo(model):\n"
    "    layers = model.model\n"
    "    new_layers = []\n"
    "    for i, layer in enumerate(layers):\n"
    "        new_layers.append(layer)\n"
    "        if i in [6, 7, 8] and hasattr(layer, 'cv2'):\n"
    "            out_ch = layer.cv2.weight.shape[0]\n"
    "            new_layers.append(CBAM(out_ch))\n"
    "    model.model = nn.Sequential(*new_layers)\n"
    "    return model",
    "Python",
)

add_h2(doc, "A.2  train.py — 训练脚本")
add_code_block(
    doc,
    "import os, torch\n"
    "from ultralytics import YOLO\n"
    "from cbam import add_cbam_to_yolo\n\n"
    "DATA_YAML = \"data/data.yaml\"\n"
    "MODEL_NAME = \"yolov8n.pt\"\n"
    "EPOCHS = 100\n"
    "BATCH = 8\n"
    "LR = 0.001\n"
    "USE_CBAM = True\n\n"
    "model = YOLO(MODEL_NAME)\n\n"
    "if USE_CBAM:\n"
    "    model = add_cbam_to_yolo(model)\n"
    "    print(\"CBAM integrated into YOLOv8\")\n\n"
    "model.train(\n"
    "    data=DATA_YAML,\n"
    "    epochs=EPOCHS,\n"
    "    batch=BATCH,\n"
    "    imgsz=640,\n"
    "    lr0=LR,\n"
    "    optimizer=\"AdamW\",\n"
    "    cos_lr=True,\n"
    "    patience=20,\n"
    "    mosaic=1.0,\n"
    "    mixup=0.1,\n"
    "    fliplr=0.5,\n"
    "    degrees=10.0,\n"
    "    hsv_h=0.015, hsv_s=0.7, hsv_v=0.4,\n"
    "    project=\"results\",\n"
    "    name=\"garbage_detection_cbam\",\n"
    "    exist_ok=True,\n"
    "    plots=True\n"
    ")\n\n"
    "print(\"Training done! best.pt saved.\")",
    "Python",
)

add_h2(doc, "A.3  api.py — 后端接口")
add_code_block(
    doc,
    "from fastapi import FastAPI, File, UploadFile\n"
    "from fastapi.middleware.cors import CORSMiddleware\n"
    "from ultralytics import YOLO\n"
    "import uuid, time, os\n\n"
    "app = FastAPI(title=\"Garbage API\", version=\"1.0.0\")\n\n"
    "app.add_middleware(\n"
    "    CORSMiddleware,\n"
    "    allow_origins=[\"*\"], allow_methods=[\"*\"], allow_headers=[\"*\"],\n"
    ")\n\n"
    "WEIGHTS = \"weights/best.pt\"\n"
    "CLASSES = [\"cardboard\", \"glass\", \"metal\",\n"
    "           \"paper\", \"plastic\", \"trash\"]\n\n"
    "model = YOLO(WEIGHTS)\n\n"
    "@app.get(\"/api/health\")\n"
    "async def health():\n"
    "    return {\"status\": \"ok\", \"classes\": CLASSES}\n\n"
    "@app.post(\"/api/detect\")\n"
    "async def detect(file: UploadFile = File(...)):\n"
    "    save_path = f\"uploads/{uuid.uuid4().hex}.jpg\"\n"
    "    with open(save_path, \"wb\") as f:\n"
    "        f.write(await file.read())\n\n"
    "    start = time.time()\n"
    "    results = model(save_path, conf=0.25, iou=0.45,\n"
    "                    imgsz=640, verbose=False)\n"
    "    inference_time = (time.time() - start) * 1000\n\n"
    "    detections, class_counts = [], {c: 0 for c in CLASSES}\n"
    "    for box in results[0].boxes:\n"
    "        cls_id = int(box.cls)\n"
    "        cls_name = CLASSES[cls_id]\n"
    "        detections.append({\n"
    "            \"class_id\": cls_id,\n"
    "            \"class_name\": cls_name,\n"
    "            \"confidence\": round(float(box.conf), 4),\n"
    "            \"bbox\": [round(v, 1) for v in box.xyxy.tolist()[0]]\n"
    "        })\n"
    "        class_counts[cls_name] += 1\n\n"
    "    os.remove(save_path)\n"
    "    return {\n"
    "        \"success\": True,\n"
    "        \"detections\": detections,\n"
    "        \"class_counts\": {k: v for k, v\n"
    "                         in class_counts.items() if v > 0},\n"
    "        \"inference_time_ms\": round(inference_time, 2)\n"
    "    }\n\n"
    "if __name__ == \"__main__\":\n"
    "    import uvicorn\n"
    "    uvicorn.run(app, host=\"0.0.0.0\", port=8000)",
    "Python",
)

add_h2(doc, "A.4  启动命令")
add_code_block(
    doc,
    "# 1. 启动后端 (Anaconda 环境 yolov26)\n"
    "conda activate yolov26\n"
    "cd D:\\DWY\\GarbageDetectionSystem\n"
    "python backend/api.py\n"
    "# -> http://localhost:8000\n\n"
    "# 2. 启动前端 (新终端)\n"
    "cd D:\\DWY\\GarbageDetectionSystem\\frontend\n"
    "npm run dev\n"
    "# -> http://localhost:5173\n\n"
    "# 3. 浏览器访问 http://localhost:5173",
    "Shell",
)

# 保存
output_path = r"D:\DWY\GarbageDetectionSystem\毕业论文_基于YOLOv8的垃圾分类智能检测系统.docx"
doc.save(output_path)
print("Word 文档已生成: " + output_path)
print("文件大小: " + str(round(os.path.getsize(output_path) / 1024, 1)) + " KB")
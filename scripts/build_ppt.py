# -*- coding: utf-8 -*-
"""生成《读懂「山野咖啡」》Vue 3 代码讲解 PPT。"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

ROOT = Path(r"E:\web开发\sishi-shitie")
ASSETS = ROOT / "report-assets"
IMAGES = ROOT / "src" / "assets" / "images"
OUTPUT = Path(r"E:\web开发\山野咖啡-代码讲解.pptx")

# ---------- 设计变量 ----------
SW, SH = 13.333, 7.5
PAPER = RGBColor(0xF3, 0xEE, 0xE4)
PAPER_SOFT = RGBColor(0xFA, 0xF7, 0xF0)
FOREST = RGBColor(0x22, 0x36, 0x2A)
FOREST_DEEP = RGBColor(0x15, 0x24, 0x1B)
INK = RGBColor(0x1C, 0x24, 0x1D)
MUTED = RGBColor(0x77, 0x79, 0x6C)
MUTED_LIGHT = RGBColor(0xB9, 0xB4, 0xA5)
CLAY = RGBColor(0xB3, 0x5F, 0x38)
GOLD = RGBColor(0xC7, 0xA1, 0x65)
LINE = RGBColor(0xD8, 0xCB, 0xB8)
WHITE = RGBColor(0xFF, 0xFD, 0xF8)
CODE_BG = RGBColor(0x1B, 0x24, 0x1D)
CODE_FG = RGBColor(0xE7, 0xE0, 0xD3)
CODE_MUTED = RGBColor(0x8B, 0x9A, 0x86)

SERIF = "宋体"
BODY = "微软雅黑"
MONO = "Consolas"
DISPLAY = "Georgia"

TOTAL = 18

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def style_run(run, size=16, color=INK, font=BODY, bold=False, italic=False, ea_font=None):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rpr, qn("a:ea"))
    ea.set("typeface", ea_font or font)
    cs = rpr.find(qn("a:cs"))
    if cs is None:
        cs = etree.SubElement(rpr, qn("a:cs"))
    cs.set("typeface", font)


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=16,
    color=INK,
    font=BODY,
    bold=False,
    italic=False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line=1.12,
    margins=(0, 0, 0, 0),
    ea_font=None,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line_text in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = line_text
        style_run(run, size, color, font, bold, italic, ea_font=ea_font)
    return box


def add_rule(slide, x, y, w, color=LINE, width=0.8):
    shape = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x + w), Inches(y)
    )
    shape.line.color.rgb = color
    shape.line.width = Pt(width)
    return shape


def add_rect(slide, x, y, w, h, fill, line=None, radius=False, line_width=0.8):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    shape.shadow.inherit = False
    if radius:
        shape.adjustments[0] = 0.08
    return shape


def add_arrow(slide, x, y, w, h, color=CLAY, direction="right"):
    shape_type = MSO_SHAPE.RIGHT_ARROW if direction == "right" else MSO_SHAPE.DOWN_ARROW
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_line_arrow(slide, x1, y1, x2, y2, color=CLAY, width=1.2):
    connector = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    connector.line.color.rgb = color
    connector.line.width = Pt(width)
    ln = connector.line._get_or_add_ln()
    tail = ln.find(qn("a:tailEnd"))
    if tail is None:
        tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return connector


def add_chrome(slide, idx, dark=False):
    fg = GOLD if dark else CLAY
    soft = RGBColor(0xC8, 0xC1, 0xB1) if dark else MUTED
    rule = RGBColor(0x42, 0x58, 0x47) if dark else LINE
    add_text(slide, "SAN WILD / CODE WALKTHROUGH", 0.75, 0.33, 5.5, 0.2, 7.5, fg, MONO, bold=True)
    add_text(slide, f"{idx:02d} / {TOTAL:02d}", 11.85, 0.33, 0.7, 0.2, 7.5, soft, MONO, align=PP_ALIGN.RIGHT)
    add_rule(slide, 0.75, 7.06, 11.83, rule, 0.7)
    add_text(slide, "山野咖啡  /  Vue 3 代码讲解", 0.75, 7.14, 6.0, 0.2, 7.5, soft)
    add_text(slide, "READ THE CODE, NOT THE MAGIC", 8.2, 7.14, 4.38, 0.2, 6.5, soft, MONO, align=PP_ALIGN.RIGHT)


def content_slide(kicker, title, idx, dark=False, title_size=35):
    slide = prs.slides.add_slide(BLANK)
    set_bg(slide, FOREST if dark else PAPER)
    if dark:
        ring = slide.shapes.add_shape(
            MSO_SHAPE.OVAL, Inches(10.4), Inches(-1.7), Inches(4.7), Inches(4.7)
        )
        ring.fill.background()
        ring.line.color.rgb = RGBColor(0x35, 0x4A, 0x3B)
        ring.line.width = Pt(0.8)
        ring.shadow.inherit = False

    add_text(slide, kicker, 0.75, 0.72, 10.6, 0.2, 8, GOLD if dark else CLAY, MONO, bold=True)
    add_text(
        slide,
        title,
        0.75,
        1.02,
        11.75,
        1.0,
        title_size,
        PAPER_SOFT if dark else INK,
        SERIF,
        line=0.98,
    )
    add_chrome(slide, idx, dark)
    return slide


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_cover(path, x, y, w, h):
    slide = prs.slides[-1]
    iw, ih = Image.open(path).size
    target = w / h
    img_ratio = iw / ih
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if img_ratio > target:
        crop = (1 - target / img_ratio) / 2
        pic.crop_left = crop
        pic.crop_right = crop
    else:
        crop = (1 - img_ratio / target) / 2
        pic.crop_top = crop
        pic.crop_bottom = crop
    return pic


def add_image_fit(slide, path, x, y, w, h, pad=0.08, panel=True, dark=False):
    if panel:
        add_rect(slide, x, y, w, h, WHITE, RGBColor(0xD5, 0xC9, 0xB7), line_width=0.8)
    iw, ih = Image.open(path).size
    avail_w = w - 2 * pad
    avail_h = h - 2 * pad
    scale = min(avail_w / iw, avail_h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2
    py = y + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))
    return px, py, pw, ph


def code_card(slide, x, y, w, h, title, code, size=11.2, dark=True):
    add_rect(slide, x, y, w, h, CODE_BG, RGBColor(0x35, 0x48, 0x3A), radius=True, line_width=0.8)
    add_text(slide, title, x + 0.2, y + 0.15, w - 0.4, 0.2, 7.2, GOLD, MONO, bold=True)
    add_rule(slide, x + 0.2, y + 0.43, w - 0.4, RGBColor(0x3E, 0x51, 0x42), 0.6)
    box = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.55), Inches(w - 0.4), Inches(h - 0.65))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(code.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        p.line_spacing = 1.0
        run = p.add_run()
        run.text = line if line else " "
        stripped = line.strip()
        color = CODE_MUTED if stripped.startswith(("//", "#", "<!--")) else CODE_FG
        style_run(run, size, color, MONO, ea_font=BODY)
    return box


def add_tag(slide, text, x, y, w, fill=WHITE, fg=INK, line=LINE, size=9):
    add_rect(slide, x, y, w, 0.32, fill, line, radius=True, line_width=0.6)
    add_text(slide, text, x + 0.12, y + 0.055, w - 0.24, 0.2, size, fg, BODY, align=PP_ALIGN.CENTER)


def add_bullet(slide, x, y, num, title, text, width=4.4, dark=False):
    add_text(slide, num, x, y, 0.45, 0.25, 8.5, GOLD if dark else CLAY, MONO, bold=True)
    add_text(slide, title, x + 0.45, y - 0.03, width - 0.45, 0.3, 17, PAPER_SOFT if dark else INK, BODY, bold=True)
    add_text(slide, text, x + 0.45, y + 0.3, width - 0.45, 0.45, 10.2, MUTED_LIGHT if dark else MUTED, BODY, line=1.35)


# ============================================================
# 01 封面
# ============================================================
slide = prs.slides.add_slide(BLANK)
set_bg(slide, FOREST_DEEP)
add_rect(slide, 0, 0, 7.42, SH, FOREST_DEEP)
add_cover(IMAGES / "hero-cup.jpg", 7.42, 0, 5.92, SH)
add_rect(slide, 7.42, 0, 0.05, SH, GOLD)

# 品牌印记
add_rect(slide, 0.78, 0.55, 0.55, 0.55, FOREST_DEEP, PAPER, line_width=0.8)
add_text(slide, "山野", 0.78, 0.72, 0.55, 0.2, 8, PAPER, SERIF, align=PP_ALIGN.CENTER)
add_text(slide, "SAN WILD COFFEE", 1.48, 0.65, 2.6, 0.18, 8.5, PAPER_SOFT, DISPLAY)
add_text(slide, "COFFEE · CODE · NOTES", 1.48, 0.84, 2.6, 0.18, 6.5, MUTED_LIGHT, MONO)

add_text(slide, "CODE WALKTHROUGH / VUE 3", 0.8, 1.75, 5.5, 0.2, 8, GOLD, MONO, bold=True)
add_text(slide, "读懂\n「山野咖啡」", 0.76, 2.05, 5.8, 2.1, 47, PAPER_SOFT, SERIF, line=1.0)
add_text(slide, "从一个真实项目，理解页面、数据与状态", 0.82, 4.28, 5.8, 0.3, 16, RGBColor(0xC8, 0xC1, 0xB1), BODY)
add_rule(slide, 0.82, 4.76, 5.45, RGBColor(0x50, 0x65, 0x53), 0.8)
add_text(slide, "7 个页面  /  32 个单文件组件  /  1 条完整点单链路", 0.82, 4.96, 6.2, 0.25, 9, GOLD, MONO)
add_text(slide, "把山野的风，装进一杯咖啡。", 0.82, 6.42, 5.4, 0.3, 11, MUTED_LIGHT, SERIF, italic=True)
add_text(slide, "01 / 18", 0.82, 6.95, 2.0, 0.2, 7.5, MUTED_LIGHT, MONO)
add_text(slide, "SAN WILD / 2026", 10.05, 7.1, 2.8, 0.2, 7, PAPER, MONO, align=PP_ALIGN.RIGHT)
add_notes(
    slide,
    "开场先不要报技术栈。先告诉大家：这是一个能真实点单的咖啡网站，今天要做的是把它的代码拆开。"
    "用一句话建立预期：不讲完所有代码，只讲清楚三条线——页面怎么来、数据怎么流、状态怎么共享。"
)

# ============================================================
# 02 先看成品
# ============================================================
slide = content_slide("THE PRODUCT / 先看成品", "先别读代码：\n看用户走一遍", 2, title_size=33)
add_bullet(slide, 0.82, 2.45, "01", "看菜单", "分类、搜索、排序；点开一杯咖啡。", 4.6)
add_bullet(slide, 0.82, 3.2, "02", "定制一杯", "杯型、温度、甜度、加料；价格实时变化。", 4.6)
add_bullet(slide, 0.82, 3.95, "03", "加入购物车", "抽屉自动打开；页头徽标同步更新。", 4.6)
add_bullet(slide, 0.82, 4.7, "04", "取餐下单", "选门店、填信息、校验、生成取餐码。", 4.6)
add_text(slide, "一条主线，贯穿整份代码", 0.82, 5.55, 4.8, 0.25, 9, CLAY, MONO)
add_text(slide, "浏览  →  定制  →  加购  →  结算  →  下单", 0.82, 5.85, 4.9, 0.32, 12, INK, SERIF, bold=True)
add_image_fit(slide, ASSETS / "01-home.png", 5.88, 1.68, 6.7, 4.75, pad=0.09)
add_text(slide, "图 1  /  首页：品牌、本季精选、产地与门店入口", 5.9, 6.55, 6.6, 0.2, 8, MUTED, MONO)
add_notes(
    slide,
    "如果现场演示，按这四步走：菜单 → 定制 → 加购 → 下单。每一步只观察一个变化，不要急着打开代码。"
    "这一页的目的，是让听众先有用户可以感知的业务地图；后面每讲一个技术点，都能回到这条路线。"
)

# ============================================================
# 03 Vue 心智模型
# ============================================================
slide = content_slide("MENTAL MODEL / 心智模型", "Vue 只做三件事", 3, title_size=38)
cards = [
    ("状态", "STATE", "咖啡列表、筛选条件、购物车 items", "ref / reactive"),
    ("模板", "TEMPLATE", "把状态画成用户看得见的页面", "template / v-for"),
    ("事件", "EVENT", "点击按钮，产生新的状态", "@click / emit"),
]
for i, (title, en, desc, tech) in enumerate(cards):
    x = 0.82 + i * 3.82
    add_rect(slide, x, 2.0, 3.34, 2.25, PAPER_SOFT, LINE, line_width=0.8)
    add_text(slide, en, x + 0.22, 2.17, 1.8, 0.2, 7, CLAY, MONO, bold=True)
    add_text(slide, title, x + 0.22, 2.42, 2.7, 0.42, 28, INK, SERIF)
    add_text(slide, desc, x + 0.22, 2.98, 2.9, 0.5, 10.5, MUTED, BODY, line=1.35)
    add_text(slide, tech, x + 0.22, 3.72, 2.9, 0.2, 8, CLAY, MONO)
    if i < 2:
        add_arrow(slide, x + 3.46, 2.83, 0.24, 0.28, CLAY)

add_rect(slide, 0.82, 4.72, 11.72, 1.0, FOREST, None, radius=True)
add_text(slide, "状态变化  →  模板自动重新渲染  →  你看到新的页面", 1.08, 5.02, 8.9, 0.35, 17, PAPER_SOFT, SERIF)
add_text(slide, "不要手动找 DOM；先问：数据在哪里？谁改了它？", 1.08, 5.42, 9.8, 0.2, 9, GOLD, MONO)
add_text(slide, "先记住这一句：页面不是被“改”出来的，是被状态“推导”出来的。", 0.82, 6.45, 11.4, 0.3, 12, CLAY, SERIF, italic=True)
add_notes(
    slide,
    "用三张卡片建立最小模型：状态、模板、事件。状态是咖啡列表和购物车，模板负责画出来，事件是用户点击后修改状态。"
    "强调这句话：不要手动操作 DOM。你改的是数据，Vue 负责把变化同步到页面。"
)

# ============================================================
# 04 一个 SFC
# ============================================================
slide = content_slide("THE ATOM / 单文件组件", "一个 .vue 文件，就是三块拼图", 4, title_size=34)
code = """<script setup>
import { ref, computed } from 'vue'

const qty = ref(1)
const price = computed(() => qty.value * 32)

function add() {
  qty.value++
}
</script>

<template>
  <button @click="add">+</button>
  <p>合计 ¥{{ price }}</p>
</template>

<style scoped>
button { border-radius: 999px; }
</style>"""
code_card(slide, 0.82, 1.62, 7.15, 5.05, "src/components/QuantityStepper.vue  /  结构简化", code, size=10.4)

blocks = [
    ("01", "<script setup>", "逻辑", "数据、计算属性、事件函数都写在这里。"),
    ("02", "<template>", "结构", "用插值、指令把状态映射成界面。"),
    ("03", "<style scoped>", "样式", "scoped 让样式只作用于当前组件。"),
]
for i, (num, tag, title, desc) in enumerate(blocks):
    y = 1.7 + i * 1.62
    add_text(slide, num, 8.33, y, 0.4, 0.2, 8, CLAY, MONO)
    add_text(slide, tag, 8.75, y - 0.02, 4.0, 0.25, 10.5, CLAY, MONO, bold=True)
    add_text(slide, title, 8.75, y + 0.27, 1.3, 0.3, 19, INK, SERIF)
    add_text(slide, desc, 8.75, y + 0.64, 3.75, 0.4, 9.5, MUTED, BODY, line=1.35)
    if i < 2:
        add_rule(slide, 8.33, y + 1.28, 4.05, LINE, 0.6)
add_text(slide, "SFC = Single-File Component：逻辑、结构、样式放在一个文件里，但职责仍然分开。", 0.82, 6.82, 11.7, 0.2, 8.5, MUTED, MONO)
add_notes(
    slide,
    "这一页是零基础的关键：一个 .vue 文件分成 script、template、style 三块。可以把它类比成一个人的大脑、外貌和穿着。"
    "重点解释 template 里的 {{ price }} 不是字符串拼接，而是响应式插值；qty 一变，price 和页面一起变。"
)

# ============================================================
# 05 项目地图
# ============================================================
slide = content_slide("PROJECT MAP / 目录", "项目地图：先认路，再读代码", 5, title_size=35)
tree = """src/
├─ views/        7 个页面
├─ components/   23 个复用组件
├─ stores/       cart / favorites / ui
├─ data/         products / beans / stores
├─ router/       URL → 页面
├─ composables/  useLocalStorage
├─ directives/   v-reveal
└─ App.vue       全局骨架"""
code_card(slide, 0.82, 1.62, 5.25, 4.85, "PROJECT STRUCTURE", tree, size=11.2)

map_cards = [
    ("views/", "页面层", "一个 URL 对应一个页面组件", "Home / Menu / Beans / Stores"),
    ("components/", "组件层", "按钮、卡片、弹窗、表单", "可复用、可独立理解"),
    ("stores/", "状态层", "跨页面共享的购物车与收藏", "Pinia + computed"),
    ("data/", "内容层", "菜单、豆单、门店的静态数据", "改内容不改视图"),
]
for i, (tag, title, desc, sub) in enumerate(map_cards):
    col, row = i % 2, i // 2
    x = 6.42 + col * 3.02
    y = 1.65 + row * 2.38
    add_rect(slide, x, y, 2.83, 2.04, PAPER_SOFT, LINE, line_width=0.7)
    add_text(slide, tag, x + 0.2, y + 0.17, 2.4, 0.2, 8, CLAY, MONO, bold=True)
    add_text(slide, title, x + 0.2, y + 0.46, 2.4, 0.3, 18, INK, SERIF)
    add_text(slide, desc, x + 0.2, y + 0.88, 2.4, 0.55, 9.2, MUTED, BODY, line=1.35)
    add_text(slide, sub, x + 0.2, y + 1.65, 2.4, 0.2, 6.8, CLAY, MONO)
add_text(slide, "23 个可复用组件 + 8 个页面组件 + App.vue = 32 个 SFC", 0.82, 6.78, 8.5, 0.2, 8.5, MUTED, MONO)
add_notes(
    slide,
    "先带大家认五个目录：views 页面、components 组件、stores 状态、data 数据、router 路由。"
    "强调项目不是按文件类型乱放，而是按职责分层；读代码时先判断它在哪一层，理解成本会低很多。"
)

# ============================================================
# 06 启动链路
# ============================================================
slide = content_slide("BOOTSTRAP / 启动", "启动：应用是怎么被组装出来的", 6, dark=True, title_size=33)
steps = ["index.html\n#app", "main.js\n入口", "createApp\n(App)", ".use(...)\n插件", "mount\n('#app')"]
for i, step in enumerate(steps):
    x = 0.82 + i * 2.38
    add_rect(slide, x, 1.72, 2.05, 1.15, RGBColor(0x2B, 0x42, 0x33), RGBColor(0x4A, 0x60, 0x50), line_width=0.7)
    add_text(slide, step, x + 0.15, 1.9, 1.75, 0.7, 13, PAPER_SOFT, MONO, align=PP_ALIGN.CENTER, line=1.25)
    if i < 4:
        add_arrow(slide, x + 2.1, 2.17, 0.2, 0.23, GOLD)
code = """const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(appPlugin)

app.mount('#app')"""
code_card(slide, 0.82, 3.35, 5.95, 2.55, "src/main.js", code, size=12)
add_text(slide, "三个 use，各自解决一件事", 7.22, 3.42, 5.1, 0.3, 17, PAPER_SOFT, SERIF)
for i, (tag, text) in enumerate(
    [
        ("Pinia", "全局状态：购物车、收藏、Toast"),
        ("Vue Router", "URL 与页面组件的映射"),
        ("appPlugin", "v-reveal 指令、品牌注入、全局方法"),
    ]
):
    y = 3.9 + i * 0.66
    add_text(slide, tag, 7.22, y, 1.25, 0.22, 8.5, GOLD, MONO, bold=True)
    add_text(slide, text, 8.48, y, 4.0, 0.22, 9.5, MUTED_LIGHT, BODY)
add_text(slide, "main.js 只执行一次；之后由 Router 决定渲染哪个页面，由组件接管交互。", 0.82, 6.35, 11.3, 0.3, 10.5, GOLD, SERIF, italic=True)
add_notes(
    slide,
    "把启动过程讲成装配一台机器：index.html 提供挂载点，main.js 创建应用，依次装上 Pinia、Router 和插件，最后 mount。"
    "提醒大家：main.js 只执行一次；页面切换不是重新启动应用，而是 Router 换掉 RouterView 里的组件。"
)

# ============================================================
# 07 路由
# ============================================================
slide = content_slide("ROUTING / 路由", "路由：URL 是页面的门牌号", 7, title_size=36)
route_code = """{
  path: '/beans/:id',
  name: 'bean-detail',
  component: () => import(
    '@/views/BeanDetailView.vue'
  )
}"""
code_card(slide, 0.82, 1.62, 6.0, 2.45, "src/router/index.js  /  动态路由", route_code, size=11.2)
routes = [
    ("/", "HomeView"),
    ("/menu", "MenuView"),
    ("/beans", "BeansView"),
    ("/beans/:id", "BeanDetailView"),
    ("/stores", "StoresView"),
    ("/cart", "CartView"),
    ("/about", "AboutView"),
]
for i, (path, comp) in enumerate(routes):
    y = 1.6 + i * 0.49
    add_text(slide, path, 7.1, y, 2.0, 0.2, 9, CLAY if i == 3 else INK, MONO, bold=(i == 3))
    add_text(slide, "→", 9.16, y, 0.3, 0.2, 9, MUTED, MONO)
    add_text(slide, comp, 9.55, y, 2.9, 0.2, 9, INK if i == 3 else MUTED, MONO, bold=(i == 3))
    add_rule(slide, 7.1, y + 0.32, 5.35, RGBColor(0xE0, 0xD7, 0xC7), 0.5)
add_text(slide, "URL → Router → 页面组件", 0.82, 4.48, 5.4, 0.35, 17, INK, SERIF)
add_text(slide, "访问 /beans/yirgacheffe 时，route.params.id = 'yirgacheffe'。", 0.82, 4.92, 6.1, 0.45, 9.4, MUTED, BODY, line=1.4)
add_text(slide, "懒加载：访问时才下载页面代码；直接刷新子路由，靠 Netlify 回退到 index.html。", 0.82, 6.63, 11.3, 0.2, 8.5, MUTED, MONO)
add_notes(
    slide,
    "这一页只讲两件事：URL 怎么找到组件，动态参数怎么传进去。把 /beans/yirgacheffe 念出来，指出 :id 就是 yirgacheffe。"
    "顺带解释懒加载和 404：静态托管平台没有文件时会 404，所以项目里用 _redirects 把所有路径回退到 index.html。"
)

# ============================================================
# 08 App shell
# ============================================================
slide = content_slide("THE SHELL / 全局骨架", "App.vue：网站不动的骨架", 8, title_size=36)
add_rect(slide, 0.82, 1.62, 6.3, 0.62, FOREST, None, radius=True)
add_text(slide, "AppHeader  /  固定导航、购物车徽标", 1.02, 1.78, 5.7, 0.2, 9.5, PAPER_SOFT, BODY)
add_rect(slide, 0.82, 2.38, 6.3, 2.35, PAPER_SOFT, LINE, line_width=0.8)
add_text(slide, "RouterView", 1.04, 2.57, 2.4, 0.3, 22, INK, SERIF)
add_text(slide, "当前 URL 对应的页面组件", 1.04, 2.93, 3.6, 0.2, 9, MUTED, BODY)
for i, label in enumerate(["Home", "Menu", "Beans", "Stores", "Cart", "About"]):
    x = 1.05 + (i % 3) * 1.9
    y = 3.35 + (i // 3) * 0.55
    add_tag(slide, label, x, y, 1.55, fill=WHITE, fg=MUTED, line=LINE, size=7.5)
add_rect(slide, 0.82, 4.9, 6.3, 0.55, FOREST, None, radius=True)
add_text(slide, "AppFooter  /  品牌信息、导航与订阅", 1.02, 5.04, 5.7, 0.2, 9, PAPER_SOFT, BODY)
for i, label in enumerate(["CartDrawer", "ToastStack", "ScrollProgress"]):
    add_text(slide, "＋ " + label, 7.4 + (i % 2) * 2.55, 1.45 + (i // 2) * 0.37, 2.5, 0.2, 8, CLAY, MONO)
code = """<RouterView v-slot="{ Component, route }">
  <Transition name="page" mode="out-in">
    <KeepAlive :include="['MenuView']">
      <component :is="Component"
        :key="route.name" />
    </KeepAlive>
  </Transition>
</RouterView>"""
code_card(slide, 7.38, 2.0, 5.1, 3.35, "src/App.vue  /  页面出口", code, size=8.8)
add_text(slide, "KeepAlive 只缓存菜单页；离开再回来，筛选条件还在。", 7.4, 5.62, 4.95, 0.55, 9.2, INK, BODY, line=1.4)
add_text(slide, "Transition 负责页面切换的淡入淡出。", 7.4, 6.2, 4.9, 0.2, 8, MUTED, MONO)
add_notes(
    slide,
    "App.vue 是整站骨架：上面 Header，中间 RouterView，下面 Footer，另外挂三个全局浮层。"
    "RouterView 的插槽写法让大家看到：页面组件是动态传入的。KeepAlive 只缓存 MenuView，这是设计选择，不是所有页面都缓存。"
)

# ============================================================
# 09 数据
# ============================================================
slide = content_slide("DATA / 数据", "数据：页面内容从哪里来？", 9, title_size=37)
product_code = """{
  id: 'cloud-cold-brew',
  name: '云雾冷萃',
  category: 'black',
  price: 32,
  flavor: ['黑巧', '榛子', '红糖'],
  options: drinkOptions()
}"""
code_card(slide, 0.82, 1.62, 6.55, 3.45, "src/data/products.js  /  一个商品对象", product_code, size=10.8)

sources = [
    ("products.js", "10", "饮品 / 甜点", "菜单、商品定制、购物车"),
    ("beans.js", "5", "单一产地豆", "豆单、详情页、冲煮计算器"),
    ("stores.js", "3", "门店", "地图、营业状态、预约"),
]
for i, (file, count, type_label, use) in enumerate(sources):
    y = 1.65 + i * 1.34
    add_text(slide, file, 7.85, y, 2.6, 0.22, 9, CLAY, MONO, bold=True)
    add_text(slide, count, 10.7, y - 0.08, 0.7, 0.3, 24, INK, DISPLAY)
    add_text(slide, type_label, 11.45, y + 0.03, 1.1, 0.2, 8, MUTED, BODY)
    add_text(slide, use, 7.85, y + 0.28, 4.6, 0.2, 9.2, MUTED, BODY)
    add_rule(slide, 7.85, y + 0.72, 4.6, LINE, 0.5)
add_text(slide, "数据与视图分离", 0.82, 5.5, 4.4, 0.3, 18, INK, SERIF)
add_text(slide, "新增一款咖啡，只改 products.js；菜单、筛选、购物车会自动适配。", 0.82, 5.9, 6.0, 0.55, 10.2, MUTED, BODY, line=1.4)
add_text(slide, "id 是身份，price 是基础价，options 决定可定制项。", 7.85, 6.56, 4.7, 0.2, 8, MUTED, MONO)
add_notes(
    slide,
    "这一页解释“内容从哪来”。products.js 里每个对象就是一个商品；id 是唯一身份，price 是基础价格，options 是可选规格。"
    "让大家看到数据和视图是分离的：新增一杯咖啡，不需要改菜单页的 HTML，只需要在数据里加一项。"
)

# ============================================================
# 10 菜单筛选
# ============================================================
slide = content_slide("COMPUTED / 派生数据", "菜单：筛选结果是算出来的", 10, title_size=35)
filter_code = """const filteredProducts = computed(() => {
  const list = products.filter(p =>
    (category.value === 'all' ||
      p.category === category.value) &&
    (!keyword.value ||
      p.name.includes(keyword.value))
  )
  if (sort.value === 'price-asc')
    return [...list].sort((a, b) => a.price - b.price)
  return list // 其余排序略
})"""
code_card(slide, 0.82, 1.62, 6.55, 3.75, "src/views/MenuView.vue  /  结构简化", filter_code, size=9.7)
add_text(slide, "三个输入", 7.62, 1.66, 2.0, 0.2, 8, CLAY, MONO, bold=True)
inputs = [("分类", "category"), ("搜索词", "keyword"), ("排序", "sort")]
for i, (label, var) in enumerate(inputs):
    y = 1.98 + i * 0.52
    add_tag(slide, label, 7.62, y, 0.78, fill=WHITE, fg=INK, line=LINE, size=8)
    add_text(slide, var, 8.55, y + 0.05, 1.4, 0.2, 8, MUTED, MONO)
add_arrow(slide, 9.04, 3.62, 0.34, 0.26, CLAY, "down")
add_rect(slide, 7.62, 3.98, 2.4, 0.7, FOREST, None, radius=True)
add_text(slide, "computed", 7.76, 4.16, 2.1, 0.2, 10, PAPER_SOFT, MONO, align=PP_ALIGN.CENTER)
add_text(slide, "filteredProducts", 7.62, 4.78, 2.6, 0.2, 7.5, CLAY, MONO)
add_arrow(slide, 10.22, 3.62, 0.28, 0.26, CLAY, "right")
for i in range(6):
    x = 10.55 + (i % 3) * 0.62
    y = 3.92 + (i // 3) * 0.72
    add_rect(slide, x, y, 0.48, 0.52, PAPER_SOFT, LINE, line_width=0.5)
add_text(slide, "商品网格", 10.55, 5.55, 1.9, 0.2, 8, MUTED, MONO)
add_text(slide, "computed 会缓存：输入不变，就不会重复计算。", 0.82, 5.68, 6.4, 0.3, 11.5, INK, SERIF)
add_text(slide, "watch 负责把筛选条件同步到 URL；按 / 可以直接聚焦搜索框。", 0.82, 6.17, 9.6, 0.3, 9, MUTED, BODY)
add_notes(
    slide,
    "不要把筛选讲成数组 API 教学，重点讲输入和输出：category、keyword、sort 是输入，filteredProducts 是输出。"
    "computed 会自动追踪依赖；输入不变就复用缓存。watch 只负责副作用——把条件写进 URL，方便刷新和分享。"
)

# ============================================================
# 11 商品弹窗
# ============================================================
slide = content_slide("PROPS & COMPUTED / 组件通信", "定制弹窗：价格自己会变", 11, dark=True, title_size=35)
add_image_fit(slide, ASSETS / "02-modal.png", 0.82, 1.58, 6.05, 4.68, pad=0.07)
price_code = """const unitPrice = computed(() =>
  props.product.price +
  selectedOptions.value.reduce(
    (sum, o) => sum + o.delta, 0
  )
)

const totalPrice = computed(() =>
  unitPrice.value * qty.value
)"""
code_card(slide, 7.12, 1.58, 5.4, 3.0, "src/components/ProductModal.vue", price_code, size=8.7)
notes = [
    ("props", "商品从父组件传进来"),
    ("reactive", "selected 记录当前选项"),
    ("emit", "关闭弹窗，通知父组件"),
]
for i, (tag, text) in enumerate(notes):
    y = 4.8 + i * 0.48
    add_text(slide, tag, 7.12, y, 0.95, 0.2, 8, GOLD, MONO, bold=True)
    add_text(slide, text, 8.1, y, 3.9, 0.2, 9, MUTED_LIGHT, BODY)
add_text(slide, "没有一行代码直接改 ¥ 数字；只改 selected，价格自己重算。", 7.12, 6.35, 5.4, 0.4, 9.5, GOLD, SERIF, italic=True)
add_notes(
    slide,
    "这是最适合讲组件通信的一页：父组件用 props 把 product 传进来，子组件用 selected 记录选择，用 emit 通知父组件关闭。"
    "把价格公式讲清楚：基础价 + 所有加价项，再乘数量。强调没有任何 DOM 操作，价格是 computed 推导出来的。"
)

# ============================================================
# 12 Pinia 购物车
# ============================================================
slide = content_slide("PINIA / 全局状态", "购物车：一只共享抽屉", 12, title_size=36)
# 数据流图
add_text(slide, "写入方", 0.84, 1.58, 1.0, 0.2, 7, CLAY, MONO)
for i, label in enumerate(["ProductModal", "BeanDetail"]):
    add_rect(slide, 0.84, 1.88 + i * 0.57, 1.45, 0.43, PAPER_SOFT, LINE, radius=True, line_width=0.6)
    add_text(slide, label, 0.93, 1.99 + i * 0.57, 1.3, 0.2, 7.6, INK, MONO)
add_text(slide, "共享状态", 4.55, 1.58, 1.2, 0.2, 7, CLAY, MONO)
add_rect(slide, 4.54, 1.82, 3.95, 0.92, FOREST, None, radius=True)
add_text(slide, "useCartStore()", 4.74, 1.97, 3.5, 0.25, 14, PAPER_SOFT, MONO)
add_text(slide, "items · count · subtotal · addItem", 4.74, 2.37, 3.6, 0.2, 7.2, GOLD, MONO)
add_text(slide, "读取方", 8.95, 1.58, 1.0, 0.2, 7, CLAY, MONO)
for i, label in enumerate(["Header badge", "CartDrawer", "OrderSummary"]):
    add_rect(slide, 8.95, 1.86 + i * 0.42, 2.4, 0.33, PAPER_SOFT, LINE, radius=True, line_width=0.5)
    add_text(slide, label, 9.06, 1.93 + i * 0.42, 2.1, 0.2, 7, INK, MONO)
add_arrow(slide, 2.38, 2.12, 2.05, 0.17, CLAY)
add_arrow(slide, 8.44, 2.06, 0.36, 0.16, CLAY)
add_text(slide, "同一份 items，投影到三个界面", 8.95, 3.34, 3.2, 0.2, 8, MUTED, BODY)

cart_code = """const items = useLocalStorage('sanwild-cart-v1', [])
const count = computed(() =>
  items.value.reduce((sum, i) => sum + i.qty, 0)
)

function addItem({ product, options, unitPrice, qty }) {
  const signature = [product.id,
    ...options.map(o => `${o.key}:${o.value}`)
  ].join('|')
  const existing = items.value.find(i => i.id === signature)
  if (existing) existing.qty += qty
  else items.value.push({ id: signature, productId: product.id, unitPrice, qty, options })
}"""
code_card(slide, 0.82, 3.75, 11.72, 2.65, "src/stores/cart.js  /  唯一数据源", cart_code, size=8.6)
add_text(slide, "相同配置合并数量，不同配置新增一行；页头、抽屉和结算页都读同一个 store。", 0.82, 6.58, 11.4, 0.22, 8.5, MUTED, MONO)
add_notes(
    slide,
    "Pinia 不需要讲成很抽象的概念，就说它是一只大家都能打开的抽屉。ProductModal 往里放，Header、Drawer、OrderSummary 都从里面读。"
    "重点讲签名：商品 id 加选项拼成唯一 key，所以“大杯冰”和“标准杯热”不会错误合并。"
)

# ============================================================
# 13 持久化
# ============================================================
slide = content_slide("PERSISTENCE / 持久化", "刷新不丢：状态写进浏览器", 13, title_size=34)
persist_code = """const state = ref(read())

watch(state, value => {
  localStorage.setItem(
    key, JSON.stringify(value)
  )
}, { deep: true })

return state"""
code_card(slide, 0.82, 1.62, 6.55, 3.5, "src/composables/useLocalStorage.js", persist_code, size=10.2)
# 右侧流程
flow = [("localStorage", "读取"), ("ref", "响应式状态"), ("组件", "渲染页面"), ("watch(deep)", "写回浏览器")]
for i, (title, desc) in enumerate(flow):
    y = 1.68 + i * 0.92
    add_rect(slide, 7.8, y, 2.3, 0.5, PAPER_SOFT, LINE, radius=True, line_width=0.6)
    add_text(slide, title, 7.95, y + 0.1, 2.0, 0.2, 9, INK, MONO, bold=True)
    add_text(slide, desc, 10.2, y + 0.1, 1.9, 0.2, 7.5, MUTED, BODY)
    if i < 3:
        add_arrow(slide, 8.85, y + 0.53, 0.22, 0.28, CLAY, "down")
# 闭合回路：watch 写回 localStorage，下一次打开再读取
add_rule(slide, 7.52, 4.84, 0.28, CLAY, 1.0)
add_line_arrow(slide, 7.52, 4.84, 7.52, 2.02, CLAY, 1.0)
add_text(slide, "读取时 try/catch；隐私模式下静默降级；这不是后端数据库。", 0.82, 5.55, 7.0, 0.4, 10.2, INK, SERIF, italic=True)
add_text(slide, "购物车、收藏都复用它；刷新页面，数据还在。", 0.82, 6.05, 7.2, 0.25, 9, MUTED, BODY)
add_text(slide, "跨设备不同步", 7.8, 5.62, 2.2, 0.2, 8, CLAY, MONO, bold=True)
add_text(slide, "localStorage 只属于当前浏览器。", 7.8, 5.92, 3.9, 0.2, 8, MUTED, BODY)
add_notes(
    slide,
    "很多人会问刷新为什么购物车还在。答案不是后端，而是 localStorage。useLocalStorage 读取时容错，deep watch 写回。"
    "一定要说明边界：它只存在当前浏览器，不清空、不同步；真实的订单系统必须接后端。"
)

# ============================================================
# 14 完整链路
# ============================================================
slide = content_slide("END TO END / 全链路", "从点击，到取餐码", 14, dark=True, title_size=38)
steps = [
    ("01", "选规格"),
    ("02", "addItem"),
    ("03", "Pinia items"),
    ("04", "computed"),
    ("05", "视图同步"),
    ("06", "localStorage"),
]
for i, (num, label) in enumerate(steps):
    x = 0.82 + i * 1.94
    add_rect(slide, x, 1.68, 1.72, 0.9, RGBColor(0x2B, 0x42, 0x33), RGBColor(0x4A, 0x60, 0x50), radius=True, line_width=0.6)
    add_text(slide, num, x + 0.12, 1.8, 0.4, 0.2, 7, GOLD, MONO)
    add_text(slide, label, x + 0.12, 2.07, 1.5, 0.2, 9.5, PAPER_SOFT, BODY)
    if i < 5:
        add_arrow(slide, x + 1.76, 2.0, 0.15, 0.2, GOLD)

add_text(slide, "结算 / 三个步骤", 0.82, 3.1, 3.0, 0.25, 9, GOLD, MONO)
checkout = ["01  购物车：修改数量、使用优惠码", "02  取餐信息：门店、时间、称呼、手机号", "03  完成：生成订单号、取餐码，清空购物车"]
for i, text in enumerate(checkout):
    add_text(slide, text, 0.82, 3.48 + i * 0.48, 6.4, 0.25, 9.3, MUTED_LIGHT, BODY)
add_text(slide, "校验：称呼 ≥ 2 字、手机号 11 位、门店和时间必选。", 0.82, 5.1, 5.8, 0.22, 8, GOLD, MONO)
add_image_fit(slide, ASSETS / "05-success.png", 7.25, 3.14, 5.3, 3.15, pad=0.06)
add_text(slide, "下单成功 / 小票与取餐码", 7.28, 6.42, 5.1, 0.2, 7.5, MUTED_LIGHT, MONO)
add_text(slide, "你只改 state；Vue 把变化送到每一个订阅者。", 0.82, 6.55, 6.4, 0.35, 11, GOLD, SERIF, italic=True)
add_notes(
    slide,
    "这一页把整条链路收束起来：从选规格到 localStorage，再进入结算三步。可以现场按这个顺序演示。"
    "强调最后一句：用户只触发一次点击，后面是状态、computed 和多个视图自动联动。"
)

# ============================================================
# 15 其他页面
# ============================================================
slide = content_slide("MORE PAGES / 补全", "另外三个页面，补全了整个作品", 15, title_size=33)
pages = [
    ("01", "豆单 / 详情", "动态路由、收藏、冲煮计算器", ASSETS / "03-beans.png"),
    ("02", "门店 / 预约", "SVG 地图、营业状态、表单校验", ASSETS / "04-stores.png"),
    ("03", "关于 / 代码", "技术地图、数据流、知识覆盖", ASSETS / "06-about.png"),
]
for i, (num, title, desc, image) in enumerate(pages):
    x = 0.82 + i * 3.95
    add_text(slide, num, x, 1.62, 0.35, 0.2, 8, CLAY, MONO)
    add_text(slide, title, x, 1.88, 3.5, 0.3, 19, INK, SERIF)
    add_text(slide, desc, x, 2.27, 3.5, 0.22, 8.5, MUTED, BODY)
    add_image_fit(slide, image, x, 2.72, 3.62, 2.55, pad=0.06)
add_text(slide, "每个页面至少绑定一个新知识点：动态参数、表单校验、组合式函数。", 0.82, 6.25, 11.5, 0.3, 11.5, CLAY, SERIF, italic=True)
add_text(slide, "它们让作品从“一个菜单页”变成“一个完整网站”。", 0.82, 6.68, 11.5, 0.2, 8.5, MUTED, MONO)
add_notes(
    slide,
    "当主线讲完后，用这一页快速扫过其他页面，避免每一页都平均用力。"
    "指出每个页面都承担一个额外知识点：豆单动态路由，门店表单校验，关于页把技术点串起来。"
)

# ============================================================
# 16 知识点地图
# ============================================================
slide = content_slide("KNOWLEDGE MAP / 对照", "Vue 知识点，落在哪一行代码", 16, title_size=34)
rows = [
    ("模板与绑定", "v-if / v-for / v-bind / v-model / 修饰符", "全站"),
    ("响应式", "ref / reactive / computed / watch", "cart.js / MenuView"),
    ("组件通信", "props / emits / slots / defineModel", "ProductModal / BaseModal"),
    ("内置组件", "Teleport / Transition / KeepAlive / Suspense", "App / CartDrawer / Home"),
    ("逻辑复用", "composables / v-reveal / plugin / inject", "useLocalStorage / appPlugin"),
    ("路由与状态", "Vue Router / 动态路由 / Pinia / localStorage", "router / stores"),
    ("异步与性能", "路由懒加载 / 异步组件 / 图片 lazy", "router / HomeView"),
]
headers = ["模块", "用到的 API", "代表文件"]
col_x = [0.82, 3.05, 8.15]
col_w = [2.05, 4.95, 4.35]
for i, header in enumerate(headers):
    add_rect(slide, col_x[i], 1.62, col_w[i], 0.43, FOREST, None)
    add_text(slide, header, col_x[i] + 0.16, 1.73, col_w[i] - 0.3, 0.2, 7.5, PAPER_SOFT, MONO, bold=True)
for r, row in enumerate(rows):
    y = 2.08 + r * 0.55
    fill = PAPER_SOFT if r % 2 == 0 else RGBColor(0xEC, 0xE5, 0xD8)
    for c, value in enumerate(row):
        add_rect(slide, col_x[c], y, col_w[c], 0.53, fill, LINE, line_width=0.3)
        add_text(
            slide,
            value,
            col_x[c] + 0.16,
            y + 0.12,
            col_w[c] - 0.28,
            0.24,
            8.6 if c else 9.2,
            INK if c == 0 else MUTED,
            BODY,
            bold=(c == 0),
        )
add_text(slide, "32 个 SFC 不是堆数量，而是让每个知识点有真实落点。", 0.82, 6.3, 11.5, 0.3, 12, CLAY, SERIF, italic=True)
add_text(slide, "这张表也可以直接作为答辩时的“知识点索引”。", 0.82, 6.72, 11.5, 0.2, 8.3, MUTED, MONO)
add_notes(
    slide,
    "这一页是给老师看的“知识覆盖表”，但讲的时候不要逐格念。挑三条：响应式、组件通信、内置组件。"
    "强调每个 API 都有真实用途，不是为了凑清单；项目里最典型的是 cart store 和 ProductModal。"
)

# ============================================================
# 17 10 分钟讲法
# ============================================================
slide = content_slide("PRESENTATION / 讲法", "10 分钟，怎么讲", 17, dark=True, title_size=38)
timeline = [
    ("0:00", "开场"),
    ("0:30", "演示主线"),
    ("2:30", "目录分层"),
    ("3:30", "核心代码"),
    ("7:30", "数据流"),
    ("8:30", "难点"),
    ("9:30", "Q&A"),
]
add_rule(slide, 1.0, 2.45, 11.25, RGBColor(0x4A, 0x60, 0x50), 1.0)
for i, (time, label) in enumerate(timeline):
    x = 1.0 + i * 1.88
    add_shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.075), Inches(2.37), Inches(0.15), Inches(0.15))
    add_shape.fill.solid()
    add_shape.fill.fore_color.rgb = GOLD
    add_shape.line.fill.background()
    add_text(slide, time, x - 0.3, 2.0, 0.7, 0.2, 8, GOLD, MONO, align=PP_ALIGN.CENTER)
    add_text(slide, label, x - 0.48, 2.65, 1.2, 0.22, 8.5, PAPER_SOFT, BODY, align=PP_ALIGN.CENTER)
add_text(slide, "只打开 5 个文件", 0.82, 3.55, 3.0, 0.25, 9, GOLD, MONO)
files = [
    "src/App.vue                 全局骨架 / 路由出口",
    "src/views/MenuView.vue      筛选 / computed / watch",
    "src/components/ProductModal.vue  props / 计算价格",
    "src/stores/cart.js           Pinia / 购物车",
    "src/composables/useLocalStorage.js  持久化",
]
for i, file in enumerate(files):
    add_text(slide, file, 0.82, 3.92 + i * 0.36, 6.3, 0.22, 7.8, MUTED_LIGHT, MONO)
add_text(slide, "先演示，再开文件；先讲数据，再讲语法。", 7.55, 3.72, 5.0, 0.3, 16, PAPER_SOFT, SERIF)
add_text(slide, "不要逐行念代码。每一段代码只回答一个问题：它解决了用户看到的哪个变化？", 7.55, 4.25, 4.95, 0.8, 9.5, MUTED_LIGHT, BODY, line=1.55)
add_text(slide, "如果只剩 3 分钟：演示加购 → 打开 cart.js → 讲完整数据流。", 7.55, 5.55, 4.9, 0.5, 9, GOLD, MONO, line=1.4)
add_text(slide, "打开源码，和 PPT 一起看。", 0.82, 6.45, 4.0, 0.2, 8, GOLD, MONO)
add_text(slide, "npm run dev  →  http://localhost:5173", 0.82, 6.72, 5.8, 0.2, 7.2, MUTED_LIGHT, MONO)
add_notes(
    slide,
    "这一页可以直接照着讲。先演示，再打开文件；不要从 main.js 开始逐行讲，听众会失去上下文。"
    "如果时间不够，保留三件事：加购演示、cart store、完整数据流。"
)

# ============================================================
# 18 收尾
# ============================================================
slide = prs.slides.add_slide(BLANK)
set_bg(slide, FOREST_DEEP)
add_text(slide, "THANK YOU / QUESTIONS", 0.82, 0.65, 5.2, 0.2, 8, GOLD, MONO, bold=True)
add_text(slide, "最后，\n记住这三句话。", 0.8, 1.2, 7.4, 1.6, 42, PAPER_SOFT, SERIF, line=1.05)
points = [
    ("01", "页面是状态的投影。", "先找 state，再找 computed，最后找 template。"),
    ("02", "组件是可复用的积木。", "props 进，emits 出，插槽补内容。"),
    ("03", "数据流是单向的。", "用户事件 → action → state → view；不要反过来。"),
]
for i, (num, title, desc) in enumerate(points):
    y = 3.45 + i * 0.88
    add_text(slide, num, 0.84, y, 0.35, 0.2, 8, GOLD, MONO)
    add_text(slide, title, 1.28, y - 0.04, 5.5, 0.3, 19, PAPER_SOFT, SERIF)
    add_text(slide, desc, 1.28, y + 0.32, 6.3, 0.2, 8.8, MUTED_LIGHT, BODY)
add_text(slide, "代码不会自己解释自己，但数据流可以。", 0.84, 6.55, 6.2, 0.3, 11, GOLD, SERIF, italic=True)
add_text(slide, "SAN WILD COFFEE  /  2026", 9.4, 6.85, 3.2, 0.2, 7, MUTED_LIGHT, MONO, align=PP_ALIGN.RIGHT)
add_text(slide, "谢谢", 10.15, 1.25, 2.4, 0.6, 40, CLAY, SERIF, align=PP_ALIGN.RIGHT)
add_text(slide, "Q & A", 10.15, 2.0, 2.4, 0.2, 8, GOLD, MONO, align=PP_ALIGN.RIGHT)
add_notes(
    slide,
    "收尾不要重复技术细节，只留三句话：页面是状态的投影，组件是可复用的积木，数据流是单向的。"
    "最后留 Q&A，并把源码路径和演示命令再说一遍。"
)

prs.core_properties.title = "读懂「山野咖啡」：Vue 3 代码讲解"
prs.core_properties.author = "山野咖啡 / 课程演示"
prs.core_properties.subject = "Vue 3 项目代码讲解"
prs.core_properties.keywords = "Vue 3, Pinia, Vue Router, 代码讲解, 山野咖啡"

prs.save(OUTPUT)
print(OUTPUT)
print("slides", len(prs.slides))

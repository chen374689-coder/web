# -*- coding: utf-8 -*-
"""生成 FastAPI 后端迁移实验报告。"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"E:\web开发")
TEMPLATE = ROOT / "实验报告模板(2).docx"
OUTPUT = ROOT / "实验报告-FastAPI后端迁移.docx"
ASSETS = ROOT / "sishi-shitie-style-preview" / "report-assets"

INK = RGBColor(0x1C, 0x24, 0x1D)
MUTED = RGBColor(0x6E, 0x71, 0x65)
FOREST = RGBColor(0x22, 0x36, 0x2A)
CLAY = RGBColor(0xB3, 0x5F, 0x38)
BLUE = RGBColor(0x1F, 0x39, 0xA8)

doc = Document(TEMPLATE)
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)

for para in doc.paragraphs[1:17]:
    for run in para.runs:
        if run.font.name in ("楷体_GB2312", "仿宋_GB2312"):
            run.font.name = "楷体"
            run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "楷体")
for i in range(10, 17):
    p = doc.paragraphs[i]
    p.paragraph_format.line_spacing = Pt(30)
    for run in p.runs:
        run.font.name = "Times New Roman"
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.rFonts
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        rfonts.set(qn("w:ascii"), "Times New Roman")
        rfonts.set(qn("w:hAnsi"), "Times New Roman")
        rfonts.set(qn("w:eastAsia"), "楷体")
        rfonts.set(qn("w:cs"), "Times New Roman")

for para in doc.paragraphs[17:]:
    para._element.getparent().remove(para._element)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal.font.size = Pt(11)
normal._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(3)

h1 = doc.styles["Heading 1"]
h1.font.name = "黑体"
h1.font.size = Pt(15)
h1.font.bold = True
h1.font.color.rgb = FOREST
h1._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "黑体")
h1.paragraph_format.space_before = Pt(16)
h1.paragraph_format.space_after = Pt(8)
h1.paragraph_format.keep_with_next = True


def set_font(run, name="宋体", size=11, bold=False, color=INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = color


def heading(text):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    set_font(p.add_run(text), "黑体", 15, True, FOREST)
    return p


def subheading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    set_font(p.add_run(text), "黑体", 11.5, True, FOREST)
    return p


def body(text, indent=True):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    set_font(p.add_run(text), "宋体", 11, False, INK)
    return p


def bullet(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.37)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    set_font(p.add_run("• "), "宋体", 11, True, CLAY)
    set_font(p.add_run(text), "宋体", 11, False, INK)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    set_font(p.add_run(text), "宋体", 9, False, MUTED)
    return p


def shade(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def cell_margins(cell, top=90, start=140, bottom=90, end=140):
    tc_pr = cell._tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{name}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        margins.append(node)


def image(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


def code_block(code):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tr_pr = t.rows[0]._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))
    t.columns[0].width = Cm(14.2)
    cell = t.cell(0, 0)
    cell.width = Cm(14.2)
    shade(cell, "F2EDE3")
    cell_margins(cell, 120, 160, 120, 160)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.space_after = Pt(0)
    lines = code.split("\n")
    for index, line in enumerate(lines):
        run = p.add_run(line)
        set_font(run, "Consolas", 8.0, False, RGBColor(0x2B, 0x2F, 0x28))
        if index < len(lines) - 1:
            run.add_break()
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def table(headers, rows, widths):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, value in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.width = Cm(widths[i])
        shade(cell, "22362A")
        cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_font(cell.paragraphs[0].add_run(value), "黑体", 9.2, True, RGBColor(0xF3, 0xEE, 0xE4))
    for idx, row_values in enumerate(rows):
        row = t.add_row()
        tr_pr = row._tr.get_or_add_trPr()
        tr_pr.append(OxmlElement("w:cantSplit"))
        for i, text in enumerate(row_values):
            cell = row.cells[i]
            cell.width = Cm(widths[i])
            cell_margins(cell)
            if idx % 2 == 1:
                shade(cell, "F7F3EB")
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_after = Pt(0)
            set_font(p.add_run(str(text)), "宋体", 9.1, False, INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


# ---------------- 正文 ----------------
first = heading("一、实验目的")
first.paragraph_format.page_break_before = True
body(
    "本次实验在复古餐车风试版 UI 的基础上，将原来的 Express 后端替换为 FastAPI，"
    "保持前端页面、组件、路由和交互不变，只替换服务端技术栈。通过这次迁移，理解 Python Web API 与 Node.js API 的对应关系。"
)
bullet("保留 sishi-shitie-style-preview 的新 UI，不重写 Vue 页面。")
bullet("使用 FastAPI 实现商品、豆单、门店和订单接口。")
bullet("使用 Pydantic 定义请求模型，利用 FastAPI 自动完成字段校验。")
bullet("保持原接口路径和响应结构，让前端 API 客户端无需改动。")
bullet("使用 Swagger UI 验证接口，并完成加购、下单和订单持久化。")

heading("二、实验环境")
body("操作系统：Windows 11", indent=False)
body("前端：Vue 3、Vite 7、Vue Router、Pinia", indent=False)
body("后端：Python 3.12、FastAPI 0.165、Uvicorn 0.54", indent=False)
body("数据校验：Pydantic 2", indent=False)
body("数据存储：本地 JSON 文件（catalog.json、orders.json）", indent=False)
body("调试工具：Swagger UI、Edge、Playwright", indent=False)

heading("三、实验步骤")

subheading("1. 分析试版项目")
body(
    "sishi-shitie-style-preview 是已完成的复古餐车风 UI 试版，页面、组件、Pinia 状态和 API 客户端都可以复用。"
    "原试版使用 Express，监听 3016 端口；本次只替换后端，不改页面布局、配色和交互。"
)

subheading("2. 建立 FastAPI 后端目录")
body(
    "新建 backend 目录，把服务端数据放到 backend/data，订单和商品目录与前端分离。"
    "FastAPI 入口为 backend/main.py，依赖写入 backend/requirements.txt。"
)
body("前端依赖：npm install；后端依赖：python -m pip install -r backend/requirements.txt。")

subheading("3. 用 Pydantic 定义请求模型")
body(
    "FastAPI 使用 Pydantic 模型描述请求体。OrderIn 包含 items、customer、storeId、time、note、coupon、payment；"
    "OrderItemIn 只接收 productId、qty、options，不接收前端传来的价格。"
)

subheading("4. 实现 11 个接口")
body(
    "商品、豆单、门店、订单的接口路径与 Express 版保持一致。FastAPI 使用装饰器声明路由，"
    "路径参数、query 参数和请求体分别由函数参数自动解析。"
)

subheading("5. 保持响应结构兼容")
body(
    "前端 client.js 读取 { data }，错误读取 { error.message }。因此 FastAPI 在正常响应中统一返回 data，"
    "并通过异常处理器把 HTTPException 和 Pydantic 校验错误转换成同样的 error 结构。"
)

subheading("6. 配置代理和启动脚本")
body(
    "Vite 的 /api 和 /images 代理从原 3016 改为 FastAPI 的 8000。package.json 中 dev:server 改为 "
    "python -m uvicorn backend.main:app；npm run dev 仍通过 concurrently 同时启动前端和 API。"
)

subheading("7. 启动并测试")
body(
    "运行 npm run dev，打开 http://127.0.0.1:5186。检查首页、菜单、商品弹窗和购物车；"
    "再完成一次下单，确认 FastAPI 返回 201 并写入 backend/data/orders.json。"
    "FastAPI 的接口文档位于 http://127.0.0.1:8000/docs，可以直接展开接口测试。"
)

heading("四、代码示例")

code_block(
    """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title='山野咖啡 API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'],
                   allow_methods=['*'], allow_headers=['*'])"""
)
body("FastAPI 自动生成 /docs 文档；CORS 允许 Vite 开发服务器访问。")

code_block(
    """class CustomerIn(BaseModel):
    name: str
    phone: str

class OptionIn(BaseModel):
    key: str
    value: str

class OrderItemIn(BaseModel):
    productId: str
    qty: int
    options: list[OptionIn] = Field(default_factory=list)

class OrderIn(BaseModel):
    items: list[OrderItemIn]
    customer: CustomerIn
    storeId: str
    time: str"""
)
body("Pydantic 在进入路由前校验字段是否存在、类型是否正确。")

code_block(
    """@app.post('/api/orders', status_code=201)
def create_order(payload: OrderIn):
    customer = validate_customer(payload.customer)
    store = find_by_id(CATALOG['stores'], payload.storeId)
    if store is None:
        raise HTTPException(400, '请选择有效的取餐门店')

    items = normalize_order_items(payload.items)
    subtotal = sum(i['unitPrice'] * i['qty'] for i in items)
    coupon = payload.coupon.strip().upper()
    discount = min(30, round(subtotal * 0.1)) if coupon == 'SANWILD10' else 0
    total = max(0, subtotal - discount)

    order = {'orderNo': make_order_no(), 'items': items, 'total': total}
    orders = read_orders()
    orders.insert(0, order)
    write_orders(orders)
    return {'data': order}"""
)
body("服务端重新计算金额，成功后返回 201，并写入 orders.json。")

code_block(
    """// vite.config.js
server: {
  proxy: {
    '/api': 'http://127.0.0.1:8000',
    '/images': 'http://127.0.0.1:8000'
  }
}"""
)
body("前端保持 /api 相对路径，由 Vite 转发到 FastAPI。")

heading("五、实验结果").paragraph_format.page_break_before = True

table(
    ["检查项", "结果"],
    [
        ("界面", "复古餐车风 UI 保留，页面与组件未改"),
        ("后端框架", "FastAPI 0.165 + Uvicorn 0.54"),
        ("接口数量", "11 个业务 API（另有 / 根路径和 /docs）"),
        ("商品 / 豆单 / 门店", "10 / 5 / 3"),
        ("Swagger 文档", "http://127.0.0.1:8000/docs 可访问"),
        ("下单接口", "POST /api/orders 返回 201"),
        ("测试订单", "SW-20261119-20AA，实付 ¥32"),
    ],
    [5.2, 8.8],
)

image(ASSETS / "home.png", 14.2, "图 1 保留的复古餐车风首页，数据由 FastAPI 提供")
body(
    "图 1 中的首页仍然使用试版 UI：黄色导航、红色 Hero、蓝色快捷入口和餐车风格装饰。"
    "页面没有因为后端替换而重写，商品和门店数据由 FastAPI 返回。"
)

image(ASSETS / "swagger.png", 14.2, "图 2 FastAPI 自动生成的 Swagger 接口文档")
body(
    "图 2 展示 FastAPI 自动生成的 Swagger UI，可以展开每个接口直接测试。"
    "这是 Express 版本没有的额外能力，也方便检查请求参数和响应结构。"
)

image(ASSETS / "order-success.png", 10.5, "图 3 使用 FastAPI 下单后的成功页")
body(
    "图 3 显示订单号 SW-20261119-20AA、取餐码 20AA 和实付金额 ¥32。"
    "下单请求经过 Vite 代理进入 FastAPI，后端校验、重新计价并写入 backend/data/orders.json 后返回 201。"
)

body("另外使用 Playwright 验证了 1440×900、390×844 和 320×568 三种尺寸，首页和菜单均无横向溢出，加购和结算流程正常。")

heading("六、问题与解决")

subheading("问题 1：FastAPI 默认错误格式和前端不一致")
body(
    "FastAPI 默认返回 {detail: ...}，而前端读取 {error: {message}}。解决方式是注册 HTTPException 和 "
    "RequestValidationError 异常处理器，统一转换成前端已有的错误结构。"
)

subheading("问题 2：Pydantic 字段命名")
body(
    "前端使用 productId、storeId 等 camelCase 字段，Pydantic 模型也按相同字段名声明，"
    "避免额外写 alias 转换。"
)

subheading("问题 3：代理端口从 3016 改为 8000")
body(
    "Vite 的 /api、/images 代理和 package.json 的 dev:server 都要同步修改，否则前端仍会访问旧的 Express 端口。"
)

subheading("问题 4：Python 依赖和启动方式")
body(
    "FastAPI 需要 fastapi、uvicorn 等 Python 包；start-dev.sh 增加了 Python 检查，"
    "缺少依赖时自动执行 pip install -r backend/requirements.txt。"
)

subheading("问题 5：旧 Express 代码保留")
body(
    "为了对照和回退，旧 server/ 没有删除，但 npm run dev 已不再启动它；实际运行入口是 backend/main.py。"
)

heading("七、实验总结")
body(
    "本次实验完成了从 Express 到 FastAPI 的后端替换，同时保留了试版 UI。"
    "FastAPI 的路由装饰器、Pydantic 请求模型、HTTPException 和自动文档，让接口定义比手写 Express 路由更集中；"
    "通过统一响应结构和 Vite 代理，前端 API 客户端不需要改动。"
)
body(
    "实验中最重要的是“接口契约”而不是具体框架：只要路径、请求字段和响应结构不变，后端可以替换。"
    "FastAPI 还提供了 Swagger UI，方便课堂演示和接口自测。"
)
body(
    "当前后端仍然使用 JSON 文件存储，适合课程项目；后续可以把订单文件替换为 SQLite/MySQL，"
    "并增加登录、订单查询和管理端接口。"
)

subheading("后续工作")
bullet("把 backend/data/orders.json 替换为 SQLite 或 MySQL。")
bullet("增加订单状态流转、订单查询页面和后台管理页面。")
bullet("把 FastAPI 部署到支持 Python 的服务器，前端通过 VITE_API_BASE 连接线上接口。")

doc.core_properties.title = "《山野咖啡》FastAPI 后端迁移实验报告"
doc.core_properties.author = "陈昊"
doc.core_properties.subject = "Web 全栈开发课程实验报告"
doc.core_properties.keywords = "Vue 3, FastAPI, Python, 前后端分离"

doc.save(OUTPUT)
print(OUTPUT)
print("paragraphs", len(doc.paragraphs), "tables", len(doc.tables), "images", len(doc.inline_shapes))

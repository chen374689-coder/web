# -*- coding: utf-8 -*-
"""生成《山野咖啡》Express 后端接入实验报告。"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"E:\web开发")
TEMPLATE = ROOT / "实验报告模板(2).docx"
OUTPUT = ROOT / "实验报告-Express后端接入.docx"
ASSETS = ROOT / "sishi-shitie" / "report-assets-express"

INK = RGBColor(0x1C, 0x24, 0x1D)
MUTED = RGBColor(0x6E, 0x71, 0x65)
FOREST = RGBColor(0x22, 0x36, 0x2A)
CLAY = RGBColor(0xB3, 0x5F, 0x38)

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
        set_font(run, "Consolas", 8.2, False, RGBColor(0x2B, 0x2F, 0x28))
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
        set_font(cell.paragraphs[0].add_run(value), "黑体", 9.3, True, RGBColor(0xF3, 0xEE, 0xE4))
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
            set_font(p.add_run(str(text)), "宋体", 9.2, False, INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


# ---------------- 正文 ----------------
first = heading("一、实验目的")
first.paragraph_format.page_break_before = True
body(
    "本次实验在已有的 Vue 3 + Vite《山野咖啡》Web 项目上增加 Express 后端，"
    "把原来保存在浏览器本地的商品、豆单、门店和订单数据迁移到服务端，完成一次完整的前后端联调。"
)
bullet("理解前端项目与 Express API 的分离结构。")
bullet("掌握 Express 路由、中间件、JSON 请求和响应的基本写法。")
bullet("实现商品、豆单、门店查询接口和订单创建接口。")
bullet("使用 Vite 代理和封装的 fetch 客户端连接前后端。")
bullet("验证下单成功后订单写入服务端 JSON 文件，而不是只保存在浏览器。")

heading("二、实验环境")
body("操作系统：Windows 11", indent=False)
body("前端：Vue 3、Vite 7、Vue Router、Pinia", indent=False)
body("后端：Node.js 24、Express 5、CORS", indent=False)
body("数据存储：本地 JSON 文件（catalog.json、orders.json）", indent=False)
body("开发工具：VS Code / HBuilderX、Chrome / Edge", indent=False)
body("项目路径：E:\\web开发\\sishi-shitie", indent=False)

heading("三、实验步骤")

subheading("1. 建立后端目录")
body(
    "在项目根目录新建 server 目录，安装 express 和 cors。server/index.js 作为 API 入口，"
    "server/data 存放商品目录和订单数据。前端仍然由 Vite 在 5173 端口提供。"
)
code_block(
    """cd /d "E:\\web开发\\sishi-shitie"
npm install express cors
node server/index.js"""
)

subheading("2. 把前端静态数据转换成后端目录")
body(
    "原来的 products.js、beans.js、stores.js 带有 Vite 图片导入，不能直接被 Node 读取。"
    "编写 build-catalog.mjs，把 @/assets/images 导入替换成 /images 路径，动态导入后生成 catalog.json。"
    "这样后端和前端使用同一份商品、豆单、门店数据。"
)

subheading("3. 编写 Express API")
body(
    "后端提供健康检查、商品、豆单、门店和订单接口。商品接口支持分类和关键词过滤，"
    "订单接口负责参数校验、服务端重新计算金额、生成订单号并写入 orders.json。"
)
code_block(
    """app.post('/api/orders', (req, res) => {
  const items = normalizeOrderItems(req.body.items)
  const subtotal = items.reduce(
    (sum, item) => sum + item.unitPrice * item.qty, 0
  )
  const discount = req.body.coupon === 'SANWILD10'
    ? Math.min(30, Math.round(subtotal * 0.1)) : 0
  const order = {
    orderNo: makeOrderNo(),
    items,
    subtotal,
    discount,
    total: Math.max(0, subtotal - discount),
    customer: validateCustomer(req.body.customer),
    status: 'preparing'
  }
  saveOrder(order)
  res.status(201).json({ data: order })
})"""
)

subheading("4. 配置 Vite 代理和 API 客户端")
body(
    "开发环境中浏览器访问 5173，API 在 3001，需要由 Vite 代理 /api 和 /images，避免跨域和图片 404。"
    "前端在 src/api 中封装 request 和 createOrder，页面不直接写 fetch。"
)
code_block(
    """// vite.config.js
server: {
  proxy: {
    '/api': 'http://127.0.0.1:3001',
    '/images': 'http://127.0.0.1:3001'
  }
}

// src/api/index.js
export function createOrder(payload) {
  return request('/api/orders', {
    method: 'POST',
    body: JSON.stringify(payload)
  })
}"""
)

subheading("5. 启动时加载后端数据")
body(
    "main.js 在挂载 Vue 应用前调用 hydrateCatalog()，并行请求商品、豆单、门店，"
    "成功后用返回数据替换本地数组；接口失败时保留静态数据，页面仍然可以打开。"
)

subheading("6. 下单改为调用后端")
body(
    "CartView 的 placeOrder 改为 async 函数，提交商品、数量、选项、取餐门店和顾客信息。"
    "后端返回 201 后才清空购物车并进入成功页；失败时停留在当前步骤并提示错误，避免订单丢失。"
)
code_block(
    """const order = await createOrder({
  items: snapshot.map((item) => ({
    productId: item.productId,
    qty: item.qty,
    options: item.options
  })),
  customer: { name: form.name, phone: form.phone },
  storeId: form.storeId,
  time: form.time,
  coupon: appliedCoupon.value
})

lastOrder.value = { ...localOrder, number: order.orderNo }
cart.clearCart()
step.value = 3"""
)

subheading("7. 启动与联调")
body(
    "使用 npm run dev 同时启动 Vite 和 Express；打开菜单确认商品来自 API，"
    "加入购物车后进入结算页填写信息，确认下单，观察后端返回订单号和成功页。"
)

heading("四、实验结果")

table(
    ["检查项", "结果"],
    [
        ("商品数量", "10 个"),
        ("豆单数量", "5 支"),
        ("门店数量", "3 家"),
        ("订单接口", "POST /api/orders 返回 201"),
        ("订单号", "SW-20261112-9333"),
        ("订单金额", "¥32（云雾冷萃 × 1）"),
    ],
    [6.5, 7.5],
)

body("订单创建成功后写入 server/data/orders.json，刷新或重启服务后仍可读取。")

image(ASSETS / "terminal.png", 11.2, "图 1 终端同时启动 WEB 和 API，两个服务均启动成功")
body(
    "图 1 中可以看到 npm run dev 同时启动了 Vite 前端和 Express 后端："
    "WEB 监听 5173，API 监听 3001，说明前后端开发环境已经准备完成。"
)

image(ASSETS / "checkout.png", 14.2, "图 2 结算页：取餐信息、支付方式和订单小计")
body(
    "图 2 中可以看到取餐人、门店、时间、支付方式和订单小计。点击“确认下单”后，"
    "前端会把订单数据提交给 Express，而不是像之前一样只在浏览器内生成模拟订单。"
)

image(ASSETS / "order-success.png", 12.8, "图 3 下单成功页：后端返回订单号与取餐码")
body(
    "图 3 显示后端返回的订单号 SW-20261112-9333、取餐码 9333 和金额 ¥32。"
    "订单已经写入服务端 JSON 文件，说明 Vue 页面、Vite 代理、Express 路由和文件持久化已经连通。"
)

heading("五、问题与解决")

subheading("问题 1：前端请求 /api 返回 404")
body(
    "Vite 开发服务器默认不转发 API 请求。解决方式是在 vite.config.js 中配置 /api 代理到 3001 端口，"
    "并让 Vite 和 Express 同时启动。"
)

subheading("问题 2：商品图片加载失败")
body(
    "后端 catalog.json 中的图片路径是 /images/xxx.jpg，需要通过 Express 静态目录提供。"
    "在 server/index.js 中挂载 express.static('src/assets/images')，并在 Vite 中代理 /images。"
)

subheading("问题 3：后端没有启动时下单失败")
body(
    "前端做了静态数据回退，所以页面仍能打开；但订单必须依赖后端。"
    "解决方式是运行 npm run dev 同时启动 WEB 和 API，或在另一个终端执行 npm run dev:server。"
)

subheading("问题 4：金额不能直接信任前端")
body(
    "如果只保存前端传来的 unitPrice，用户可以篡改价格。后端根据 productId 和选项重新计算单价、"
    "优惠和总价，再写入订单，保证金额由服务端决定。"
)

subheading("问题 5：cmd 中切换 E 盘目录失败")
body(
    "在 cmd 中直接执行 cd E:\\... 不会切换当前盘符，需要使用 cd /d，"
    "或者先输入 E: 再进入目录。PowerShell 中直接 cd 即可。"
)

heading("六、实验总结")
body(
    "本次实验把原本纯前端的项目拆成了 Vue 前端和 Express 后端两部分。"
    "前端负责页面和交互，后端负责数据查询、订单校验、金额计算和持久化。"
    "接口没有使用数据库，而是用 JSON 文件保存，适合课程演示和快速理解前后端分离。"
)
body(
    "联调过程中最重要的三点是：配置 Vite 代理、统一图片路径、下单金额由后端重新计算。"
    "订单创建成功后才清空购物车，可以避免网络失败时用户数据丢失。"
)
body(
    "后续可以继续把 JSON 文件替换为 SQLite/MySQL，增加订单查询页面、登录和后台管理；"
    "当前版本已经完成了从浏览器本地数据到服务端 API 的基本闭环。"
)

subheading("后续工作")
bullet("把 orders.json 替换为 SQLite 或 MySQL，增加订单状态和查询条件。")
bullet("增加登录与用户身份，让订单可以按用户查询，而不是只按订单号查询。")
bullet("增加后台管理页面，支持商品上下架、订单状态流转和门店管理。")
bullet("补充接口自动化测试，覆盖商品查询、下单金额校验和异常参数。")
bullet("把前端部署到 Netlify，Express 部署到支持 Node 的平台，并通过 VITE_API_BASE 连接。")

doc.core_properties.title = "《山野咖啡》Express 后端接入实验报告"
doc.core_properties.author = "陈昊"
doc.core_properties.subject = "Web 全栈开发课程实验报告"
doc.core_properties.keywords = "Vue 3, Express, Vite, API, 前后端分离"

doc.save(OUTPUT)
print(OUTPUT)
print("paragraphs", len(doc.paragraphs), "tables", len(doc.tables), "images", len(doc.inline_shapes))

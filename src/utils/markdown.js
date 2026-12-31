/**
 * 零依赖、防 XSS 的安全 Markdown 转 HTML 渲染器。
 * 用于 AI 经营分析师回答与经营诊断周报的结构化排版。
 */

function escapeHtml(raw) {
  return String(raw ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;')
}

function renderInline(escapedLine) {
  const codePlaceholders = []
  let text = escapedLine.replace(/`([^`]+)`/g, (_, code) => {
    const token = `\u0000CODE${codePlaceholders.length}\u0000`
    codePlaceholders.push(`<code class="md-code">${code}</code>`)
    return token
  })

  // **加粗** 与 __加粗__
  text = text.replace(/\*\*([^*\n]+?)\*\*/g, '<strong>$1</strong>')
  text = text.replace(/__([^_\n]+?)__/g, '<strong>$1</strong>')

  // *斜体*（避免误伤数学乘号或普通星号）
  text = text.replace(/(^|[\s（(「【])\*([^*\n]+?)\*(?=[\s.,;:!?，。；：！？）)」】]|$)/g, '$1<em>$2</em>')

  // 清理模型偶尔输出未闭合的裸露双星号
  text = text.replace(/\*\*/g, '')

  // 还原行内代码
  text = text.replace(/\u0000CODE(\d+)\u0000/g, (_, idx) => codePlaceholders[Number(idx)] || '')

  return text
}

export function renderSafeMarkdown(text) {
  if (!text) return ''

  const normalized = escapeHtml(String(text).replace(/\r\n?/g, '\n')).trim()
  if (!normalized) return ''

  const lines = normalized.split('\n')
  const html = []
  let paragraphLines = []
  let listType = null // 'ul' | 'ol' | null
  let listItems = []
  let quoteLines = []

  const flushParagraph = () => {
    if (!paragraphLines.length) return
    html.push(`<p class="md-p">${paragraphLines.map((line) => renderInline(line)).join('<br />')}</p>`)
    paragraphLines = []
  }

  const flushList = () => {
    if (!listType || !listItems.length) {
      listType = null
      listItems = []
      return
    }
    const itemsHtml = listItems.map((item) => `<li>${renderInline(item)}</li>`).join('')
    html.push(`<${listType} class="md-list md-list--${listType}">${itemsHtml}</${listType}>`)
    listType = null
    listItems = []
  }

  const flushQuote = () => {
    if (!quoteLines.length) return
    html.push(
      `<blockquote class="md-quote">${quoteLines.map((line) => renderInline(line)).join('<br />')}</blockquote>`,
    )
    quoteLines = []
  }

  const flushAll = () => {
    flushParagraph()
    flushList()
    flushQuote()
  }

  for (const rawLine of lines) {
    const line = rawLine.trim()

    if (!line) {
      flushAll()
      continue
    }

    // 分隔线
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(line)) {
      flushAll()
      html.push('<hr class="md-hr" />')
      continue
    }

    // 标题：支持 # / ## / ### / ####（兼容模型漏写空格的 ###标题）
    const headingMatch = line.match(/^(#{1,4})\s*(.+)$/)
    if (headingMatch) {
      flushAll()
      const level = Math.min(4, headingMatch[1].length)
      const content = headingMatch[2].replace(/\s*#+\s*$/, '').trim()
      if (content) {
        const tag = level <= 2 ? 'h3' : 'h4'
        html.push(`<${tag} class="md-h md-h--${level}">${renderInline(content)}</${tag}>`)
      }
      continue
    }

    // 引用块（注意 > 已在顶部被转义为 &gt;）
    const quoteMatch = line.match(/^&gt;\s?(.*)$/)
    if (quoteMatch) {
      flushParagraph()
      flushList()
      quoteLines.push(quoteMatch[1])
      continue
    }

    // 无序列表：- / * / •
    const ulMatch = line.match(/^[-*•]\s+(.+)$/)
    if (ulMatch) {
      flushParagraph()
      flushQuote()
      if (listType && listType !== 'ul') flushList()
      listType = 'ul'
      listItems.push(ulMatch[1])
      continue
    }

    // 有序列表：1. / 1) / 1、
    const olMatch = line.match(/^\d+[.)、]\s+(.+)$/)
    if (olMatch) {
      flushParagraph()
      flushQuote()
      if (listType && listType !== 'ol') flushList()
      listType = 'ol'
      listItems.push(olMatch[1])
      continue
    }

    // 普通文本行
    flushList()
    flushQuote()
    paragraphLines.push(line)
  }

  flushAll()
  return html.join('')
}

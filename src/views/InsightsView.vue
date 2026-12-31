<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import {
  askAnalystAi,
  generateAnalystReport,
  getAiStatus,
  getAnalyticsOverview,
  refreshAnalytics,
} from '@/api'
import BaseIcon from '@/components/BaseIcon.vue'
import { findProduct } from '@/data/products'
import { useUiStore } from '@/stores/ui'
import { renderSafeMarkdown } from '@/utils/markdown'
import { trackEvent } from '@/utils/tracker'

const ui = useUiStore()

const storeOptions = [
  { id: 'all', label: '全部门店', city: '三城汇总' },
  { id: 'tianmuli', label: '天目里店', city: '杭州' },
  { id: 'wukang', label: '武康路店', city: '上海' },
  { id: 'yulin', label: '玉林店', city: '成都' },
]

const dayOptions = [
  { value: 7, label: '近 7 天' },
  { value: 30, label: '近 30 天' },
  { value: 60, label: '近 60 天' },
]

const quickPrompts = [
  '哪家门店客单价最高？背后原因是什么？',
  '从转化漏斗看哪一步流失最严重，怎么优化？',
  '结合 Apriori 关联规则，下周该推什么组合套餐？',
  '哪些高价值客户有流失风险？给出挽留方案',
  '早高峰和晚间分别该主推哪些饮品？',
]

const selectedStore = ref('all')
const selectedDays = ref(30)

const overview = ref(null)
const loadingOverview = ref(true)
const refreshingEtl = ref(false)
const overviewError = ref('')

const aiMeta = ref({
  configured: null,
  model: 'deepseek-chat',
  provider: 'DeepSeek',
})

const messages = ref([])
const inputText = ref('')
const chatLoading = ref(false)
const chatError = ref('')
const expandedTraces = ref({})
const messagesBox = ref(null)
const inputEl = ref(null)

const reportData = ref(null)
const reportLoading = ref(false)
const reportError = ref('')
const reportCollapsed = ref(false)
const reportTraceOpen = ref(false)

const selectedStoreOption = computed(
  () => storeOptions.find((item) => item.id === selectedStore.value) || storeOptions[0],
)

const selectedStoreLabel = computed(() => overview.value?.storeName || selectedStoreOption.value.label)

const kpi = computed(() => overview.value?.kpi || {})
const meta = computed(() => overview.value?.meta || {})
const storesList = computed(() => overview.value?.stores || [])
const dailyTrend = computed(() => overview.value?.dailyTrend || [])
const topProducts = computed(() => (overview.value?.topProducts || []).slice(0, 5))
const funnel = computed(() => overview.value?.funnel || { steps: [], overallConversion: 0 })
const associationRules = computed(() => (overview.value?.associationRules || []).slice(0, 6))
const rfmSegments = computed(() => overview.value?.rfmSegments || [])
const hourlyAndOptions = computed(
  () => overview.value?.hourlyAndOptions || { peakHours: [], dayparts: [], optionPreferences: {} },
)

const welcomeHtml = computed(() => {
  const scope = `${selectedStoreLabel.value} · 近 ${selectedDays.value} 天`
  return renderSafeMarkdown(
    `你好，我是**山野咖啡 AI 经营分析师**。当前聚焦 **${scope}** 数仓切片，已挂载 6 项只读分析工具（门店总览、热销商品、Apriori 关联规则、RFM 客群、转化漏斗、时段与口味偏好）。\n\n点击上方快捷问数，或直接输入你的经营问题，我将严格基于 SQLite 真实数据给出结论与落地建议。`,
  )
})

const maxStoreRevenue = computed(() =>
  Math.max(...storesList.value.map((item) => Number(item.revenue || 0)), 1),
)

const maxTrendRevenue = computed(() =>
  Math.max(...dailyTrend.value.map((item) => Number(item.revenue || 0)), 1),
)

const visibleTrend = computed(() => {
  const list = dailyTrend.value
  if (list.length <= 30) return list
  return list.slice(-30)
})

const maxProductRevenue = computed(() =>
  Math.max(...topProducts.value.map((item) => Number(item.revenue || 0)), 1),
)

const peakHoursDisplay = computed(() => {
  const list = hourlyAndOptions.value?.peakHours || []
  return list.slice(0, 14)
})

const maxHourOrders = computed(() =>
  Math.max(...peakHoursDisplay.value.map((item) => Number(item.orders || 0)), 1),
)

const daypartsDisplay = computed(() => hourlyAndOptions.value?.dayparts || [])

const optionGroups = computed(() => {
  const prefs = hourlyAndOptions.value?.optionPreferences || {}
  const labels = {
    temp: '温度偏好',
    sugar: '甜度偏好',
    size: '杯型偏好',
    extras: '热门加料',
  }

  return Object.entries(labels)
    .map(([key, title]) => {
      const raw = prefs[key]
      let items = []
      if (Array.isArray(raw)) {
        items = raw.slice(0, 3).map((entry) => ({
          label: entry.label || entry.name || entry.value || String(entry),
          share: entry.share ?? entry.pct ?? null,
          count: entry.count ?? entry.orders ?? null,
        }))
      } else if (raw && typeof raw === 'object') {
        const entries = Object.entries(raw)
        const total = entries.reduce((sum, [, val]) => sum + Number(val || 0), 0) || 1
        items = entries
          .sort((a, b) => Number(b[1] || 0) - Number(a[1] || 0))
          .slice(0, 3)
          .map(([label, count]) => ({
            label,
            count: Number(count || 0),
            share: Number(count || 0) / total,
          }))
      }
      return { key, title, items }
    })
    .filter((group) => group.items.length > 0)
})

const worstDropStepKey = computed(() => {
  const steps = funnel.value?.steps || []
  let worstKey = ''
  let worstDrop = -1
  for (let i = 1; i < steps.length; i += 1) {
    const retention = toPercentNumber(steps[i].conversionFromPrev)
    const drop = Math.max(0, 100 - retention)
    if (drop > worstDrop) {
      worstDrop = drop
      worstKey = steps[i].key
    }
  }
  return worstKey
})

function formatInt(value) {
  return Math.round(Number(value || 0)).toLocaleString('zh-CN')
}

function formatCurrency(value, decimals = 0) {
  const num = Number(value || 0)
  return `¥${num.toLocaleString('zh-CN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })}`
}

/**
 * 兼容后端返回比例（0~1）或百分数（0~100）两种数值格式。
 */
function toPercentNumber(value, { forceRatio = false } = {}) {
  const num = Number(value || 0)
  if (!Number.isFinite(num)) return 0
  if (forceRatio || (num > 0 && num <= 1)) {
    return num * 100
  }
  return num
}

function formatRate(value, decimals = 1, options = {}) {
  const pct = toPercentNumber(value, options)
  return `${pct.toFixed(decimals)}%`
}

function formatDelta(value) {
  const num = Number(value)
  if (!Number.isFinite(num)) return '0.0%'
  const prefix = num > 0 ? '+' : ''
  return `${prefix}${num.toFixed(1)}%`
}

function formatLift(value) {
  const num = Number(value || 0)
  return `${num.toFixed(2)}×`
}

function formatTimestamp(raw) {
  if (!raw) return '刚刚同步'
  const text = String(raw).replace('T', ' ')
  return text.length > 19 ? text.slice(0, 19) : text
}

function resolveProductImage(prod) {
  return findProduct(prod?.productId)?.image || prod?.image || ''
}

function formatHour(hour) {
  const raw = String(hour ?? '').trim()
  if (raw.includes(':')) return raw
  const num = Number(raw)
  if (!Number.isFinite(num)) return raw
  return `${String(num).padStart(2, '0')}:00`
}

function shortHour(hour) {
  const raw = String(hour ?? '').trim()
  if (raw.includes(':')) return raw.split(':')[0].padStart(2, '0')
  return raw.padStart(2, '0')
}

function isRetainSegment(seg) {
  const key = String(seg.segmentKey || '').toLowerCase()
  const label = String(seg.segmentLabel || '')
  return key.includes('retain') || label.includes('挽留')
}

function isVipSegment(seg) {
  const key = String(seg.segmentKey || '').toLowerCase()
  const label = String(seg.segmentLabel || '')
  return key.includes('value') || label.includes('重要价值')
}

function formatArgs(args) {
  if (!args || typeof args !== 'object') return ''
  const entries = Object.entries(args).filter(([, val]) => val !== null && val !== undefined && val !== '')
  if (!entries.length) return ''
  return entries.map(([k, v]) => `${k}=${v}`).join(' · ')
}

function toggleTrace(id) {
  expandedTraces.value = {
    ...expandedTraces.value,
    [id]: !expandedTraces.value[id],
  }
}

async function loadOverview({ silent = false } = {}) {
  if (!silent) loadingOverview.value = true
  overviewError.value = ''
  try {
    const data = await getAnalyticsOverview({
      storeId: selectedStore.value,
      days: selectedDays.value,
    })
    overview.value = data
  } catch (error) {
    overviewError.value = error?.message || '无法加载离线数仓概览，请确认 FastAPI 后端已启动。'
  } finally {
    loadingOverview.value = false
  }
}

async function handleRefreshEtl() {
  if (refreshingEtl.value) return
  refreshingEtl.value = true
  try {
    const res = await refreshAnalytics({
      storeId: selectedStore.value,
      days: selectedDays.value,
    })
    if (res?.overview) {
      overview.value = res.overview
    } else if (res?.kpi) {
      overview.value = res
    } else {
      await loadOverview({ silent: true })
    }
    const latestMeta = res?.meta || overview.value?.meta || {}
    ui.notify(
      `离线 ETL 重算完成：${formatInt(latestMeta.ordersCount)} 笔订单 · ${formatInt(latestMeta.eventsCount)} 条埋点 · ${formatInt(latestMeta.rulesCount)} 条关联规则`,
      'success',
    )
  } catch (error) {
    ui.notify(error?.message || '离线 ETL 刷新失败，请稍后重试', 'error')
  } finally {
    refreshingEtl.value = false
  }
}

function selectStoreFilter(storeId) {
  selectedStore.value = selectedStore.value === storeId && storeId !== 'all' ? 'all' : storeId
}

async function scrollChatToBottom() {
  await nextTick()
  if (messagesBox.value) {
    messagesBox.value.scrollTop = messagesBox.value.scrollHeight
  }
}

async function sendQuestion(rawText) {
  const content = String(rawText ?? inputText.value).trim()
  if (!content || chatLoading.value) return

  chatError.value = ''
  inputText.value = ''

  messages.value.push({
    id: `u-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    role: 'user',
    content,
    scopeLabel: `${selectedStoreLabel.value} · 近${selectedDays.value}天`,
  })
  await scrollChatToBottom()

  trackEvent('ai_chat', {
    page: '/insights',
    storeId: selectedStore.value,
    meta: { days: selectedDays.value, mode: 'analyst', length: content.length },
  })

  chatLoading.value = true
  try {
    const history = messages.value.slice(-10).map((item) => ({
      role: item.role,
      content: item.content,
    }))

    const data = await askAnalystAi({
      messages: history,
      storeId: selectedStore.value,
      days: selectedDays.value,
    })

    if (data?.model) {
      aiMeta.value.model = data.model
      aiMeta.value.configured = true
    }

    const msgId = `a-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`
    messages.value.push({
      id: msgId,
      role: 'assistant',
      content: data?.reply || '暂时未收到经营分析结论，请稍后再试。',
      scopeLabel: `${data?.storeName || selectedStoreLabel.value} · 近${data?.days || selectedDays.value}天`,
      model: data?.model || aiMeta.value.model,
      toolTrace: Array.isArray(data?.toolTrace) ? data.toolTrace : [],
      evidence: data?.evidence || null,
    })
  } catch (error) {
    chatError.value =
      error?.message || 'AI 经营分析师请求失败，请确认 FastAPI 后端已启动且已配置 DeepSeek API Key。'
  } finally {
    chatLoading.value = false
    await scrollChatToBottom()
  }
}

async function handleGenerateReport() {
  if (reportLoading.value) return
  reportLoading.value = true
  reportError.value = ''
  reportCollapsed.value = false
  try {
    const data = await generateAnalystReport({
      storeId: selectedStore.value,
      days: selectedDays.value,
    })
    reportData.value = data
    if (data?.model) {
      aiMeta.value.model = data.model
      aiMeta.value.configured = true
    }
    trackEvent('ai_chat', {
      page: '/insights',
      storeId: selectedStore.value,
      meta: { days: selectedDays.value, mode: 'weekly_report' },
    })
    ui.notify(`已生成《${data?.storeName || selectedStoreLabel.value}经营诊断周报》`, 'success')
  } catch (error) {
    reportError.value = error?.message || '生成经营诊断周报失败，请确认后端与 DeepSeek API Key 配置。'
    ui.notify(reportError.value, 'error')
  } finally {
    reportLoading.value = false
  }
}

async function copyReport() {
  if (!reportData.value?.report) return
  try {
    await navigator.clipboard.writeText(reportData.value.report)
    ui.notify('经营诊断周报全文已复制到剪贴板', 'success')
  } catch {
    ui.notify('复制失败，请手动选中文本复制', 'error')
  }
}

function clearChat() {
  messages.value = []
  chatError.value = ''
  expandedTraces.value = {}
}

function askAboutRule(rule) {
  const prompt = `结合 Apriori 规则「${rule.antecedentName} → ${rule.consequentName}」（共现 ${rule.coCount} 次，置信度 ${formatRate(rule.confidence)}，Lift ${formatLift(rule.lift)}），帮我设计下周可落地的组合套餐定价与门店陈列建议。`
  sendQuestion(prompt)
  nextTick(() => {
    inputEl.value?.focus()
  })
}

function handleKeydown(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    sendQuestion()
  }
}

watch([selectedStore, selectedDays], () => {
  loadOverview()
})

onMounted(async () => {
  loadOverview()
  try {
    const status = await getAiStatus()
    if (status) {
      aiMeta.value = {
        configured: Boolean(status.configured),
        model: status.model || 'deepseek-chat',
        provider: status.provider || 'DeepSeek',
      }
    }
  } catch {
    // 静默处理，待交互时再给出明确提示
  }
})
</script>

<template>
  <div class="insights-page">
    <!-- 顶部 Noir 决策台 Hero 与全局筛选 -->
    <header class="insights-hero">
      <div class="container">
        <div class="insights-hero__top">
          <div class="insights-hero__copy">
            <div class="insights-hero__eyebrow">
              <span class="insights-hero__index">05</span>
              <span class="eyebrow eyebrow--plain">RETAIL DATA WAREHOUSE & AI ANALYST</span>
            </div>
            <h1 class="insights-hero__title display">数据洞察与 AI 经营分析</h1>
            <p class="insights-hero__sub">
              基于 SQLite 分层数仓（ODS → DWD → ADS）的离线挖掘引擎，联动 DeepSeek 受控只读工具链，为杭州、上海、成都三城门店提供零幻觉、可溯源的经营决策支持。
            </p>
          </div>

          <aside class="warehouse-badge" aria-label="离线数仓样本规模">
            <div class="warehouse-badge__head">
              <span class="warehouse-badge__pulse"></span>
              <span class="warehouse-badge__label">SQLite ODS→DWD→ADS</span>
              <small v-if="meta.lastRunAt">ETL · {{ formatTimestamp(meta.lastRunAt) }}</small>
            </div>
            <div class="warehouse-badge__stats">
              <div>
                <strong>{{ formatInt(meta.ordersCount) }}</strong>
                <span>笔订单</span>
              </div>
              <div>
                <strong>{{ formatInt(meta.eventsCount) }}</strong>
                <span>条行为埋点</span>
              </div>
              <div>
                <strong>{{ formatInt(meta.customersCount) }}</strong>
                <span>位活跃顾客</span>
              </div>
              <div>
                <strong>{{ formatInt(meta.rulesCount) }}</strong>
                <span>条关联规则</span>
              </div>
            </div>
          </aside>
        </div>

        <div class="insights-toolbar" role="region" aria-label="数据筛选与 ETL 操作">
          <div class="filter-group">
            <span class="filter-group__label">门店范围</span>
            <div class="pill-tabs" role="group" aria-label="门店筛选">
              <button
                v-for="store in storeOptions"
                :key="store.id"
                type="button"
                class="pill-tab"
                :class="{ 'pill-tab--active': selectedStore === store.id }"
                @click="selectedStore = store.id"
              >
                <span>{{ store.label }}</span>
                <small>{{ store.city }}</small>
              </button>
            </div>
          </div>

          <div class="insights-toolbar__right">
            <div class="filter-group">
              <span class="filter-group__label">统计周期</span>
              <div class="pill-tabs" role="group" aria-label="周期筛选">
                <button
                  v-for="day in dayOptions"
                  :key="day.value"
                  type="button"
                  class="pill-tab"
                  :class="{ 'pill-tab--active': selectedDays === day.value }"
                  @click="selectedDays = day.value"
                >
                  {{ day.label }}
                </button>
              </div>
            </div>

            <button
              type="button"
              class="btn btn--outline btn--sm etl-btn"
              :disabled="refreshingEtl"
              @click="handleRefreshEtl"
            >
              <span class="etl-btn__icon" :class="{ 'is-spinning': refreshingEtl }">
                <BaseIcon name="spark" :size="13" />
              </span>
              {{ refreshingEtl ? '正在重算离线 ETL…' : '刷新离线 ETL' }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <main class="insights-main">
      <div class="container">
        <!-- 错误态提示 -->
        <div v-if="overviewError" class="insights-alert" role="alert">
          <BaseIcon name="info" :size="16" />
          <div>
            <strong>数仓指标暂不可用</strong>
            <p>{{ overviewError }}</p>
          </div>
          <button type="button" class="btn btn--outline btn--sm" @click="loadOverview()">重新加载</button>
        </div>

        <!-- 核心 4 张 KPI 指标卡 -->
        <section class="kpi-grid" aria-label="核心经营指标">
          <article class="kpi-card" :class="{ 'is-loading': loadingOverview }">
            <div class="kpi-card__top">
              <span class="kpi-card__en">TOTAL REVENUE</span>
              <span
                class="delta-pill"
                :class="Number(kpi.revenueChangePct || 0) >= 0 ? 'delta-pill--up' : 'delta-pill--down'"
              >
                {{ formatDelta(kpi.revenueChangePct) }} 环比
              </span>
            </div>
            <p class="kpi-card__label">周期总营收</p>
            <strong class="kpi-card__value display-en">{{ formatCurrency(kpi.totalRevenue) }}</strong>
            <p class="kpi-card__meta">累计售出 {{ formatInt(kpi.totalCups) }} 杯 / 份</p>
          </article>

          <article class="kpi-card" :class="{ 'is-loading': loadingOverview }">
            <div class="kpi-card__top">
              <span class="kpi-card__en">ORDER VOLUME</span>
              <span
                class="delta-pill"
                :class="Number(kpi.orderChangePct || 0) >= 0 ? 'delta-pill--up' : 'delta-pill--down'"
              >
                {{ formatDelta(kpi.orderChangePct) }} 环比
              </span>
            </div>
            <p class="kpi-card__label">累计有效订单</p>
            <strong class="kpi-card__value display-en">{{ formatInt(kpi.orderCount) }}</strong>
            <p class="kpi-card__meta">{{ selectedStoreLabel }} · 近 {{ selectedDays }} 天</p>
          </article>

          <article class="kpi-card" :class="{ 'is-loading': loadingOverview }">
            <div class="kpi-card__top">
              <span class="kpi-card__en">AVG ORDER VALUE</span>
              <span class="kpi-chip">优惠码 {{ formatRate(kpi.couponRate) }}</span>
            </div>
            <p class="kpi-card__label">平均客单价</p>
            <strong class="kpi-card__value display-en">{{ formatCurrency(kpi.avgOrderValue, 1) }}</strong>
            <p class="kpi-card__meta">SANWILD10 核销占比与连带率基准</p>
          </article>

          <article class="kpi-card" :class="{ 'is-loading': loadingOverview }">
            <div class="kpi-card__top">
              <span class="kpi-card__en">CONVERSION & BOOKING</span>
              <span class="kpi-chip kpi-chip--gold">预约 {{ formatInt(kpi.bookingCount) }} 笔</span>
            </div>
            <p class="kpi-card__label">端到端下单转化率</p>
            <strong class="kpi-card__value display-en">{{ formatRate(kpi.conversionRate) }}</strong>
            <p class="kpi-card__meta">由页面浏览至提交订单的全链路转化</p>
          </article>
        </section>

        <!-- 双栏核心决策工作区：左列模块 1 大数据看板，右列模块 3 AI 经营分析师 -->
        <div class="insights-workspace">
          <!-- ================= 模块 1：大数据洞察看板 ================= -->
          <div class="bi-column">
            <!-- 1. 三城门店表现对比 + 每日营收脉冲 -->
            <section class="panel" aria-label="三城门店表现对比">
              <header class="panel__head">
                <div>
                  <span class="panel__eyebrow">01 · STORE BENCHMARK & DAILY PULSE</span>
                  <h2 class="panel__title">三城门店表现对比</h2>
                </div>
                <span class="panel__badge">{{ storesList.length }} 家门店 · 点击行可联动筛选</span>
              </header>

              <div v-if="visibleTrend.length" class="trend-strip" aria-label="日营收走势">
                <div class="trend-strip__head">
                  <span>日营收走势（近 {{ visibleTrend.length }} 天）</span>
                  <small>
                    {{ visibleTrend[0]?.date }} — {{ visibleTrend[visibleTrend.length - 1]?.date }}
                  </small>
                </div>
                <div class="trend-bars">
                  <div
                    v-for="day in visibleTrend"
                    :key="day.date"
                    class="trend-bars__col"
                    :title="`${day.date} · 营收 ${formatCurrency(day.revenue)} · ${day.orders} 单`"
                  >
                    <span
                      class="trend-bars__fill"
                      :style="{
                        height: `${Math.max(10, Math.round((Number(day.revenue || 0) / maxTrendRevenue) * 100))}%`,
                      }"
                    ></span>
                  </div>
                </div>
              </div>

              <div class="store-bars">
                <button
                  v-for="store in storesList"
                  :key="store.storeId"
                  type="button"
                  class="store-row"
                  :class="{ 'store-row--active': selectedStore === store.storeId }"
                  @click="selectStoreFilter(store.storeId)"
                >
                  <div class="store-row__head">
                    <div class="store-row__title">
                      <strong>{{ store.storeName }}</strong>
                      <span class="city-tag">{{ store.city }}</span>
                    </div>
                    <div class="store-row__revenue">
                      <strong>{{ formatCurrency(store.revenue) }}</strong>
                      <span>占比 {{ formatRate(store.revenueShare) }}</span>
                    </div>
                  </div>
                  <div class="bar-track">
                    <span
                      class="bar-track__fill"
                      :style="{
                        width: `${Math.max(6, Math.round((Number(store.revenue || 0) / maxStoreRevenue) * 100))}%`,
                      }"
                    ></span>
                  </div>
                  <div class="store-row__meta">
                    <span>订单 {{ formatInt(store.orderCount) }} 笔</span>
                    <span>客单价 {{ formatCurrency(store.avgOrderValue, 1) }}</span>
                    <span>到店预约 {{ formatInt(store.bookingCount) }} 笔</span>
                  </div>
                </button>
              </div>
            </section>

            <!-- 2. 4 步行为转化漏斗 -->
            <section class="panel" aria-label="用户行为转化漏斗">
              <header class="panel__head">
                <div>
                  <span class="panel__eyebrow">02 · BEHAVIOR CONVERSION FUNNEL</span>
                  <h2 class="panel__title">4 步用户行为转化漏斗</h2>
                </div>
                <span class="panel__badge panel__badge--gold">
                  总转化率 {{ formatRate(funnel.overallConversion) }}
                </span>
              </header>

              <div class="funnel-list">
                <div
                  v-for="(step, idx) in funnel.steps"
                  :key="step.key"
                  class="funnel-step"
                  :class="{ 'funnel-step--warn': step.key === worstDropStepKey }"
                >
                  <div class="funnel-step__head">
                    <div class="funnel-step__name">
                      <span class="funnel-step__idx">0{{ idx + 1 }}</span>
                      <strong>{{ step.label }}</strong>
                      <span v-if="step.key === worstDropStepKey" class="warn-pill">最大流失环节</span>
                    </div>
                    <div class="funnel-step__nums">
                      <strong>{{ formatInt(step.sessions) }} 会话</strong>
                      <small>{{ formatInt(step.events) }} 次事件</small>
                    </div>
                  </div>

                  <div class="funnel-bar">
                    <span
                      class="funnel-bar__fill"
                      :style="{
                        width: `${Math.max(4, Math.min(100, toPercentNumber(step.conversionFromStart)))}%`,
                      }"
                    ></span>
                  </div>

                  <div class="funnel-step__foot">
                    <span>较首步留存 {{ formatRate(step.conversionFromStart) }}</span>
                    <div class="funnel-step__right">
                      <span v-if="idx > 0" class="retain-tag">
                        本步留存 {{ formatRate(step.conversionFromPrev) }}
                      </span>
                      <span v-if="idx > 0" class="drop-tag">
                        流失 {{ Math.max(0, 100 - toPercentNumber(step.conversionFromPrev)).toFixed(1) }}%
                      </span>
                      <span v-else class="retain-tag">漏斗入口基准 100%</span>
                    </div>
                  </div>
                </div>
              </div>
            </section>

            <!-- 3. Apriori 商品关联规则 Top 6 -->
            <section class="panel" aria-label="Apriori 商品关联规则">
              <header class="panel__head">
                <div>
                  <span class="panel__eyebrow">03 · MARKET BASKET · APRIORI MINING</span>
                  <h2 class="panel__title">商品关联规则 Top 6</h2>
                </div>
                <span class="panel__badge">2-项集共现 · 按提升度 Lift 排序</span>
              </header>

              <div v-if="associationRules.length" class="rules-list">
                <article
                  v-for="(rule, idx) in associationRules"
                  :key="`${rule.antecedentId}-${rule.consequentId}-${idx}`"
                  class="rule-card"
                >
                  <div class="rule-card__top">
                    <div class="rule-card__pair">
                      <span class="rule-card__rank">#0{{ idx + 1 }}</span>
                      <span class="rule-node">{{ rule.antecedentName }}</span>
                      <span class="rule-arrow" aria-hidden="true">→</span>
                      <span class="rule-node rule-node--target">{{ rule.consequentName }}</span>
                    </div>
                    <span class="lift-badge">Lift {{ formatLift(rule.lift) }}</span>
                  </div>

                  <div class="rule-card__bar">
                    <span
                      class="rule-card__fill"
                      :style="{
                        width: `${Math.max(8, Math.min(100, toPercentNumber(rule.confidence)))}%`,
                      }"
                    ></span>
                  </div>

                  <div class="rule-card__foot">
                    <div class="rule-card__metrics">
                      <span>共现 <strong>{{ formatInt(rule.coCount) }}</strong> 次</span>
                      <span>置信度 <strong>{{ formatRate(rule.confidence) }}</strong></span>
                      <span>支持度 {{ formatRate(rule.support) }}</span>
                    </div>
                    <button
                      type="button"
                      class="rule-ask-btn"
                      :disabled="chatLoading"
                      @click="askAboutRule(rule)"
                    >
                      问 AI 推套餐
                      <BaseIcon name="arrow-up-right" :size="11" />
                    </button>
                  </div>
                </article>
              </div>
              <p v-else class="panel-empty">暂无满足最小支持度阈值的关联规则。</p>
            </section>

            <!-- 4. RFM 5 类客户价值分群 -->
            <section class="panel" aria-label="RFM 客户价值分群">
              <header class="panel__head">
                <div>
                  <span class="panel__eyebrow">04 · RFM CUSTOMER VALUE SEGMENTS</span>
                  <h2 class="panel__title">RFM 五维客户价值分群</h2>
                </div>
                <span class="panel__badge">按近度 R · 频次 F · 金额 M 聚类</span>
              </header>

              <div class="rfm-grid">
                <article
                  v-for="seg in rfmSegments"
                  :key="seg.segmentKey"
                  class="rfm-card"
                  :class="{
                    'rfm-card--alert': isRetainSegment(seg),
                    'rfm-card--vip': isVipSegment(seg),
                  }"
                >
                  <div class="rfm-card__head">
                    <div>
                      <div class="rfm-card__title-row">
                        <h3>{{ seg.segmentLabel }}</h3>
                        <span v-if="isRetainSegment(seg)" class="alert-pill">防流失预警</span>
                        <span v-else-if="isVipSegment(seg)" class="vip-pill">核心资产</span>
                      </div>
                      <p class="rfm-card__desc">{{ seg.description }}</p>
                    </div>
                    <div class="rfm-card__share">
                      <strong>{{ formatRate(seg.customerShare) }}</strong>
                      <small>{{ formatInt(seg.customerCount) }} 人</small>
                    </div>
                  </div>

                  <div class="bar-track bar-track--slim">
                    <span
                      class="bar-track__fill"
                      :class="{ 'bar-track__fill--alert': isRetainSegment(seg) }"
                      :style="{
                        width: `${Math.max(5, Math.min(100, toPercentNumber(seg.customerShare)))}%`,
                      }"
                    ></span>
                  </div>

                  <dl class="rfm-metrics">
                    <div>
                      <dt>均消费</dt>
                      <dd>{{ formatCurrency(seg.avgMonetary, 0) }}</dd>
                    </div>
                    <div>
                      <dt>均频次</dt>
                      <dd>{{ Number(seg.avgFrequency || 0).toFixed(1) }} 次</dd>
                    </div>
                    <div>
                      <dt>最近到店</dt>
                      <dd>{{ Number(seg.avgRecencyDays || 0).toFixed(0) }} 天前</dd>
                    </div>
                    <div>
                      <dt>贡献营收</dt>
                      <dd>{{ formatCurrency(seg.totalRevenue, 0) }}</dd>
                    </div>
                  </dl>

                  <p class="rfm-action">
                    <span>运营建议</span>
                    {{ seg.suggestedAction }}
                  </p>
                </article>
              </div>
            </section>

            <!-- 5. 热销商品 Top 5 + 时段与口味分布 -->
            <section class="panel" aria-label="热销商品与时段分布">
              <header class="panel__head">
                <div>
                  <span class="panel__eyebrow">05 · TOP PRODUCTS & DAYPART DISTRIBUTION</span>
                  <h2 class="panel__title">热销商品 Top 5 与时段分布</h2>
                </div>
                <span class="panel__badge">{{ selectedStoreLabel }} · 近 {{ selectedDays }} 天</span>
              </header>

              <div class="products-list">
                <article
                  v-for="(prod, idx) in topProducts"
                  :key="prod.productId"
                  class="prod-row"
                >
                  <span class="prod-row__rank">0{{ idx + 1 }}</span>
                  <div class="prod-row__thumb">
                    <img
                      v-if="resolveProductImage(prod)"
                      :src="resolveProductImage(prod)"
                      :alt="prod.name"
                      loading="lazy"
                    />
                    <BaseIcon v-else name="cup" :size="16" />
                  </div>
                  <div class="prod-row__body">
                    <div class="prod-row__top">
                      <div>
                        <strong>{{ prod.name }}</strong>
                        <small>{{ prod.en || prod.category }}</small>
                      </div>
                      <div class="prod-row__val">
                        <strong>{{ formatCurrency(prod.revenue) }}</strong>
                        <span>{{ formatInt(prod.qtySold) }} 杯 · {{ formatRate(prod.revenueShare) }}</span>
                      </div>
                    </div>
                    <div class="bar-track bar-track--slim">
                      <span
                        class="bar-track__fill"
                        :style="{
                          width: `${Math.max(6, Math.round((Number(prod.revenue || 0) / maxProductRevenue) * 100))}%`,
                        }"
                      ></span>
                    </div>
                  </div>
                </article>
              </div>

              <div class="time-overview">
                <div v-if="daypartsDisplay.length" class="time-box">
                  <h3 class="sub-heading">时段订单分布</h3>
                  <div class="daypart-list">
                    <div v-for="part in daypartsDisplay" :key="part.label" class="daypart-row">
                      <div class="daypart-row__head">
                        <span>{{ part.label }}</span>
                        <strong>{{ formatInt(part.orders) }} 单 · {{ formatRate(part.share) }}</strong>
                      </div>
                      <div class="bar-track bar-track--slim">
                        <span
                          class="bar-track__fill"
                          :style="{
                            width: `${Math.max(5, Math.min(100, toPercentNumber(part.share)))}%`,
                          }"
                        ></span>
                      </div>
                    </div>
                  </div>
                </div>

                <div v-if="peakHoursDisplay.length" class="time-box">
                  <h3 class="sub-heading">营业高峰小时分布</h3>
                  <div class="hours-chart">
                    <div
                      v-for="item in peakHoursDisplay"
                      :key="item.hour"
                      class="hours-chart__col"
                      :title="`${formatHour(item.hour)} · ${item.orders} 单 · ${formatCurrency(item.revenue)}`"
                    >
                      <span class="hours-chart__num">{{ item.orders }}</span>
                      <div class="hours-chart__track">
                        <span
                          class="hours-chart__fill"
                          :style="{
                            height: `${Math.max(10, Math.round((Number(item.orders || 0) / maxHourOrders) * 100))}%`,
                          }"
                        ></span>
                      </div>
                      <small>{{ shortHour(item.hour) }}</small>
                    </div>
                  </div>
                </div>
              </div>

              <div v-if="optionGroups.length" class="options-summary">
                <div v-for="group in optionGroups" :key="group.key" class="opt-group">
                  <span class="opt-group__title">{{ group.title }}</span>
                  <div class="opt-group__pills">
                    <span v-for="item in group.items" :key="item.label" class="opt-pill">
                      {{ item.label }}
                      <small v-if="item.share !== null">{{ formatRate(item.share, 0) }}</small>
                    </span>
                  </div>
                </div>
              </div>
            </section>
          </div>

          <!-- ================= 模块 3：AI 经营分析师工作台 ================= -->
          <aside class="ai-column" aria-label="AI 经营分析师交互工作台">
            <div class="analyst-panel">
              <!-- AI 头部 -->
              <header class="analyst-head">
                <div class="analyst-head__top">
                  <div>
                    <p class="eyebrow eyebrow--plain">MODULE 03 · AI BUSINESS ANALYST</p>
                    <h2 class="analyst-head__title display">AI 经营分析师</h2>
                  </div>

                  <div class="ai-status-badge">
                    <span
                      class="ai-status-badge__dot"
                      :class="{
                        'ai-status-badge__dot--ready': aiMeta.configured === true,
                        'ai-status-badge__dot--warn': aiMeta.configured === false,
                      }"
                    ></span>
                    <div>
                      <strong>{{ aiMeta.model }}</strong>
                      <small>
                        {{
                          aiMeta.configured === true
                            ? `${aiMeta.provider} · 在线`
                            : aiMeta.configured === false
                              ? '待配置 API Key'
                              : `${aiMeta.provider} · 受控只读工具`
                        }}
                      </small>
                    </div>
                  </div>
                </div>

                <div class="analyst-head__actions">
                  <button
                    type="button"
                    class="btn btn--sm report-cta"
                    :disabled="reportLoading"
                    @click="handleGenerateReport"
                  >
                    <BaseIcon name="spark" :size="14" />
                    {{ reportLoading ? '正在汇总 6 项数仓工具生成周报…' : '一键生成经营诊断周报' }}
                  </button>

                  <button
                    type="button"
                    class="btn btn--outline btn--sm"
                    :disabled="chatLoading || !messages.length"
                    @click="clearChat"
                  >
                    清空对话
                  </button>
                </div>
              </header>

              <!-- 经营诊断周报展示卡片 -->
              <section v-if="reportLoading || reportData || reportError" class="report-card">
                <div class="report-card__head">
                  <div>
                    <span class="report-card__tag">EXECUTIVE WEEKLY REPORT</span>
                    <h3>
                      山野咖啡经营诊断周报
                      <small v-if="reportData">
                        {{ reportData.storeName }} · 近 {{ reportData.days }} 天
                      </small>
                    </h3>
                  </div>

                  <div v-if="reportData" class="report-card__tools">
                    <button type="button" class="mini-btn" @click="copyReport">复制全文</button>
                    <button
                      type="button"
                      class="mini-btn"
                      @click="reportCollapsed = !reportCollapsed"
                    >
                      {{ reportCollapsed ? '展开周报' : '收起周报' }}
                    </button>
                  </div>
                </div>

                <div v-if="reportLoading" class="report-loading">
                  <span class="typing-dots"><i></i><i></i><i></i></span>
                  <span>正在依次拉取门店、商品、漏斗、关联规则、RFM 与时段 6 项真实数仓数据…</span>
                </div>

                <div v-else-if="reportError" class="ai-error" role="alert">
                  <BaseIcon name="info" :size="14" />
                  <p>{{ reportError }}</p>
                </div>

                <div v-else-if="reportData && !reportCollapsed" class="report-card__body">
                  <!-- eslint-disable-next-line vue/no-v-html -->
                  <div class="md-prose" v-html="renderSafeMarkdown(reportData.report)"></div>

                  <div class="report-card__meta">
                    <span>模型：{{ reportData.model || aiMeta.model }}</span>
                    <span v-if="reportData.generatedAt">
                      生成于 {{ formatTimestamp(reportData.generatedAt) }}
                    </span>
                  </div>

                  <div v-if="reportData.toolTrace?.length" class="trace-box">
                    <button
                      type="button"
                      class="trace-toggle"
                      :aria-expanded="reportTraceOpen"
                      @click="reportTraceOpen = !reportTraceOpen"
                    >
                      <span>
                        <BaseIcon name="filter" :size="12" />
                        周报引用的数仓工具与数据依据（{{ reportData.toolTrace.length }} 项）
                      </span>
                      <BaseIcon
                        name="chevron-down"
                        :size="13"
                        class="trace-chevron"
                        :class="{ 'is-open': reportTraceOpen }"
                      />
                    </button>
                    <ul v-if="reportTraceOpen" class="trace-list">
                      <li
                        v-for="(item, idx) in reportData.toolTrace"
                        :key="`${item.tool}-${idx}`"
                        class="trace-item"
                      >
                        <div class="trace-item__head">
                          <code>{{ item.tool }}</code>
                          <strong>{{ item.label }}</strong>
                          <small v-if="formatArgs(item.args)">{{ formatArgs(item.args) }}</small>
                        </div>
                        <p>{{ item.summary }}</p>
                      </li>
                    </ul>
                  </div>
                </div>
              </section>

              <!-- 5 个高频业务问数快捷胶囊 -->
              <div class="analyst-quick">
                <span class="analyst-quick__label">
                  <BaseIcon name="spark" :size="11" />
                  高频业务问数（点击即问）
                </span>
                <div class="analyst-quick__chips">
                  <button
                    v-for="prompt in quickPrompts"
                    :key="prompt"
                    type="button"
                    class="prompt-chip"
                    :disabled="chatLoading"
                    @click="sendQuestion(prompt)"
                  >
                    {{ prompt }}
                  </button>
                </div>
              </div>

              <!-- 多轮问数聊天窗口 -->
              <div ref="messagesBox" class="analyst-messages" aria-live="polite">
                <article class="chat-msg chat-msg--assistant">
                  <div class="chat-msg__meta">
                    <BaseIcon name="spark" :size="12" />
                    <span>山野 AI 经营分析师</span>
                    <small>{{ selectedStoreLabel }} · 近{{ selectedDays }}天</small>
                  </div>
                  <!-- eslint-disable-next-line vue/no-v-html -->
                  <div class="md-prose" v-html="welcomeHtml"></div>
                </article>

                <article
                  v-for="msg in messages"
                  :key="msg.id"
                  class="chat-msg"
                  :class="`chat-msg--${msg.role}`"
                >
                  <div class="chat-msg__meta">
                    <BaseIcon :name="msg.role === 'user' ? 'user' : 'spark'" :size="12" />
                    <span>{{ msg.role === 'user' ? '门店主理人' : '山野 AI 经营分析师' }}</span>
                    <small>{{ msg.scopeLabel }}</small>
                  </div>

                  <p v-if="msg.role === 'user'" class="chat-msg__user-text">{{ msg.content }}</p>
                  <!-- eslint-disable-next-line vue/no-v-html -->
                  <div v-else class="md-prose" v-html="renderSafeMarkdown(msg.content)"></div>

                  <!-- 工具调用轨迹与数据依据（可展开/折叠） -->
                  <div v-if="msg.role === 'assistant' && msg.toolTrace?.length" class="trace-box">
                    <button
                      type="button"
                      class="trace-toggle"
                      :aria-expanded="Boolean(expandedTraces[msg.id])"
                      @click="toggleTrace(msg.id)"
                    >
                      <span>
                        <BaseIcon name="filter" :size="12" />
                        数仓工具调用轨迹与数据依据（调用 {{ msg.toolTrace.length }} 项只读工具 · 零幻觉溯源）
                      </span>
                      <BaseIcon
                        name="chevron-down"
                        :size="13"
                        class="trace-chevron"
                        :class="{ 'is-open': expandedTraces[msg.id] }"
                      />
                    </button>

                    <ul v-if="expandedTraces[msg.id]" class="trace-list">
                      <li
                        v-for="(item, idx) in msg.toolTrace"
                        :key="`${item.tool}-${idx}`"
                        class="trace-item"
                      >
                        <div class="trace-item__head">
                          <code>{{ item.tool }}</code>
                          <strong>{{ item.label }}</strong>
                          <small v-if="formatArgs(item.args)">{{ formatArgs(item.args) }}</small>
                        </div>
                        <p>{{ item.summary }}</p>
                      </li>
                    </ul>
                  </div>
                </article>

                <article v-if="chatLoading" class="chat-msg chat-msg--assistant">
                  <div class="chat-msg__meta">
                    <BaseIcon name="spark" :size="12" />
                    <span>山野 AI 经营分析师</span>
                    <small>{{ aiMeta.model }}</small>
                  </div>
                  <p class="chat-typing">
                    <span>正在调度只读数仓工具并核算数据依据</span>
                    <span class="typing-dots"><i></i><i></i><i></i></span>
                  </p>
                </article>

                <div v-if="chatError" class="ai-error" role="alert">
                  <BaseIcon name="info" :size="14" />
                  <p>{{ chatError }}</p>
                </div>
              </div>

              <!-- 底部输入区 -->
              <form class="analyst-composer" @submit.prevent="sendQuestion()">
                <textarea
                  ref="inputEl"
                  v-model="inputText"
                  class="textarea analyst-composer__input"
                  rows="2"
                  maxlength="500"
                  :placeholder="`针对「${selectedStoreLabel} · 近${selectedDays}天」输入经营问题，如：如何提升武康路店下午茶连带率？（Enter 发送）`"
                  :disabled="chatLoading"
                  @keydown="handleKeydown"
                ></textarea>
                <div class="analyst-composer__foot">
                  <span class="analyst-composer__hint">
                    当前切片：<strong>{{ selectedStoreLabel }}</strong> · 近 {{ selectedDays }} 天 · 按
                    <kbd>Enter</kbd> 发送
                  </span>
                  <button
                    type="submit"
                    class="btn btn--sm"
                    :disabled="chatLoading || !inputText.trim()"
                  >
                    {{ chatLoading ? '分析中…' : '发送问数' }}
                    <BaseIcon name="arrow-right" :size="13" />
                  </button>
                </div>
              </form>
            </div>
          </aside>
        </div>
      </div>
    </main>
  </div>
</template>

<style scoped>
.insights-page {
  min-height: 100vh;
  background: var(--paper);
  color: var(--ink);
}

/* ============ 顶部 Noir 决策台 Header ============ */
.insights-hero {
  padding-top: calc(var(--header-h) + 42px);
  padding-bottom: 30px;
  border-bottom: 1px solid var(--line-strong);
  background:
    radial-gradient(circle at 86% 18%, rgba(212, 155, 84, 0.16), transparent 34%),
    radial-gradient(circle at 14% 92%, rgba(212, 155, 84, 0.08), transparent 30%),
    #12100e;
}

.insights-hero__top {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
}

.insights-hero__eyebrow {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}

.insights-hero__index {
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.14em;
}

.insights-hero__title {
  font-size: clamp(32px, 4.2vw, 54px);
  line-height: 1.1;
  color: var(--ink);
}

.insights-hero__sub {
  max-width: 640px;
  margin-top: 12px;
  color: var(--ink-soft);
  font-size: 13px;
  line-height: 1.8;
}

.warehouse-badge {
  flex: none;
  min-width: 340px;
  padding: 16px 20px;
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background: rgba(14, 13, 12, 0.78);
  box-shadow: var(--shadow-soft);
}

.warehouse-badge__head {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line);
}

.warehouse-badge__pulse {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--gold);
  box-shadow: 0 0 0 4px rgba(240, 202, 134, 0.16);
}

.warehouse-badge__label {
  color: var(--gold);
  font-family: var(--font-mono);
  font-size: 11px;
  letter-spacing: 0.06em;
}

.warehouse-badge__head small {
  margin-left: auto;
  color: var(--muted);
  font-size: 10px;
}

.warehouse-badge__stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-top: 12px;
}

.warehouse-badge__stats strong {
  display: block;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 16px;
  font-weight: 600;
}

.warehouse-badge__stats span {
  display: block;
  margin-top: 2px;
  color: var(--muted);
  font-size: 10px;
}

/* ============ 筛选工具栏 ============ */
.insights-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px 24px;
  margin-top: 26px;
  padding-top: 20px;
  border-top: 1px solid var(--line);
}

.insights-toolbar__right {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.filter-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-group__label {
  color: var(--muted);
  font-size: 11px;
  letter-spacing: 0.08em;
}

.pill-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.pill-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 13px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  background: var(--paper-soft);
  font-size: 12px;
  transition:
    border-color 0.2s ease,
    color 0.2s ease,
    background 0.2s ease;
}

.pill-tab small {
  color: var(--muted);
  font-size: 10px;
}

.pill-tab:hover {
  border-color: var(--line-strong);
  color: var(--gold);
}

.pill-tab--active {
  color: #0e0d0c;
  border-color: var(--clay);
  background: var(--clay);
  font-weight: 600;
}

.pill-tab--active small {
  color: rgba(14, 13, 12, 0.78);
}

.etl-btn {
  min-height: 36px;
  padding: 0 14px;
  gap: 8px;
}

.etl-btn__icon {
  display: inline-flex;
}

.etl-btn__icon.is-spinning {
  animation: spin 1s linear infinite;
}

/* ============ 主体区 & KPI ============ */
.insights-main {
  padding: 28px 0 88px;
}

.insights-alert {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 22px;
  padding: 14px 18px;
  border: 1px solid rgba(194, 91, 73, 0.55);
  border-radius: 3px;
  background: rgba(120, 38, 28, 0.22);
  color: #f0b3a7;
}

.insights-alert p {
  margin-top: 2px;
  font-size: 12px;
  color: var(--ink-soft);
}

.insights-alert button {
  margin-left: auto;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 26px;
}

.kpi-card {
  position: relative;
  padding: 20px 22px 18px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: linear-gradient(160deg, rgba(212, 155, 84, 0.06), transparent 46%), var(--paper-soft);
  transition:
    border-color 0.25s ease,
    transform 0.25s ease;
}

.kpi-card:hover {
  border-color: var(--line-strong);
  transform: translateY(-2px);
}

.kpi-card.is-loading {
  opacity: 0.65;
}

.kpi-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.kpi-card__en {
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.16em;
}

.delta-pill {
  padding: 3px 8px;
  border-radius: 999px;
  font-family: var(--font-display);
  font-size: 10px;
  font-weight: 600;
}

.delta-pill--up {
  color: #8ee09c;
  background: rgba(92, 166, 104, 0.16);
  border: 1px solid rgba(92, 166, 104, 0.35);
}

.delta-pill--down {
  color: #f2a294;
  background: rgba(194, 91, 73, 0.18);
  border: 1px solid rgba(194, 91, 73, 0.4);
}

.kpi-chip {
  padding: 3px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 10px;
}

.kpi-chip--gold {
  color: var(--gold);
  border-color: var(--line-strong);
  background: rgba(212, 155, 84, 0.1);
}

.kpi-card__label {
  margin-top: 12px;
  color: var(--ink-soft);
  font-size: 12px;
}

.kpi-card__value {
  display: block;
  margin-top: 6px;
  color: var(--ink);
  font-size: clamp(26px, 2.5vw, 34px);
  font-weight: 600;
  line-height: 1.1;
}

.kpi-card__meta {
  margin-top: 10px;
  color: var(--muted);
  font-size: 11px;
}

/* ============ 双栏布局 ============ */
.insights-workspace {
  display: grid;
  grid-template-columns: minmax(0, 1.14fr) minmax(420px, 0.94fr);
  gap: 26px;
  align-items: start;
}

.bi-column {
  display: grid;
  gap: 22px;
}

.ai-column {
  position: sticky;
  top: calc(var(--header-h) + 18px);
}

/* ============ BI 卡片通用 ============ */
.panel {
  padding: 22px 24px 24px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper-soft);
}

.panel__head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 16px;
  padding-bottom: 16px;
  margin-bottom: 18px;
  border-bottom: 1px solid var(--line);
}

.panel__eyebrow {
  display: block;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.16em;
}

.panel__title {
  margin-top: 5px;
  font-family: var(--font-serif);
  font-size: 20px;
  font-weight: 500;
  color: var(--ink);
}

.panel__badge {
  padding: 4px 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 10px;
}

.panel__badge--gold {
  color: var(--gold);
  border-color: var(--line-strong);
  background: rgba(212, 155, 84, 0.1);
}

.panel-empty {
  color: var(--muted);
  font-size: 12px;
  padding: 18px 0;
  text-align: center;
}

/* 通用精密数据条 */
.bar-track {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: rgba(242, 236, 225, 0.08);
  overflow: hidden;
}

.bar-track--slim {
  height: 5px;
}

.bar-track__fill {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--forest-deep), var(--gold));
  transition: width 0.45s var(--ease);
}

.bar-track__fill--alert {
  background: linear-gradient(90deg, #a63d2d, #ea846c);
}

/* ============ 1. 走势 + 三城门店对比 ============ */
.trend-strip {
  margin-bottom: 18px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--paper);
}

.trend-strip__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  font-size: 11px;
  color: var(--ink-soft);
}

.trend-strip__head small {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 10px;
}

.trend-bars {
  display: flex;
  align-items: flex-end;
  gap: 4px;
  height: 52px;
}

.trend-bars__col {
  flex: 1;
  height: 100%;
  display: flex;
  align-items: flex-end;
}

.trend-bars__fill {
  width: 100%;
  border-radius: 2px 2px 0 0;
  background: linear-gradient(180deg, var(--gold), rgba(212, 155, 84, 0.35));
  opacity: 0.85;
  transition:
    opacity 0.2s ease,
    height 0.4s var(--ease);
}

.trend-bars__col:hover .trend-bars__fill {
  opacity: 1;
  background: var(--gold);
}

.store-bars {
  display: grid;
  gap: 12px;
}

.store-row {
  width: 100%;
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
  text-align: left;
  transition:
    border-color 0.2s ease,
    background 0.2s ease;
}

.store-row:hover,
.store-row--active {
  border-color: var(--line-strong);
  background: var(--paper-deep);
}

.store-row__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 9px;
}

.store-row__title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.store-row__title strong {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 500;
  color: var(--ink);
}

.city-tag {
  padding: 2px 7px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  color: var(--gold);
  font-size: 10px;
}

.store-row__revenue {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.store-row__revenue strong {
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 15px;
}

.store-row__revenue span {
  color: var(--muted);
  font-size: 11px;
}

.store-row__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 18px;
  margin-top: 9px;
  color: var(--muted);
  font-size: 11px;
}

/* ============ 2. 转化漏斗 ============ */
.funnel-list {
  display: grid;
  gap: 14px;
}

.funnel-step {
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
}

.funnel-step--warn {
  border-color: rgba(212, 118, 84, 0.55);
  background: linear-gradient(90deg, rgba(180, 68, 48, 0.14), transparent 55%), var(--paper);
}

.funnel-step__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}

.funnel-step__name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.funnel-step__idx {
  color: var(--gold);
  font-family: var(--font-mono);
  font-size: 11px;
}

.funnel-step__name strong {
  font-size: 14px;
  font-weight: 500;
}

.warn-pill {
  padding: 2px 7px;
  border-radius: 999px;
  color: #ffd3c7;
  background: rgba(194, 79, 58, 0.35);
  border: 1px solid rgba(235, 118, 96, 0.5);
  font-size: 10px;
}

.funnel-step__nums {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.funnel-step__nums strong {
  font-family: var(--font-display);
  font-size: 13px;
  color: var(--ink);
}

.funnel-step__nums small {
  color: var(--muted);
  font-size: 11px;
}

.funnel-bar {
  height: 9px;
  border-radius: 2px;
  background: rgba(242, 236, 225, 0.07);
  overflow: hidden;
}

.funnel-bar__fill {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, #b8803c, var(--gold));
  transition: width 0.5s var(--ease);
}

.funnel-step--warn .funnel-bar__fill {
  background: linear-gradient(90deg, #b85c3c, #f0a875);
}

.funnel-step__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
  color: var(--muted);
  font-size: 11px;
}

.funnel-step__right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.retain-tag {
  color: var(--ink-soft);
}

.drop-tag {
  color: #f0a18f;
}

/* ============ 3. Apriori 关联规则 ============ */
.rules-list {
  display: grid;
  gap: 12px;
}

.rule-card {
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
  transition: border-color 0.2s ease;
}

.rule-card:hover {
  border-color: var(--line-strong);
}

.rule-card__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.rule-card__pair {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
}

.rule-card__rank {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 11px;
}

.rule-node {
  padding: 3px 9px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--paper-soft);
  color: var(--ink);
  font-size: 12px;
}

.rule-node--target {
  border-color: var(--line-strong);
  color: var(--gold);
}

.rule-arrow {
  color: var(--clay);
  font-weight: 700;
}

.lift-badge {
  flex: none;
  padding: 3px 9px;
  border-radius: 999px;
  color: #0e0d0c;
  background: var(--gold);
  font-family: var(--font-display);
  font-size: 11px;
  font-weight: 700;
}

.rule-card__bar {
  height: 4px;
  margin: 10px 0 9px;
  border-radius: 999px;
  background: rgba(242, 236, 225, 0.08);
  overflow: hidden;
}

.rule-card__fill {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, var(--clay), var(--gold));
}

.rule-card__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}

.rule-card__metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  color: var(--muted);
  font-size: 11px;
}

.rule-card__metrics strong {
  color: var(--ink);
  font-weight: 600;
}

.rule-ask-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 9px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  color: var(--gold);
  font-size: 10px;
  transition:
    background 0.2s ease,
    color 0.2s ease;
}

.rule-ask-btn:hover:not(:disabled) {
  color: #0e0d0c;
  background: var(--gold);
}

.rule-ask-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ============ 4. RFM 五类客户分群 ============ */
.rfm-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.rfm-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 15px 16px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
}

.rfm-card--vip {
  border-color: var(--line-strong);
  background: linear-gradient(155deg, rgba(212, 155, 84, 0.1), transparent 52%), var(--paper);
}

.rfm-card--alert {
  grid-column: 1 / -1;
  border-color: rgba(224, 102, 78, 0.65);
  background: linear-gradient(125deg, rgba(186, 58, 40, 0.18), transparent 58%), var(--paper);
}

.rfm-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}

.rfm-card__title-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
}

.rfm-card__head h3 {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 500;
  color: var(--ink);
}

.alert-pill {
  padding: 2px 8px;
  border-radius: 999px;
  color: #ffe3dc;
  background: rgba(198, 69, 48, 0.45);
  border: 1px solid rgba(240, 122, 100, 0.6);
  font-size: 10px;
  font-weight: 600;
}

.vip-pill {
  padding: 2px 8px;
  border-radius: 999px;
  color: #0e0d0c;
  background: var(--gold);
  font-size: 10px;
  font-weight: 700;
}

.rfm-card__desc {
  margin-top: 4px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.5;
}

.rfm-card__share {
  text-align: right;
  flex: none;
}

.rfm-card__share strong {
  display: block;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 16px;
}

.rfm-card--alert .rfm-card__share strong {
  color: #f7a290;
}

.rfm-card__share small {
  color: var(--muted);
  font-size: 10px;
}

.rfm-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin: 0;
  padding: 8px 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.rfm-metrics dt {
  color: var(--muted);
  font-size: 10px;
}

.rfm-metrics dd {
  margin: 2px 0 0;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 12px;
  font-weight: 600;
}

.rfm-action {
  padding-left: 10px;
  border-left: 2px solid var(--clay);
  color: var(--ink-soft);
  font-size: 11px;
  line-height: 1.65;
}

.rfm-card--alert .rfm-action {
  border-left-color: #e47862;
}

.rfm-action span {
  display: inline-block;
  margin-right: 6px;
  color: var(--gold);
  font-weight: 600;
}

.rfm-card--alert .rfm-action span {
  color: #f7a290;
}

/* ============ 5. 热销商品 + 时段分布 ============ */
.products-list {
  display: grid;
  gap: 11px;
}

.prod-row {
  display: grid;
  grid-template-columns: 24px 42px minmax(0, 1fr);
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
}

.prod-row__rank {
  color: var(--gold);
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 600;
}

.prod-row__thumb {
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border-radius: 2px;
  overflow: hidden;
  border: 1px solid var(--line);
  background: var(--paper-deep);
  color: var(--gold);
}

.prod-row__thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.prod-row__top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 6px;
}

.prod-row__top strong {
  color: var(--ink);
  font-size: 13px;
  font-weight: 500;
}

.prod-row__top small {
  margin-left: 7px;
  color: var(--muted);
  font-size: 10px;
}

.prod-row__val {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex: none;
}

.prod-row__val strong {
  color: var(--gold);
  font-family: var(--font-display);
}

.prod-row__val span {
  color: var(--muted);
  font-size: 11px;
}

.time-overview {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-top: 18px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
}

.time-box {
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
}

.sub-heading {
  margin-bottom: 12px;
  color: var(--gold);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.06em;
}

.daypart-list {
  display: grid;
  gap: 10px;
}

.daypart-row__head {
  display: flex;
  justify-content: space-between;
  margin-bottom: 5px;
  font-size: 11px;
  color: var(--ink-soft);
}

.daypart-row__head strong {
  color: var(--ink);
  font-weight: 500;
}

.hours-chart {
  display: flex;
  align-items: flex-end;
  gap: 5px;
  height: 112px;
}

.hours-chart__col {
  flex: 1;
  min-width: 0;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.hours-chart__num {
  color: var(--muted);
  font-size: 9px;
}

.hours-chart__track {
  flex: 1;
  width: 100%;
  display: flex;
  align-items: flex-end;
  background: rgba(242, 236, 225, 0.05);
  border-radius: 2px;
  overflow: hidden;
}

.hours-chart__fill {
  width: 100%;
  background: linear-gradient(180deg, var(--gold), var(--forest-deep));
  border-radius: 2px 2px 0 0;
}

.hours-chart__col small {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 9px;
}

.options-summary {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
}

.opt-group {
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--paper);
}

.opt-group__title {
  display: block;
  margin-bottom: 7px;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.06em;
}

.opt-group__pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.opt-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 10px;
}

.opt-pill small {
  color: var(--gold);
  font-family: var(--font-display);
}

/* ============ 模块 3：AI 经营分析师工作台 ============ */
.analyst-panel {
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background: var(--paper-soft);
  box-shadow: var(--shadow);
  overflow: hidden;
}

.analyst-head {
  padding: 20px 22px 18px;
  border-bottom: 1px solid var(--line);
  background:
    radial-gradient(circle at 92% 10%, rgba(212, 155, 84, 0.2), transparent 42%),
    #141210;
}

.analyst-head__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.analyst-head__title {
  margin-top: 7px;
  font-size: 24px;
  color: var(--ink);
}

.ai-status-badge {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 8px 11px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: rgba(14, 13, 12, 0.8);
}

.ai-status-badge__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--muted);
}

.ai-status-badge__dot--ready {
  background: #5ca668;
  box-shadow: 0 0 0 4px rgba(92, 166, 104, 0.2);
}

.ai-status-badge__dot--warn {
  background: var(--clay);
  box-shadow: 0 0 0 4px rgba(212, 155, 84, 0.22);
}

.ai-status-badge strong {
  display: block;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.06em;
}

.ai-status-badge small {
  display: block;
  color: var(--muted);
  font-size: 9px;
}

.analyst-head__actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 16px;
}

.report-cta {
  flex: 1;
  min-height: 40px;
  padding: 0 14px;
  gap: 8px;
}

/* 经营诊断周报卡片 */
.report-card {
  border-bottom: 1px solid var(--line-strong);
  background: linear-gradient(180deg, rgba(212, 155, 84, 0.08), transparent 120px), #12100e;
}

.report-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 14px 20px;
  border-bottom: 1px solid var(--line);
}

.report-card__tag {
  display: block;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.16em;
}

.report-card__head h3 {
  margin-top: 3px;
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 500;
  color: var(--ink);
}

.report-card__head h3 small {
  margin-left: 8px;
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 11px;
}

.report-card__tools {
  display: flex;
  align-items: center;
  gap: 6px;
}

.mini-btn {
  padding: 4px 10px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  color: var(--ink-soft);
  font-size: 10px;
  transition:
    background 0.2s ease,
    color 0.2s ease;
}

.mini-btn:hover {
  color: #0e0d0c;
  background: var(--gold);
  border-color: var(--gold);
}

.report-loading {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  color: var(--ink-soft);
  font-size: 12px;
}

.report-card__body {
  max-height: 360px;
  overflow-y: auto;
  padding: 16px 20px;
}

.report-card__meta {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 10px;
}

/* 高频业务问数快捷胶囊 */
.analyst-quick {
  padding: 14px 20px;
  border-bottom: 1px solid var(--line);
  background: var(--paper-soft);
}

.analyst-quick__label {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-bottom: 9px;
  color: var(--gold);
  font-size: 10px;
  letter-spacing: 0.08em;
}

.analyst-quick__chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.prompt-chip {
  padding: 6px 11px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  background: var(--paper);
  font-size: 11px;
  text-align: left;
  line-height: 1.4;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.prompt-chip:hover:not(:disabled) {
  color: var(--gold);
  border-color: var(--line-strong);
  background: var(--paper-deep);
}

.prompt-chip:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 对话窗口 */
.analyst-messages {
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-height: 300px;
  max-height: 490px;
  padding: 18px 20px;
  overflow-y: auto;
  background: var(--paper);
}

.chat-msg {
  max-width: 96%;
  padding: 13px 15px;
  border: 1px solid var(--line);
  border-radius: 3px;
}

.chat-msg--assistant {
  align-self: flex-start;
  background: var(--paper-soft);
}

.chat-msg--user {
  align-self: flex-end;
  border-color: var(--line-strong);
  background: var(--paper-deep);
}

.chat-msg__meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 8px;
  color: var(--gold);
  font-size: 10px;
  letter-spacing: 0.04em;
}

.chat-msg__meta small {
  margin-left: auto;
  color: var(--muted);
  font-size: 9px;
}

.chat-msg__user-text {
  color: var(--ink);
  font-size: 13px;
  line-height: 1.7;
  white-space: pre-wrap;
  word-break: break-word;
}

.chat-typing {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: 12px;
}

.typing-dots {
  display: inline-flex;
  gap: 4px;
}

.typing-dots i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--gold);
  animation: dotPulse 1.1s infinite ease-in-out;
}

.typing-dots i:nth-of-type(2) {
  animation-delay: 0.18s;
}

.typing-dots i:nth-of-type(3) {
  animation-delay: 0.36s;
}

@keyframes dotPulse {
  0%,
  80%,
  100% {
    opacity: 0.25;
    transform: scale(0.8);
  }
  40% {
    opacity: 1;
    transform: scale(1.1);
  }
}

.ai-error {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 11px 13px;
  border: 1px solid rgba(194, 91, 73, 0.55);
  border-radius: 2px;
  color: #f0a89b;
  background: rgba(120, 38, 28, 0.26);
  font-size: 12px;
  line-height: 1.6;
}

/* 数仓工具调用轨迹折叠区 */
.trace-box {
  margin-top: 12px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: rgba(14, 13, 12, 0.65);
  overflow: hidden;
}

.trace-toggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  width: 100%;
  padding: 8px 11px;
  color: var(--gold);
  font-size: 10px;
  text-align: left;
  transition: background 0.2s ease;
}

.trace-toggle:hover {
  background: rgba(212, 155, 84, 0.08);
}

.trace-toggle > span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.trace-chevron {
  transition: transform 0.22s ease;
}

.trace-chevron.is-open {
  transform: rotate(180deg);
}

.trace-list {
  display: grid;
  gap: 8px;
  padding: 10px 11px 11px;
  border-top: 1px solid var(--line);
}

.trace-item {
  padding: 8px 10px;
  border-left: 2px solid var(--line-strong);
  background: rgba(242, 236, 225, 0.03);
}

.trace-item__head {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 4px;
}

.trace-item__head code {
  padding: 1px 6px;
  border-radius: 2px;
  color: var(--gold);
  background: rgba(212, 155, 84, 0.14);
  font-family: var(--font-mono);
  font-size: 10px;
}

.trace-item__head strong {
  color: var(--ink);
  font-size: 11px;
  font-weight: 500;
}

.trace-item__head small {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 10px;
}

.trace-item p {
  color: var(--ink-soft);
  font-size: 11px;
  line-height: 1.55;
}

/* 底部输入区 */
.analyst-composer {
  display: grid;
  gap: 10px;
  padding: 14px 20px 18px;
  border-top: 1px solid var(--line);
  background: var(--paper-soft);
}

.analyst-composer__input {
  min-height: 62px;
  padding: 10px 12px;
  font-size: 12.5px;
  line-height: 1.6;
}

.analyst-composer__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.analyst-composer__hint {
  color: var(--muted);
  font-size: 10px;
}

.analyst-composer__hint strong {
  color: var(--ink-soft);
  font-weight: 500;
}

.analyst-composer__hint kbd {
  padding: 1px 5px;
  border: 1px solid var(--line);
  border-radius: 2px;
  font-family: var(--font-display);
  font-size: 9px;
}

/* ============ 安全 Markdown 排版样式 ============ */
.md-prose {
  color: var(--ink);
  font-size: 12.5px;
  line-height: 1.78;
  word-break: break-word;
}

.md-prose :deep(.md-h) {
  margin: 12px 0 6px;
  color: var(--gold);
  font-family: var(--font-serif);
  font-weight: 600;
  line-height: 1.35;
}

.md-prose :deep(.md-h:first-child) {
  margin-top: 0;
}

.md-prose :deep(.md-h--1),
.md-prose :deep(.md-h--2) {
  font-size: 15px;
  padding-bottom: 4px;
  border-bottom: 1px solid var(--line);
}

.md-prose :deep(.md-h--3),
.md-prose :deep(.md-h--4) {
  font-size: 13.5px;
}

.md-prose :deep(.md-p) {
  margin: 0 0 8px;
}

.md-prose :deep(.md-p:last-child) {
  margin-bottom: 0;
}

.md-prose :deep(strong) {
  color: #fff6e6;
  font-weight: 650;
}

.md-prose :deep(em) {
  color: var(--gold);
  font-style: italic;
}

.md-prose :deep(.md-code) {
  padding: 1px 5px;
  border: 1px solid var(--line);
  border-radius: 2px;
  color: var(--gold);
  background: rgba(212, 155, 84, 0.1);
  font-family: var(--font-mono);
  font-size: 11px;
}

.md-prose :deep(.md-list) {
  margin: 6px 0 10px;
  padding-left: 18px;
}

.md-prose :deep(.md-list--ul) {
  list-style: disc;
}

.md-prose :deep(.md-list--ol) {
  list-style: decimal;
}

.md-prose :deep(.md-list li) {
  margin: 4px 0;
  color: var(--ink-soft);
}

.md-prose :deep(.md-list li::marker) {
  color: var(--clay);
}

.md-prose :deep(.md-quote) {
  margin: 8px 0;
  padding: 6px 10px;
  border-left: 2px solid var(--gold);
  color: var(--ink-soft);
  background: rgba(212, 155, 84, 0.06);
}

.md-prose :deep(.md-hr) {
  margin: 10px 0;
  border: 0;
  border-top: 1px solid var(--line);
}

/* ============ 响应式适配 ============ */
@media (max-width: 1180px) {
  .insights-workspace {
    grid-template-columns: 1fr;
  }

  .ai-column {
    position: static;
    order: -1;
  }
}

@media (max-width: 960px) {
  .insights-hero__top {
    flex-direction: column;
    align-items: flex-start;
  }

  .warehouse-badge {
    width: 100%;
    min-width: 0;
  }

  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .rfm-grid,
  .time-overview,
  .options-summary {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .insights-hero {
    padding-top: calc(var(--header-h) + 24px);
  }

  .warehouse-badge__stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .kpi-grid {
    grid-template-columns: 1fr;
  }

  .panel {
    padding: 16px;
  }

  .rfm-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .analyst-head,
  .analyst-quick,
  .analyst-messages,
  .analyst-composer {
    padding-right: 14px;
    padding-left: 14px;
  }

  .analyst-head__top,
  .analyst-head__actions,
  .analyst-composer__foot {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>

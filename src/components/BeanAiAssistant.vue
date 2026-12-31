<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import { askBeanAi, getAiStatus } from '@/api'
import BaseIcon from './BaseIcon.vue'
import { formatPrice } from '@/utils/format'

const props = defineProps({
  beans: { type: Array, required: true },
  selectedBeanId: { type: String, default: '' },
})

const emit = defineEmits(['update:selectedBeanId'])

const activeBeanId = ref(props.selectedBeanId || '')
const inputText = ref('')
const loading = ref(false)
const errorMessage = ref('')
const messagesBox = ref(null)
const inputEl = ref(null)

const aiMeta = ref({
  configured: null,
  model: 'deepseek-chat',
  provider: 'DeepSeek',
})

const messages = ref([])

watch(
  () => props.selectedBeanId,
  (val) => {
    activeBeanId.value = val || ''
  },
)

const activeBean = computed(() => props.beans.find((bean) => bean.id === activeBeanId.value) || null)

const welcomeMessage = computed(() => {
  if (activeBean.value) {
    const notes = activeBean.value.notes.join('、')
    return `你好，我是山野杯测室的 AI 豆子讲解员。当前已聚焦「${activeBean.value.name}」（${activeBean.value.country} · ${activeBean.value.process} · ${activeBean.value.roast}，风味偏向${notes}）。你可以问我它的风味表现、在家手冲参数怎么微调，或者它和其他豆子的区别。`
  }
  return '你好，我是山野杯测室的 AI 豆子讲解员。本季我们准备了 5 支单品豆（耶加雪菲、慧兰、保山、涅里、翡翠庄园）。告诉我你平时喜欢的口味，或点选任意一支豆子，我来帮你挑豆与讲解。'
})

const quickPrompts = computed(() => {
  if (activeBean.value) {
    const name = activeBean.value.name
    return [
      `用通俗的话讲讲「${name}」喝起来是什么味道？`,
      `「${name}」在家手冲怎么冲才不苦不涩？`,
      `「${name}」和店里其他豆子比有什么特点？`,
      `这支豆子适合冰冲或配牛奶吗？配什么点心好？`,
    ]
  }
  return [
    '我平时怕酸、喜欢甜感醇厚一点，推荐哪支豆子？',
    '水洗、日晒、厌氧三种处理法喝起来有什么区别？',
    '哪支豆子最适合做冷萃，或者配牛奶做拿铁？',
    '翡翠庄园为什么卖 ¥268/100g？值不值得试？',
  ]
})

function selectBean(id) {
  activeBeanId.value = id
  emit('update:selectedBeanId', id)
}

async function scrollToBottom() {
  await nextTick()
  if (messagesBox.value) {
    messagesBox.value.scrollTop = messagesBox.value.scrollHeight
  }
}

async function sendQuestion(rawText) {
  const content = String(rawText ?? inputText.value).trim()
  if (!content || loading.value) return

  errorMessage.value = ''
  inputText.value = ''

  messages.value.push({
    id: `u-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    role: 'user',
    content,
    beanName: activeBean.value ? activeBean.value.name : '全部豆单',
  })
  await scrollToBottom()

  loading.value = true
  try {
    const history = messages.value.slice(-10).map((item) => ({
      role: item.role,
      content: item.content,
    }))

    const data = await askBeanAi({
      messages: history,
      beanId: activeBeanId.value || null,
    })

    if (data?.model) {
      aiMeta.value.model = data.model
      aiMeta.value.configured = true
    }

    messages.value.push({
      id: `a-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      role: 'assistant',
      content: data?.reply || '暂时没有收到回答，请再试一次。',
      beanName: data?.beanName || (activeBean.value ? activeBean.value.name : '全部豆单'),
      model: data?.model || aiMeta.value.model,
    })
  } catch (error) {
    errorMessage.value = error?.message || 'AI 讲解请求失败，请确认 FastAPI 后端已启动并填写 DeepSeek API Key'
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

function handleKeydown(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    sendQuestion()
  }
}

function clearChat() {
  messages.value = []
  errorMessage.value = ''
}

function focusInput(beanId, autoAskText = '') {
  if (typeof beanId === 'string') {
    selectBean(beanId)
  }
  nextTick(() => {
    inputEl.value?.focus()
    if (autoAskText) {
      sendQuestion(autoAskText)
    }
  })
}

defineExpose({ focusInput, selectBean })

onMounted(async () => {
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
    // 后端未启动时保持静默，待发送提问时再提示
  }
})
</script>

<template>
  <section id="bean-ai-guide" class="bean-ai" aria-label="AI 咖啡豆讲解员">
    <div class="container">
      <div class="bean-ai__panel">
        <header class="bean-ai__head">
          <div>
            <p class="eyebrow eyebrow--plain">AI CUPPING GUIDE / 豆子智能讲解</p>
            <h2 class="bean-ai__title display">
              拿不准选哪支？<br /><em>问问杯测室 AI 讲解员。</em>
            </h2>
          </div>

          <div class="bean-ai__badge">
            <span
              class="bean-ai__dot"
              :class="{
                'bean-ai__dot--ready': aiMeta.configured === true,
                'bean-ai__dot--warn': aiMeta.configured === false,
              }"
            ></span>
            <div>
              <strong>{{ aiMeta.model }}</strong>
              <small>
                {{
                  aiMeta.configured === true
                    ? `${aiMeta.provider} · 已就绪`
                    : aiMeta.configured === false
                      ? '待配置 backend/.env API Key'
                      : `${aiMeta.provider} · 实时豆单知识库`
                }}
              </small>
            </div>
          </div>
        </header>

        <div class="bean-ai__scope" role="group" aria-label="选择要提问的咖啡豆">
          <span class="bean-ai__scope-label">讲解对象</span>
          <div class="bean-ai__tabs">
            <button
              type="button"
              class="bean-ai__tab"
              :class="{ 'bean-ai__tab--active': !activeBeanId }"
              @click="selectBean('')"
            >
              全部 5 支豆子
            </button>
            <button
              v-for="bean in beans"
              :key="bean.id"
              type="button"
              class="bean-ai__tab"
              :class="{ 'bean-ai__tab--active': activeBeanId === bean.id }"
              @click="selectBean(bean.id)"
            >
              {{ bean.name }}
              <small>{{ bean.process }}</small>
            </button>
          </div>
        </div>

        <div v-if="activeBean" class="bean-ai__focus">
          <div class="bean-ai__focus-main">
            <strong>{{ activeBean.name }}</strong>
            <span>{{ activeBean.country }} · {{ activeBean.region }}</span>
            <span>{{ activeBean.process }} · {{ activeBean.roast }}</span>
            <span>SCA {{ activeBean.score }}</span>
            <span>{{ formatPrice(activeBean.price) }}/{{ activeBean.weight }}</span>
          </div>
          <div class="bean-ai__focus-notes">
            <span v-for="note in activeBean.notes" :key="note">{{ note }}</span>
          </div>
        </div>

        <div class="bean-ai__quick">
          <span class="bean-ai__quick-label">
            <BaseIcon name="spark" :size="12" />
            快捷提问
          </span>
          <div class="bean-ai__chips">
            <button
              v-for="prompt in quickPrompts"
              :key="prompt"
              type="button"
              class="bean-ai__chip"
              :disabled="loading"
              @click="sendQuestion(prompt)"
            >
              {{ prompt }}
            </button>
          </div>
        </div>

        <div ref="messagesBox" class="bean-ai__messages" aria-live="polite">
          <article class="bean-ai__msg bean-ai__msg--assistant">
            <div class="bean-ai__msg-meta">
              <BaseIcon name="bean" :size="12" />
              <span>山野杯测室</span>
              <small>{{ activeBean ? activeBean.name : '当季全豆单' }}</small>
            </div>
            <p class="bean-ai__msg-text">{{ welcomeMessage }}</p>
          </article>

          <article
            v-for="msg in messages"
            :key="msg.id"
            class="bean-ai__msg"
            :class="`bean-ai__msg--${msg.role}`"
          >
            <div class="bean-ai__msg-meta">
              <BaseIcon :name="msg.role === 'user' ? 'user' : 'spark'" :size="12" />
              <span>{{ msg.role === 'user' ? '你' : '山野 AI 讲解员' }}</span>
              <small>{{ msg.beanName }}</small>
            </div>
            <p class="bean-ai__msg-text">{{ msg.content }}</p>
          </article>

          <article v-if="loading" class="bean-ai__msg bean-ai__msg--assistant bean-ai__msg--loading">
            <div class="bean-ai__msg-meta">
              <BaseIcon name="spark" :size="12" />
              <span>山野 AI 讲解员</span>
              <small>{{ aiMeta.model }}</small>
            </div>
            <p class="bean-ai__typing">
              <span>杯测师正在整理风味笔记</span>
              <i></i><i></i><i></i>
            </p>
          </article>

          <div v-if="errorMessage" class="bean-ai__error" role="alert">
            <BaseIcon name="info" :size="14" />
            <p>{{ errorMessage }}</p>
          </div>
        </div>

        <form class="bean-ai__composer" @submit.prevent="sendQuestion()">
          <textarea
            ref="inputEl"
            v-model="inputText"
            class="textarea bean-ai__input"
            rows="2"
            maxlength="500"
            :placeholder="
              activeBean
                ? `关于「${activeBean.name}」，想了解风味、冲煮参数还是搭配？（Enter 发送，Shift+Enter 换行）`
                : '输入你想了解的咖啡豆问题，例如：怕酸推荐哪支？水洗和日晒怎么选？（Enter 发送）'
            "
            :disabled="loading"
            @keydown="handleKeydown"
          ></textarea>

          <div class="bean-ai__actions">
            <p class="bean-ai__hint">
              结合山野咖啡实时豆单回答 · 按 <kbd>Enter</kbd> 发送
            </p>
            <div class="bean-ai__btns">
              <button
                v-if="messages.length"
                type="button"
                class="btn btn--outline btn--sm"
                :disabled="loading"
                @click="clearChat"
              >
                清空对话
              </button>
              <button
                type="submit"
                class="btn btn--sm"
                :disabled="loading || !inputText.trim()"
              >
                {{ loading ? '思考中…' : '向 AI 提问' }}
                <BaseIcon name="arrow-right" :size="14" />
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  </section>
</template>

<style scoped>
.bean-ai {
  padding: clamp(56px, 7vw, 96px) 0;
  background: var(--paper-soft);
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.bean-ai__panel {
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background: var(--paper);
  box-shadow: var(--shadow-soft);
  overflow: hidden;
}

.bean-ai__head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
  padding: 28px 30px 24px;
  border-bottom: 1px solid var(--line);
  background:
    radial-gradient(circle at 90% 10%, rgba(212, 155, 84, 0.14), transparent 36%),
    var(--paper-soft);
}

.bean-ai__title {
  margin-top: 10px;
  font-size: clamp(26px, 3.2vw, 40px);
  line-height: 1.2;
}

.bean-ai__title em {
  color: var(--clay);
  font-style: italic;
}

.bean-ai__badge {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  flex: none;
  padding: 10px 14px;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--paper);
}

.bean-ai__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--muted);
}

.bean-ai__dot--ready {
  background: #5ca668;
  box-shadow: 0 0 0 4px rgba(92, 166, 104, 0.18);
}

.bean-ai__dot--warn {
  background: var(--clay);
  box-shadow: 0 0 0 4px rgba(212, 155, 84, 0.2);
}

.bean-ai__badge strong {
  display: block;
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.08em;
}

.bean-ai__badge small {
  display: block;
  margin-top: 2px;
  color: var(--muted);
  font-size: 9px;
}

.bean-ai__scope {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 30px;
  border-bottom: 1px solid var(--line);
  background: var(--paper);
}

.bean-ai__scope-label {
  flex: none;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.08em;
}

.bean-ai__tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.bean-ai__tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 32px;
  padding: 0 12px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  background: var(--paper-soft);
  font-size: 11px;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.bean-ai__tab small {
  color: var(--muted);
  font-size: 9px;
}

.bean-ai__tab:hover {
  border-color: var(--line-strong);
  color: var(--ink);
}

.bean-ai__tab--active {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
  font-weight: 600;
}

.bean-ai__tab--active small {
  color: inherit;
  opacity: 0.8;
}

.bean-ai__focus {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 12px 30px;
  border-bottom: 1px solid var(--line);
  background: var(--paper-deep);
}

.bean-ai__focus-main {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  font-size: 11px;
  color: var(--ink-soft);
}

.bean-ai__focus-main strong {
  color: var(--clay);
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 500;
}

.bean-ai__focus-notes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.bean-ai__focus-notes span {
  padding: 2px 8px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  color: var(--ink);
  font-size: 10px;
}

.bean-ai__quick {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 14px 30px;
  border-bottom: 1px solid var(--line);
  background: var(--paper-soft);
}

.bean-ai__quick-label {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  flex: none;
  padding-top: 6px;
  color: var(--clay);
  font-size: 10px;
  letter-spacing: 0.06em;
}

.bean-ai__chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.bean-ai__chip {
  padding: 6px 12px;
  border: 1px solid var(--line);
  border-radius: 2px;
  color: var(--ink-soft);
  background: var(--paper);
  font-size: 11px;
  text-align: left;
  transition:
    color 0.2s ease,
    border-color 0.2s ease,
    transform 0.2s ease;
}

.bean-ai__chip:hover:not(:disabled) {
  color: var(--clay);
  border-color: var(--line-strong);
  transform: translateY(-1px);
}

.bean-ai__chip:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.bean-ai__messages {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-height: 240px;
  max-height: 440px;
  padding: 24px 30px;
  overflow-y: auto;
  background: var(--paper);
}

.bean-ai__msg {
  max-width: min(760px, 90%);
  padding: 14px 18px;
  border: 1px solid var(--line);
  border-radius: 3px;
}

.bean-ai__msg--assistant {
  align-self: flex-start;
  background: var(--paper-soft);
}

.bean-ai__msg--user {
  align-self: flex-end;
  border-color: var(--line-strong);
  background: var(--paper-deep);
}

.bean-ai__msg-meta {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-bottom: 8px;
  color: var(--clay);
  font-size: 10px;
  letter-spacing: 0.05em;
}

.bean-ai__msg-meta small {
  margin-left: auto;
  color: var(--muted);
  font-size: 9px;
}

.bean-ai__msg-text {
  color: var(--ink);
  font-size: 13px;
  line-height: 1.85;
  white-space: pre-wrap;
  word-break: break-word;
}

.bean-ai__typing {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--muted);
  font-size: 12px;
}

.bean-ai__typing i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--clay);
  animation: aiPulse 1.1s infinite ease-in-out;
}

.bean-ai__typing i:nth-of-type(2) {
  animation-delay: 0.18s;
}

.bean-ai__typing i:nth-of-type(3) {
  animation-delay: 0.36s;
}

@keyframes aiPulse {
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

.bean-ai__error {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 12px 14px;
  border: 1px solid rgba(194, 91, 73, 0.55);
  border-radius: 2px;
  color: #e9a395;
  background: rgba(120, 38, 28, 0.24);
  font-size: 12px;
  line-height: 1.65;
}

.bean-ai__composer {
  display: grid;
  gap: 12px;
  padding: 18px 30px 22px;
  border-top: 1px solid var(--line);
  background: var(--paper-soft);
}

.bean-ai__input {
  min-height: 68px;
  padding: 12px 14px;
  font-size: 13px;
  line-height: 1.6;
  resize: vertical;
}

.bean-ai__actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.bean-ai__hint {
  color: var(--muted);
  font-size: 10px;
}

.bean-ai__hint kbd {
  padding: 1px 5px;
  border: 1px solid var(--line);
  border-radius: 2px;
  font-family: var(--font-display);
  font-size: 9px;
}

.bean-ai__btns {
  display: flex;
  align-items: center;
  gap: 10px;
}

@media (max-width: 760px) {
  .bean-ai__head,
  .bean-ai__scope,
  .bean-ai__focus,
  .bean-ai__quick,
  .bean-ai__messages,
  .bean-ai__composer {
    padding-right: 18px;
    padding-left: 18px;
  }

  .bean-ai__head,
  .bean-ai__scope,
  .bean-ai__quick,
  .bean-ai__actions {
    align-items: flex-start;
    flex-direction: column;
  }

  .bean-ai__msg {
    max-width: 100%;
  }

  .bean-ai__btns {
    width: 100%;
    justify-content: flex-end;
  }
}
</style>

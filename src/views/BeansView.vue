<script setup>
import { computed, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { beans, processes } from '@/data/beans'
import { useFavoriteStore } from '@/stores/favorites'
import { useUiStore } from '@/stores/ui'
import PageHero from '@/components/PageHero.vue'
import BeanCard from '@/components/BeanCard.vue'
import BeanAiAssistant from '@/components/BeanAiAssistant.vue'
import BrewCalculator from '@/components/BrewCalculator.vue'
import EmptyState from '@/components/EmptyState.vue'
import BaseIcon from '@/components/BaseIcon.vue'

const favorites = useFavoriteStore()
const { ids, count } = storeToRefs(favorites)
const ui = useUiStore()

const process = ref('全部')
const onlySaved = ref(false)
const aiBeanId = ref('')
const aiAssistant = ref(null)

const filtered = computed(() => {
  return beans.filter((bean) => {
    const matchProcess = process.value === '全部' || bean.process === process.value
    const matchSaved = !onlySaved.value || ids.value.includes(bean.id)
    return matchProcess && matchSaved
  })
})

const steps = [
  { index: '01', title: '称豆', text: '15g 咖啡豆，中细研磨，像白砂糖。' },
  { index: '02', title: '注水', text: '92°C，225g 水，分三段稳定绕圈。' },
  { index: '03', title: '等待', text: '约 2 分 30 秒，让香气慢慢落下。' },
]

function toggleFavorite(id) {
  const bean = beans.find((item) => item.id === id)
  favorites.toggle(id)
  ui.notify(favorites.has(id) ? `已收藏 ${bean.name}` : `已取消收藏 ${bean.name}`)
}

function resetFilters() {
  process.value = '全部'
  onlySaved.value = false
}

function askBeanWithAi(beanId) {
  aiBeanId.value = beanId
  const el = document.getElementById('bean-ai-guide')
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
  aiAssistant.value?.focusInput(beanId)
}
</script>

<template>
  <div class="beans-page">
    <PageHero
      index="03"
      eyebrow="SINGLE ORIGIN / 单一产地"
      title="咖啡豆档案"
      en="BEANS"
      intro="五支豆子，五种风土。我们把产地、处理法与烘焙曲线写在这里，也把每一支豆子的脾气告诉你。"
    >
      <template #aside>
        <div class="origin-wheel" aria-hidden="true">
          <span class="origin-wheel__ring origin-wheel__ring--one"></span>
          <span class="origin-wheel__ring origin-wheel__ring--two"></span>
          <span class="origin-wheel__center">
            <strong class="display-en">05</strong>
            <small>ORIGINS<br />IN SEASON</small>
          </span>
          <span class="origin-wheel__note origin-wheel__note--one">ETHIOPIA</span>
          <span class="origin-wheel__note origin-wheel__note--two">COLOMBIA</span>
          <span class="origin-wheel__note origin-wheel__note--three">YUNNAN</span>
          <span class="origin-wheel__note origin-wheel__note--four">PANAMA</span>
        </div>
      </template>
    </PageHero>

    <section class="section beans-body">
      <div class="container">
        <div class="filter-row">
          <div class="process-tabs" role="group" aria-label="处理法筛选">
            <button
              v-for="item in processes"
              :key="item"
              type="button"
              class="process-tab"
              :class="{ 'process-tab--active': process === item }"
              @click="process = item"
            >
              {{ item }}
              <small v-if="item === '全部'">{{ beans.length }}</small>
            </button>
          </div>

          <button
            type="button"
            class="saved-filter"
            :class="{ 'saved-filter--active': onlySaved }"
            :aria-pressed="onlySaved"
            @click="onlySaved = !onlySaved"
          >
            <BaseIcon name="heart" :size="14" :filled="onlySaved" />
            我的豆单
            <small>{{ count }}</small>
          </button>
        </div>

        <div class="bean-meta">
          <p>
            <span>SEASON 2026 / AUTUMN</span>
            本季豆单 · {{ filtered.length }} 支
          </p>
          <p class="bean-meta__note">每周三烘焙，发货前养豆 3–5 天。</p>
        </div>

        <div v-if="filtered.length" class="bean-grid">
          <BeanCard
            v-for="(bean, index) in filtered"
            :key="bean.id"
            :bean="bean"
            :index="index"
            :saved="ids.includes(bean.id)"
            @favorite="toggleFavorite"
            @ask-ai="askBeanWithAi"
          />
        </div>

        <EmptyState
          v-else
          icon="heart"
          title="还没有收藏的豆子"
          description="在豆卡右上角点一下爱心，把喜欢的风味留在这里。"
          action-text="看看全部豆单"
          @action="resetFilters"
        />

        <div class="bean-quote">
          <BaseIcon name="quote" :size="28" :stroke-width="1" />
          <p class="display">“好咖啡没有标准答案，<br />只有你喜欢的味道。”</p>
          <span>山野手记 / 杯测室</span>
        </div>
      </div>
    </section>

    <BeanAiAssistant ref="aiAssistant" v-model:selected-bean-id="aiBeanId" :beans="beans" />

    <section class="brew-section">
      <div class="container brew-grid">
        <div class="brew-copy" v-reveal>
          <p class="eyebrow eyebrow--plain">BREW AT HOME / 在家冲煮</p>
          <h2 class="brew-copy__title display">冲一杯好咖啡，<br /><em>不必很复杂。</em></h2>
          <p class="brew-copy__desc">
            一只滤杯、一壶热水、一台能称重的厨房秤，就够了。先固定粉水比，再慢慢调整研磨度，你会找到属于自己的那一杯。
          </p>

          <div class="brew-steps">
            <div v-for="step in steps" :key="step.index" class="brew-step">
              <span>{{ step.index }}</span>
              <div>
                <strong>{{ step.title }}</strong>
                <p>{{ step.text }}</p>
              </div>
            </div>
          </div>

          <RouterLink to="/menu" class="btn btn--ghost-light brew-copy__btn">
            不想自己冲？来店里
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
        </div>

        <BrewCalculator v-reveal="120" />
      </div>
    </section>

    <section class="section flavor-guide">
      <div class="container">
        <div class="flavor-guide__head">
          <p class="eyebrow">TASTING NOTES / 风味词典</p>
          <h2 class="display">别急着说“好苦”。</h2>
        </div>
        <div class="flavor-guide__grid">
          <article v-reveal>
            <span>01 / FLORAL</span>
            <h3 class="display">花香</h3>
            <p>像茉莉、橙花或白玫瑰。通常出现在浅烘的非洲豆里，温度降下来后更明显。</p>
          </article>
          <article v-reveal="80">
            <span>02 / ACIDITY</span>
            <h3 class="display">酸质</h3>
            <p>不是“坏掉的酸”，而是柑橘、莓果般的明亮感。它让一杯咖啡喝起来有精神。</p>
          </article>
          <article v-reveal="160">
            <span>03 / SWEETNESS</span>
            <h3 class="display">甜感</h3>
            <p>焦糖、红糖或蜂蜜。好的甜感来自烘焙与萃取，不需要额外加糖。</p>
          </article>
          <article v-reveal="240">
            <span>04 / BODY</span>
            <h3 class="display">醇厚</h3>
            <p>咖啡在舌头上的重量感。从清爽的茶感到浓郁的奶油感，都可以被感知。</p>
          </article>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.origin-wheel {
  position: relative;
  width: 250px;
  height: 250px;
}

.origin-wheel__ring {
  position: absolute;
  border: 1px solid var(--line);
  border-radius: 50%;
}

.origin-wheel__ring--one {
  inset: 0;
  border-style: dashed;
  animation: spin 48s linear infinite;
}

.origin-wheel__ring--two {
  inset: 32px;
}

.origin-wheel__center {
  position: absolute;
  inset: 70px;
  display: grid;
  place-items: center;
  align-content: center;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  background: var(--paper-soft);
  text-align: center;
}

.origin-wheel__center strong {
  color: var(--clay);
  font-size: 42px;
  font-weight: 400;
  line-height: 0.9;
}

.origin-wheel__center small {
  margin-top: 5px;
  color: var(--muted);
  font-size: 6px;
  letter-spacing: 0.1em;
  line-height: 1.5;
}

.origin-wheel__note {
  position: absolute;
  color: var(--page-hero-text, var(--muted));
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.12em;
}

.origin-wheel__note--one {
  top: 12px;
  left: 48%;
}

.origin-wheel__note--two {
  top: 48%;
  right: 8px;
  writing-mode: vertical-rl;
}

.origin-wheel__note--three {
  bottom: 10px;
  left: 46%;
}

.origin-wheel__note--four {
  top: 48%;
  left: 8px;
  writing-mode: vertical-rl;
}

.beans-body {
  background: var(--paper);
}

.filter-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding-bottom: 22px;
  border-bottom: 1px solid var(--line);
}

.process-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.process-tab {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
  padding: 0 14px;
  border-bottom: 1px solid transparent;
  color: var(--muted);
  font-size: 11px;
  transition: color 0.25s ease, border-color 0.25s ease;
}

.process-tab small {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
}

.process-tab:hover,
.process-tab--active {
  color: var(--ink);
  border-color: var(--clay);
}

.saved-filter {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 38px;
  padding: 0 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 10px;
  transition:
    color 0.25s ease,
    border-color 0.25s ease,
    background 0.25s ease;
}

.saved-filter small {
  display: grid;
  place-items: center;
  min-width: 16px;
  height: 16px;
  border-radius: 50%;
  background: rgba(28, 36, 29, 0.06);
  font-family: var(--font-display);
  font-size: 7px;
}

.saved-filter:hover {
  color: var(--clay);
  border-color: var(--clay);
}

.saved-filter--active {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.saved-filter--active small {
  color: var(--forest);
  background: var(--gold);
}

.bean-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
  padding: 18px 0;
  color: var(--muted);
  font-size: 9px;
}

.bean-meta p:first-child {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.bean-meta span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.1em;
}

.bean-meta__note {
  font-size: 8px;
}

.bean-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.bean-quote {
  display: grid;
  justify-items: center;
  gap: 16px;
  margin-top: 64px;
  padding: 39px 20px;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  text-align: center;
}

.bean-quote svg {
  color: var(--clay);
  opacity: 0.7;
}

.bean-quote p {
  font-size: clamp(25px, 3.2vw, 40px);
  line-height: 1.55;
}

.bean-quote span {
  color: var(--muted);
  font-size: 8px;
  letter-spacing: 0.12em;
}

.brew-section {
  padding: clamp(70px, 9vw, 120px) 0;
  color: var(--paper);
  background:
    radial-gradient(circle at 15% 20%, rgba(199, 161, 101, 0.12), transparent 25%),
    var(--forest);
}

.brew-grid {
  display: grid;
  grid-template-columns: 0.9fr 1.1fr;
  align-items: center;
  gap: clamp(40px, 7vw, 100px);
}

.brew-copy__title {
  margin-top: 22px;
  font-size: clamp(38px, 4.8vw, 65px);
  line-height: 1.18;
}

.brew-copy__title em {
  color: var(--gold);
  font-style: italic;
}

.brew-copy__desc {
  max-width: 430px;
  margin-top: 19px;
  color: rgba(243, 238, 228, 0.55);
  font-size: 12px;
  line-height: 1.9;
}

.brew-steps {
  display: grid;
  gap: 0;
  margin-top: 29px;
  border-top: 1px solid rgba(243, 238, 228, 0.16);
}

.brew-step {
  display: grid;
  grid-template-columns: 35px 1fr;
  gap: 12px;
  padding: 13px 0;
  border-bottom: 1px solid rgba(243, 238, 228, 0.16);
}

.brew-step > span {
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 9px;
}

.brew-step strong {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 400;
}

.brew-step p {
  margin-top: 1px;
  color: rgba(243, 238, 228, 0.45);
  font-size: 9px;
}

.brew-copy__btn {
  margin-top: 25px;
}

.flavor-guide {
  background: var(--paper-soft);
}

.flavor-guide__head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 30px;
  padding-bottom: 30px;
  border-bottom: 1px solid var(--line);
}

.flavor-guide__head h2 {
  font-size: clamp(32px, 4vw, 52px);
}

.flavor-guide__grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
}

.flavor-guide__grid article {
  padding: 28px 22px 10px;
  border-right: 1px solid var(--line);
}

.flavor-guide__grid article:first-child {
  padding-left: 0;
}

.flavor-guide__grid article:last-child {
  border-right: 0;
}

.flavor-guide__grid span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.1em;
}

.flavor-guide__grid h3 {
  margin-top: 16px;
  font-size: 28px;
}

.flavor-guide__grid p {
  margin-top: 10px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.85;
}

@media (max-width: 980px) {
  .bean-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .brew-grid {
    grid-template-columns: 1fr;
  }

  .flavor-guide__grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .flavor-guide__grid article:nth-child(2) {
    border-right: 0;
  }

  .flavor-guide__grid article:nth-child(3),
  .flavor-guide__grid article:nth-child(4) {
    border-top: 1px solid var(--line);
  }
}

@media (max-width: 640px) {
  .origin-wheel {
    width: 210px;
    height: 210px;
  }

  .origin-wheel__center {
    inset: 57px;
  }

  .filter-row {
    align-items: flex-start;
    flex-direction: column;
    gap: 12px;
  }

  .bean-meta {
    align-items: flex-start;
    flex-direction: column;
    gap: 5px;
  }

  .bean-grid {
    grid-template-columns: 1fr;
  }

  .flavor-guide__head {
    align-items: flex-start;
    flex-direction: column;
  }

  .flavor-guide__grid {
    grid-template-columns: 1fr;
  }

  .flavor-guide__grid article,
  .flavor-guide__grid article:first-child {
    padding: 22px 0;
    border-right: 0;
    border-bottom: 1px solid var(--line);
  }
}
</style>

<script setup>
import { computed, watchEffect } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import { beans, findBean } from '@/data/beans'
import { useCartStore } from '@/stores/cart'
import { useFavoriteStore } from '@/stores/favorites'
import { useUiStore } from '@/stores/ui'
import { formatPrice } from '@/utils/format'
import BaseIcon from '@/components/BaseIcon.vue'
import FlavorMeter from '@/components/FlavorMeter.vue'
import BeanAiAssistant from '@/components/BeanAiAssistant.vue'
import EmptyState from '@/components/EmptyState.vue'

const route = useRoute()
const cart = useCartStore()
const favorites = useFavoriteStore()
const { ids } = storeToRefs(favorites)
const ui = useUiStore()

const bean = computed(() => findBean(String(route.params.id)))
const beanIndex = computed(() => beans.findIndex((item) => item.id === bean.value?.id))
const prevBean = computed(() => beans[(beanIndex.value - 1 + beans.length) % beans.length])
const nextBean = computed(() => beans[(beanIndex.value + 1) % beans.length])
const saved = computed(() => (bean.value ? ids.value.includes(bean.value.id) : false))

watchEffect(() => {
  if (bean.value) document.title = `${bean.value.name} · 山野咖啡豆档案`
})

function toggleFavorite() {
  if (!bean.value) return
  favorites.toggle(bean.value.id)
  ui.notify(saved.value ? `已收藏 ${bean.value.name}` : `已取消收藏 ${bean.value.name}`)
}

function scrollToAiGuide() {
  document.getElementById('bean-ai-guide')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function addBean() {
  if (!bean.value) return
  cart.addItem({
    product: {
      id: `bean-${bean.value.id}`,
      name: `${bean.value.name} 咖啡豆`,
      en: bean.value.en,
      image: bean.value.image,
      price: bean.value.price,
    },
    options: [
      {
        key: 'weight',
        groupLabel: '规格',
        value: bean.value.weight,
        valueLabel: `${bean.value.weight} 咖啡豆`,
        delta: 0,
      },
    ],
    unitPrice: bean.value.price,
    qty: 1,
  })
  ui.notify(`已把 ${bean.value.name} 放进购物车`)
  ui.openCart()
}
</script>

<template>
  <div v-if="bean" class="detail-page" :style="{ '--accent': bean.accent }">
    <section class="bean-hero">
      <div class="container">
        <nav class="breadcrumb" aria-label="面包屑">
          <RouterLink to="/">首页</RouterLink>
          <BaseIcon name="chevron-right" :size="10" />
          <RouterLink to="/beans">咖啡豆档案</RouterLink>
          <BaseIcon name="chevron-right" :size="10" />
          <span>{{ bean.name }}</span>
        </nav>

        <div class="bean-hero__grid">
          <div class="bean-copy">
            <div class="bean-copy__eyebrow">
              <span class="eyebrow eyebrow--plain">{{ bean.country }} / {{ bean.region }}</span>
              <span class="bean-copy__score">SCA {{ bean.score }}</span>
            </div>

            <h1 class="bean-copy__title display">{{ bean.name }}</h1>
            <p class="bean-copy__en">{{ bean.en }} · SINGLE ORIGIN</p>
            <p class="bean-copy__lead">{{ bean.story.split('。')[0] }}。</p>

            <div class="bean-copy__notes">
              <span v-for="note in bean.notes" :key="note">{{ note }}</span>
            </div>

            <div class="bean-copy__actions">
              <button class="btn" type="button" @click="addBean">
                购买这包豆子 · {{ formatPrice(bean.price) }}
                <BaseIcon name="cart" :size="15" />
              </button>
              <button
                class="save-btn"
                :class="{ 'save-btn--active': saved }"
                type="button"
                @click="toggleFavorite"
              >
                <BaseIcon name="heart" :size="15" :filled="saved" />
                {{ saved ? '已收藏' : '收藏豆子' }}
              </button>
              <button class="save-btn" type="button" @click="scrollToAiGuide">
                <BaseIcon name="spark" :size="15" />
                问 AI 这支豆子
              </button>
            </div>

            <dl class="bean-specs">
              <div>
                <dt>产区</dt>
                <dd>{{ bean.region }}</dd>
              </div>
              <div>
                <dt>海拔</dt>
                <dd>{{ bean.altitude }}</dd>
              </div>
              <div>
                <dt>处理法</dt>
                <dd>{{ bean.process }}</dd>
              </div>
              <div>
                <dt>烘焙度</dt>
                <dd>{{ bean.roast }}</dd>
              </div>
              <div>
                <dt>规格</dt>
                <dd>{{ bean.weight }} / 袋</dd>
              </div>
              <div>
                <dt>参考价</dt>
                <dd>{{ formatPrice(bean.price) }}</dd>
              </div>
            </dl>
          </div>

          <div class="bean-visual">
            <div class="bean-visual__arch">
              <img :src="bean.image" :alt="`${bean.name} 咖啡豆`" />
              <span class="bean-visual__grain"></span>
            </div>
            <div class="bean-visual__stamp">
              <span class="display-en">{{ bean.score }}</span>
              <small>SCA<br />SCORE</small>
            </div>
            <span class="bean-visual__vertical">ORIGIN · {{ bean.country }}</span>
            <div class="bean-visual__caption">
              <span>{{ bean.en }}</span>
              <span>HARVEST 2026</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="bean-story">
      <div class="container story-grid">
        <aside class="story-index">
          <span>01</span>
          <p>TERROIR<br />风土</p>
        </aside>

        <div class="story-text" v-reveal>
          <p class="story-quote display">“{{ bean.story.split('。')[0] }}。”</p>
          <p>{{ bean.story }}</p>
          <p class="story-sign">— 山野杯测室 · {{ bean.region }}</p>
        </div>

        <aside class="story-side" v-reveal="100">
          <div class="story-side__item">
            <span>COUNTRY</span>
            <strong>{{ bean.country }}</strong>
          </div>
          <div class="story-side__item">
            <span>PROCESS</span>
            <strong>{{ bean.process }}</strong>
          </div>
          <div class="story-side__item">
            <span>ALTITUDE</span>
            <strong>{{ bean.altitude }}</strong>
          </div>
          <div class="story-side__item">
            <span>PAIRING</span>
            <strong>{{ bean.pairing }}</strong>
          </div>
        </aside>
      </div>
    </section>

    <section class="section bean-profile">
      <div class="container profile-grid">
        <div class="profile-copy" v-reveal>
          <p class="eyebrow">FLAVOR PROFILE / 风味</p>
          <h2 class="display">在杯子里，<br /><em>遇见这座山。</em></h2>
          <p class="profile-copy__desc">
            杯测时，我们记录了这四个维度。它们不是分数，而是这支豆子留给我们的印象。
          </p>
          <FlavorMeter :profile="bean.flavor" :accent="bean.accent" />
          <div class="profile-copy__notes">
            <span v-for="note in bean.notes" :key="note">{{ note }}</span>
          </div>
        </div>

        <div class="brew-card" v-reveal="100">
          <div class="brew-card__head">
            <span class="eyebrow eyebrow--plain">RECOMMENDED RECIPE</span>
            <span class="brew-card__badge">V60 · 1–2 人</span>
          </div>
          <h2 class="brew-card__title display">推荐冲煮</h2>
          <div class="brew-card__grid">
            <div>
              <small>粉量</small>
              <strong>15<em>g</em></strong>
            </div>
            <div>
              <small>粉水比</small>
              <strong>{{ bean.brew.ratio }}</strong>
            </div>
            <div>
              <small>水温</small>
              <strong>{{ bean.brew.temp }}</strong>
            </div>
            <div>
              <small>研磨</small>
              <strong class="is-text">{{ bean.brew.grind }}</strong>
            </div>
            <div>
              <small>目标时间</small>
              <strong>{{ bean.brew.time }}</strong>
            </div>
            <div>
              <small>水量</small>
              <strong>240<em>g</em></strong>
            </div>
          </div>
          <ol class="brew-card__steps">
            <li><span>01</span> 用 30g 热水闷蒸 30 秒，让咖啡粉充分排气。</li>
            <li><span>02</span> 缓慢注水至 140g，等待水位下降一半。</li>
            <li><span>03</span> 最后注水至 240g，轻轻摇匀后分享。</li>
          </ol>
          <RouterLink to="/menu" class="text-link">
            来店里喝这杯
            <BaseIcon name="arrow-right" :size="14" />
          </RouterLink>
        </div>
      </div>
    </section>

    <section class="bean-pairing">
      <div class="container pairing-grid">
        <div>
          <p class="eyebrow eyebrow--plain">PAIRING / 搭配</p>
          <h2 class="display">配点什么？</h2>
        </div>
        <p>
          我们推荐 <strong>{{ bean.pairing }}</strong>。咖啡的温度会改变甜感的呈现，先小口喝一口，再吃一口点心，
          让味道在口腔里重新组合。
        </p>
        <RouterLink to="/menu" class="btn btn--outline btn--sm">
          去菜单看看
          <BaseIcon name="arrow-up-right" :size="14" />
        </RouterLink>
      </div>
    </section>

    <BeanAiAssistant :beans="beans" :selected-bean-id="bean.id" />

    <nav class="bean-nav" aria-label="上一篇 / 下一篇">
      <RouterLink :to="`/beans/${prevBean.id}`" class="bean-nav__item">
        <span>
          <BaseIcon name="arrow-left" :size="13" />
          上一支豆子
        </span>
        <strong class="display">{{ prevBean.name }}</strong>
        <small>{{ prevBean.country }} · {{ prevBean.process }}</small>
      </RouterLink>
      <RouterLink :to="`/beans/${nextBean.id}`" class="bean-nav__item bean-nav__item--next">
        <span>
          下一支豆子
          <BaseIcon name="arrow-right" :size="13" />
        </span>
        <strong class="display">{{ nextBean.name }}</strong>
        <small>{{ nextBean.country }} · {{ nextBean.process }}</small>
      </RouterLink>
    </nav>
  </div>

  <section v-else class="section">
    <div class="container--narrow">
      <EmptyState
        icon="bean"
        title="没有找到这支豆子"
        description="它可能已经下架，或者链接写错了。回到豆单看看当季的选择吧。"
        action-text="返回豆单"
        @action="$router.push('/beans')"
      />
    </div>
  </section>
</template>

<style scoped>
.detail-page {
  background: var(--paper);
}

.bean-hero {
  padding-top: calc(var(--header-h) + 27px);
  padding-bottom: clamp(55px, 7vw, 90px);
  background:
    radial-gradient(circle at 75% 30%, color-mix(in srgb, var(--accent) 14%, transparent), transparent 34%),
    var(--paper);
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: 9px;
}

.breadcrumb a:hover {
  color: var(--clay);
}

.breadcrumb span {
  color: var(--ink-soft);
}

.bean-hero__grid {
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(360px, 0.75fr);
  gap: clamp(40px, 7vw, 100px);
  align-items: center;
  margin-top: 39px;
}

.bean-copy__eyebrow {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.bean-copy__score {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.1em;
}

.bean-copy__title {
  margin-top: 20px;
  font-size: clamp(70px, 10vw, 148px);
  line-height: 0.9;
}

.bean-copy__en {
  margin-top: 11px;
  color: var(--accent);
  font-family: var(--font-display);
  font-size: 10px;
  letter-spacing: 0.18em;
}

.bean-copy__lead {
  max-width: 530px;
  margin-top: 24px;
  color: var(--ink-soft);
  font-family: var(--font-serif);
  font-size: clamp(17px, 1.6vw, 21px);
  line-height: 1.9;
}

.bean-copy__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 18px;
}

.bean-copy__notes span {
  padding: 4px 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 8px;
}

.bean-copy__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 15px;
  margin-top: 27px;
}

.save-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 46px;
  padding: 0 5px;
  color: var(--muted);
  font-size: 10px;
  transition: color 0.25s ease;
}

.save-btn:hover,
.save-btn--active {
  color: var(--clay);
}

.bean-specs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
  margin-top: 35px;
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}

.bean-specs div {
  padding: 13px 14px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.bean-specs dt {
  color: var(--muted);
  font-size: 7px;
  letter-spacing: 0.07em;
}

.bean-specs dd {
  margin: 3px 0 0;
  font-size: 10px;
  line-height: 1.5;
}

.bean-visual {
  position: relative;
  padding-right: 16px;
}

.bean-visual__arch {
  position: relative;
  height: clamp(430px, 57vh, 550px);
  overflow: hidden;
  border-radius: 220px 220px 2px 2px;
  background: var(--paper-deep);
}

.bean-visual__arch::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.45), transparent 38%);
}

.bean-visual__arch img {
  width: 100%;
  height: 100%;
  transition: transform 1.1s var(--ease);
}

.bean-visual:hover .bean-visual__arch img {
  transform: scale(1.03);
}

.bean-visual__grain {
  position: absolute;
  inset: 0;
  z-index: 1;
  opacity: 0.08;
  background-image: radial-gradient(rgba(255, 253, 248, 0.9) 0.5px, transparent 0.5px);
  background-size: 5px 5px;
}

.bean-visual__stamp {
  position: absolute;
  top: 19px;
  right: -10px;
  z-index: 3;
  display: grid;
  place-items: center;
  align-content: center;
  width: 84px;
  height: 84px;
  border: 1px solid rgba(243, 238, 228, 0.45);
  border-radius: 50%;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.28);
  backdrop-filter: blur(5px);
  text-align: center;
}

.bean-visual__stamp span {
  font-size: 26px;
  line-height: 1;
}

.bean-visual__stamp small {
  margin-top: 4px;
  font-size: 5px;
  letter-spacing: 0.1em;
  line-height: 1.4;
  opacity: 0.68;
}

.bean-visual__vertical {
  position: absolute;
  top: 47%;
  right: -10px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.16em;
  writing-mode: vertical-rl;
}

.bean-visual__caption {
  position: absolute;
  right: 20px;
  bottom: 17px;
  left: 24px;
  z-index: 2;
  display: flex;
  justify-content: space-between;
  color: rgba(243, 238, 228, 0.65);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.12em;
}

.bean-story {
  padding: clamp(55px, 8vw, 95px) 0;
  background: var(--paper-soft);
}

.story-grid {
  display: grid;
  grid-template-columns: 100px 1.25fr 0.75fr;
  gap: clamp(30px, 6vw, 80px);
}

.story-index span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 11px;
}

.story-index p {
  margin-top: 10px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.1em;
  line-height: 1.6;
}

.story-text {
  display: grid;
  gap: 18px;
  max-width: 620px;
}

.story-quote {
  color: var(--ink);
  font-size: clamp(25px, 3vw, 38px);
  line-height: 1.5;
}

.story-text > p:not(.story-quote):not(.story-sign) {
  color: var(--muted);
  font-size: 12px;
  line-height: 1.95;
}

.story-sign {
  color: var(--clay);
  font-size: 9px;
  letter-spacing: 0.06em;
}

.story-side {
  display: grid;
  align-content: start;
  border-top: 1px solid var(--line);
}

.story-side__item {
  display: grid;
  gap: 3px;
  padding: 11px 0;
  border-bottom: 1px solid var(--line);
}

.story-side__item span {
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.story-side__item strong {
  font-size: 10px;
  font-weight: 400;
}

.bean-profile {
  background: var(--paper);
}

.profile-grid {
  display: grid;
  grid-template-columns: 0.92fr 1.08fr;
  gap: clamp(40px, 7vw, 100px);
  align-items: center;
}

.profile-copy h2 {
  margin-top: 20px;
  font-size: clamp(36px, 4.7vw, 62px);
  line-height: 1.16;
}

.profile-copy h2 em {
  color: var(--clay);
  font-style: italic;
}

.profile-copy__desc {
  max-width: 410px;
  margin: 19px 0 25px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.9;
}

.profile-copy__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 21px;
}

.profile-copy__notes span {
  padding: 4px 10px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 8px;
}

.brew-card {
  padding: 28px;
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.brew-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.brew-card__badge {
  color: var(--muted);
  font-size: 8px;
}

.brew-card__title {
  margin-top: 10px;
  font-size: 34px;
}

.brew-card__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
  margin-top: 22px;
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}

.brew-card__grid div {
  padding: 12px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.brew-card__grid small {
  display: block;
  color: var(--muted);
  font-size: 7px;
}

.brew-card__grid strong {
  display: block;
  margin-top: 2px;
  font-family: var(--font-display);
  font-size: 21px;
  font-weight: 400;
}

.brew-card__grid em {
  margin-left: 2px;
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 7px;
  font-style: normal;
}

.brew-card__grid .is-text {
  font-family: var(--font-sans);
  font-size: 9px;
  line-height: 2.2;
}

.brew-card__steps {
  display: grid;
  gap: 9px;
  margin: 20px 0;
  padding: 0;
  list-style: none;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.7;
}

.brew-card__steps li {
  display: grid;
  grid-template-columns: 23px 1fr;
  gap: 8px;
}

.brew-card__steps span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
}

.bean-pairing {
  padding: 34px 0;
  color: var(--paper);
  background: var(--forest);
}

.pairing-grid {
  display: grid;
  grid-template-columns: 1fr 1.35fr auto;
  align-items: center;
  gap: 30px;
}

.pairing-grid h2 {
  margin-top: 6px;
  font-size: 30px;
}

.pairing-grid p {
  color: rgba(243, 238, 228, 0.55);
  font-size: 10px;
  line-height: 1.9;
}

.pairing-grid strong {
  color: var(--gold);
  font-weight: 400;
}

.bean-nav {
  display: grid;
  grid-template-columns: 1fr 1fr;
  background: var(--paper-soft);
}

.bean-nav__item {
  display: grid;
  gap: 4px;
  padding: 35px max(32px, calc((100vw - var(--container)) / 2));
  transition: background 0.35s ease;
}

.bean-nav__item:hover {
  background: var(--paper-deep);
}

.bean-nav__item + .bean-nav__item {
  border-left: 1px solid var(--line);
  text-align: right;
}

.bean-nav__item span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--muted);
  font-size: 8px;
}

.bean-nav__item--next span {
  justify-content: flex-end;
}

.bean-nav__item strong {
  font-size: clamp(28px, 3.3vw, 43px);
}

.bean-nav__item small {
  color: var(--muted);
  font-size: 8px;
}

@media (max-width: 980px) {
  .bean-hero__grid {
    grid-template-columns: 1fr;
  }

  .bean-visual {
    width: min(100%, 480px);
    margin-left: auto;
  }

  .story-grid {
    grid-template-columns: 50px 1fr;
  }

  .story-side {
    grid-column: 2;
    grid-template-columns: repeat(2, 1fr);
    gap: 0 24px;
  }

  .profile-grid {
    grid-template-columns: 1fr;
  }

  .pairing-grid {
    grid-template-columns: 1fr;
    gap: 15px;
  }

  .pairing-grid .btn {
    justify-self: start;
  }
}

@media (max-width: 640px) {
  .bean-copy__title {
    font-size: clamp(64px, 20vw, 100px);
  }

  .bean-specs {
    grid-template-columns: repeat(2, 1fr);
  }

  .story-grid {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .story-side {
    grid-column: auto;
  }

  .story-index {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .story-index p {
    margin-top: 0;
  }

  .bean-nav {
    grid-template-columns: 1fr;
  }

  .bean-nav__item + .bean-nav__item {
    border-top: 1px solid var(--line);
    border-left: 0;
  }

  .bean-nav__item {
    padding: 26px 16px;
  }

  .bean-visual__stamp {
    right: 0;
  }
}
</style>

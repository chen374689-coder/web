<script setup>
import { computed, ref } from 'vue'
import { products } from '@/data/products'
import { beans } from '@/data/beans'
import { stores } from '@/data/stores'
import { isStoreOpen } from '@/utils/format'
import { useNow } from '@/composables/useLocalStorage'
import SectionTitle from '@/components/SectionTitle.vue'
import BaseIcon from '@/components/BaseIcon.vue'
import ProductCard from '@/components/ProductCard.vue'
import ProductModal from '@/components/ProductModal.vue'
import CoffeeQuote from '@/components/CoffeeQuote.vue'
import NoirHero from '@/components/NoirHero.vue'

const featured = products.filter((product) =>
  ['cloud-cold-brew', 'mountain-pepper-latte', 'osmanthus-oat-latte'].includes(product.id),
)
const origins = beans.slice(0, 3)
const now = useNow(60_000)

const activeProduct = ref(null)
const modalOpen = ref(false)

const openStores = computed(() =>
  stores.filter((store) => isStoreOpen(store, now.value)).length,
)

function openProduct(product) {
  activeProduct.value = product
  modalOpen.value = true
}

function closeModal() {
  modalOpen.value = false
}
</script>

<template>
  <div class="home">
    <NoirHero :open-stores="openStores" :total-stores="stores.length" />

    <!-- 03 · 本季精选 -->
    <section id="diner-picks" class="section section--tight feature">
      <div class="container">
        <SectionTitle
          index="01"
          eyebrow="HOUSE SPECIALS / 本店推荐"
          title="招牌三杯"
          description="冷萃、山胡椒和桂花，选一杯开场。"
          link="/menu"
          link-text="完整菜单"
        />

        <div class="feature__grid">
          <ProductCard
            v-for="(product, index) in featured"
            :key="product.id"
            :product="product"
            :index="index"
            @open="openProduct"
          />
        </div>
      </div>
    </section>

    <!-- 02 · 理念 -->
    <section id="philosophy" class="section intro">
      <div class="container intro__grid">
        <div class="intro__title-wrap" v-reveal>
          <p class="eyebrow">OUR PHILOSOPHY / 关于慢</p>
          <h2 class="intro__title display">我们不着急。<br /><em>豆子也是。</em></h2>
        </div>

        <div class="intro__body" v-reveal="120">
          <p class="lead">
            山野咖啡开始于杭州的一条小路。那时候我们只有一台旧磨豆机，和一张写着“今天想喝什么”的黑板。
          </p>
          <p>
            五年过去，我们依然在做同一件事：认真挑选每一支豆子，把产地、处理法和烘焙曲线讲清楚，然后用一杯咖啡的时间，让你慢下来。菜单不长，但每一杯都值得等。
          </p>
          <RouterLink to="/about" class="text-link">
            认识山野
            <BaseIcon name="arrow-right" :size="14" />
          </RouterLink>
        </div>
      </div>

      <div class="container intro__stats">
        <div v-reveal>
          <strong class="display-en">03</strong>
          <span>座城市<br />三家小店</span>
        </div>
        <div v-reveal="80">
          <strong class="display-en">12</strong>
          <span>支单一产地豆<br />每季轮换</span>
        </div>
        <div v-reveal="160">
          <strong class="display-en">2021</strong>
          <span>从一间小黑板店<br />开始的故事</span>
        </div>
        <div class="intro__stat-note" v-reveal="220">
          <BaseIcon name="leaf" :size="18" />
          <p>所有门店咖啡渣免费自取，<br />欢迎带回你的花园。</p>
        </div>
      </div>
    </section>

    <!-- 04 · 产地 -->
    <section class="section origin">
      <div class="container origin__grid">
        <div class="origin__media" v-reveal>
          <img src="@/assets/images/beans-bag.jpg" alt="铺满画面的咖啡豆" loading="lazy" />
          <span class="origin__badge">
            <small>ORIGIN</small>
            <strong>1,600m</strong>
            <em>海拔之上</em>
          </span>
          <span class="origin__caption">CAFÉ DE ORIGEN · 单一产地</span>
        </div>

        <div class="origin__content">
          <div v-reveal>
            <p class="eyebrow">FROM THE MOUNTAIN / 风土</p>
            <h2 class="origin__title display">风土，是一杯咖啡的起点。</h2>
            <p class="origin__desc">
              同一支豆子，换一片山坡、一场雨，味道就会不同。我们每年去产地，也把产地的故事带回来。
            </p>
          </div>

          <div class="origin__list">
            <RouterLink
              v-for="(bean, index) in origins"
              :key="bean.id"
              :to="`/beans/${bean.id}`"
              class="origin__row"
              v-reveal="index * 70"
            >
              <span class="origin__index">0{{ index + 1 }}</span>
              <div class="origin__name">
                <strong class="display">{{ bean.name }}</strong>
                <small>{{ bean.country }} · {{ bean.process }}</small>
              </div>
              <div class="origin__notes">
                <span v-for="note in bean.notes" :key="note">{{ note }}</span>
              </div>
              <BaseIcon name="arrow-up-right" :size="16" />
            </RouterLink>
          </div>

          <RouterLink to="/beans" class="btn btn--outline origin__btn">
            查看全部豆单
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- 05 · 异步引言 -->
    <section class="quote-section">
      <span class="quote-section__num display-en" aria-hidden="true">07</span>
      <span class="quote-section__vertical">A NOTE FROM THE MOUNTAIN</span>
      <div class="container">
        <Suspense>
          <CoffeeQuote />
          <template #fallback>
            <div class="quote-skeleton" aria-label="内容加载中">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </template>
        </Suspense>
      </div>
    </section>

    <!-- 06 · 门店 -->
    <section class="section stores-home">
      <div class="container">
        <SectionTitle
          index="02"
          eyebrow="OUR PLACES / 门店"
          title="找个下午，来坐坐"
          description="三座城市，三种光线。无论哪一家，都为你留了一张靠窗的桌子。"
          link="/stores"
          link-text="门店与预约"
        />

        <div class="store-rows">
          <RouterLink
            v-for="(store, index) in stores"
            :key="store.id"
            to="/stores"
            class="store-row"
            v-reveal="index * 60"
          >
            <span class="store-row__index">0{{ index + 1 }}</span>
            <span class="store-row__city">{{ store.city }}</span>
            <strong class="store-row__name display">{{ store.name }}</strong>
            <span class="store-row__address">{{ store.address }}</span>
            <span class="store-row__hours">
              <i :class="{ 'is-open': isStoreOpen(store, now) }"></i>
              {{ isStoreOpen(store, now) ? '营业中' : '已打烊' }} · {{ store.hours }}
            </span>
            <span class="store-row__thumb">
              <img :src="store.image" :alt="store.name" loading="lazy" />
            </span>
            <BaseIcon name="arrow-up-right" :size="18" class="store-row__arrow" />
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- 07 · 结尾 CTA -->
    <section class="cta">
      <img src="@/assets/images/cafe-interior.jpg" alt="山野咖啡店内" loading="lazy" />
      <div class="cta__shade"></div>
      <div class="container cta__inner">
        <p class="eyebrow eyebrow--plain cta__eyebrow">TAKE IT SLOW</p>
        <h2 class="cta__title display">今天，<br />喝一杯好咖啡。</h2>
        <div class="cta__actions">
          <RouterLink to="/menu" class="btn btn--light">
            现在点单
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
          <RouterLink to="/stores" class="btn btn--ghost-light">
            找一家门店
            <BaseIcon name="pin" :size="15" />
          </RouterLink>
        </div>
      </div>
      <span class="cta__side">SAN WILD COFFEE · SINCE 2021</span>
    </section>

    <ProductModal :product="activeProduct" :open="modalOpen" @close="closeModal" />
  </div>
</template>

<style scoped>
/* The fixed global navigation sits above the street hero. */
.home { padding-top: var(--header-h); }

/* ---------- Intro ---------- */
.intro {
  background: var(--paper-soft);
}

.intro__grid {
  display: grid;
  grid-template-columns: 1fr 0.9fr;
  gap: clamp(40px, 9vw, 140px);
  align-items: start;
}

.intro__title {
  margin-top: 22px;
  font-size: clamp(42px, 5.6vw, 78px);
  line-height: 1.15;
}

.intro__title em {
  color: var(--clay);
  font-style: italic;
}

.intro__body {
  display: grid;
  gap: 20px;
  padding-top: 32px;
}

.intro__body > p:not(.lead) {
  color: var(--muted);
  font-size: 12px;
  line-height: 1.9;
}

.intro__body .text-link {
  margin-top: 7px;
  justify-self: start;
}

.intro__stats {
  display: grid;
  grid-template-columns: repeat(3, 0.7fr) 1.2fr;
  gap: 0;
  margin-top: clamp(56px, 8vw, 100px);
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.intro__stats > div {
  display: flex;
  align-items: flex-end;
  gap: 15px;
  padding: 26px 22px;
  border-right: 1px solid var(--line);
}

.intro__stats > div:first-child {
  padding-left: 0;
}

.intro__stats > div:last-child {
  border-right: 0;
}

.intro__stats strong {
  color: var(--clay);
  font-size: clamp(34px, 4vw, 54px);
  font-weight: 400;
  line-height: 0.9;
}

.intro__stats span {
  color: var(--muted);
  font-size: 9px;
  line-height: 1.7;
}

.intro__stats .intro__stat-note {
  align-items: center;
  color: var(--muted);
}

.intro__stat-note svg {
  color: var(--clay);
  flex: none;
}

.intro__stat-note p {
  font-size: 9px;
  line-height: 1.8;
}

/* ---------- Featured ---------- */
.feature {
  background: var(--paper);
}

.feature__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-top: 38px;
}

/* ---------- Origin ---------- */
.origin {
  background: var(--paper-soft);
}

.origin__grid {
  display: grid;
  grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
  gap: clamp(40px, 6vw, 90px);
  align-items: center;
}

.origin__media {
  position: relative;
  height: clamp(480px, 64vh, 680px);
  overflow: hidden;
  border-radius: 2px 180px 2px 2px;
}

.origin__media img {
  width: 100%;
  height: 100%;
  transition: transform 1.2s var(--ease);
}

.origin__media:hover img {
  transform: scale(1.03);
}

.origin__media::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.5), transparent 45%);
}

.origin__badge {
  position: absolute;
  top: 24px;
  left: 24px;
  z-index: 2;
  display: grid;
  justify-items: center;
  width: 92px;
  height: 92px;
  padding-top: 16px;
  border: 1px solid rgba(243, 238, 228, 0.4);
  border-radius: 50%;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.28);
  backdrop-filter: blur(5px);
}

.origin__badge small {
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.14em;
  opacity: 0.65;
}

.origin__badge strong {
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 400;
  line-height: 1.3;
}

.origin__badge em {
  font-size: 7px;
  font-style: normal;
  opacity: 0.7;
}

.origin__caption {
  position: absolute;
  bottom: 22px;
  left: 25px;
  z-index: 2;
  color: rgba(243, 238, 228, 0.7);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.14em;
}

.origin__title {
  margin-top: 22px;
  font-size: clamp(38px, 4.7vw, 64px);
  line-height: 1.2;
}

.origin__desc {
  max-width: 470px;
  margin-top: 20px;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.9;
}

.origin__list {
  margin-top: 35px;
  border-top: 1px solid var(--line);
}

.origin__row {
  display: grid;
  grid-template-columns: 30px 1.1fr 1fr 20px;
  align-items: center;
  gap: 14px;
  padding: 16px 0;
  border-bottom: 1px solid var(--line);
  transition: padding 0.3s var(--ease), background 0.3s ease;
}

.origin__row:hover {
  padding-right: 10px;
  padding-left: 10px;
  background: rgba(216, 203, 184, 0.18);
}

.origin__index {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
}

.origin__name {
  display: grid;
  gap: 2px;
}

.origin__name strong {
  font-size: 20px;
  font-weight: 400;
}

.origin__name small {
  color: var(--muted);
  font-size: 8px;
  letter-spacing: 0.03em;
}

.origin__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 8px;
  color: var(--muted);
  font-size: 8px;
}

.origin__row > svg {
  color: var(--muted);
  transition: transform 0.3s var(--ease), color 0.3s ease;
}

.origin__row:hover > svg {
  color: var(--clay);
  transform: translate(2px, -2px);
}

.origin__btn {
  margin-top: 26px;
}

/* ---------- Quote ---------- */
.quote-section {
  position: relative;
  overflow: hidden;
  padding: clamp(80px, 11vw, 150px) 0;
  color: var(--paper);
  background:
    radial-gradient(circle at 18% 18%, rgba(199, 161, 101, 0.12), transparent 26%),
    var(--forest);
}

.quote-section__num {
  position: absolute;
  right: -0.03em;
  bottom: -0.1em;
  color: transparent;
  font-size: clamp(140px, 24vw, 380px);
  line-height: 1;
  -webkit-text-stroke: 1px rgba(243, 238, 228, 0.08);
  pointer-events: none;
}

.quote-section__vertical {
  position: absolute;
  top: 50%;
  left: 24px;
  color: rgba(243, 238, 228, 0.24);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.18em;
  writing-mode: vertical-rl;
  transform: translateY(-50%);
}

.quote-skeleton {
  display: grid;
  justify-items: center;
  gap: 18px;
  padding: 70px 20px;
}

.quote-skeleton span {
  display: block;
  width: min(560px, 75%);
  height: 26px;
  border-radius: 2px;
  background: rgba(243, 238, 228, 0.08);
  animation: pulse-soft 1.4s ease-in-out infinite;
}

.quote-skeleton span:nth-child(2) {
  width: min(420px, 55%);
}

.quote-skeleton span:nth-child(3) {
  width: 100px;
  height: 8px;
  margin-top: 14px;
}

/* ---------- Home stores ---------- */
.stores-home {
  background: var(--paper);
}

.store-rows {
  margin-top: 18px;
  border-top: 1px solid var(--line);
}

.store-row {
  display: grid;
  grid-template-columns: 32px 84px 1.1fr minmax(220px, 1.4fr) 150px 82px 20px;
  align-items: center;
  gap: 18px;
  padding: 19px 0;
  border-bottom: 1px solid var(--line);
  transition: background 0.3s ease, padding 0.35s var(--ease);
}

.store-row:hover {
  padding-right: 8px;
  padding-left: 8px;
  background: rgba(216, 203, 184, 0.17);
}

.store-row__index {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
}

.store-row__city {
  color: var(--muted);
  font-size: 10px;
}

.store-row__name {
  font-size: clamp(24px, 2.6vw, 35px);
  line-height: 1.2;
}

.store-row__address {
  color: var(--muted);
  font-size: 9px;
  line-height: 1.6;
}

.store-row__hours {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--muted);
  font-size: 8px;
}

.store-row__hours i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--clay-soft);
}

.store-row__hours i.is-open {
  background: #7e9c68;
}

.store-row__thumb {
  width: 82px;
  height: 55px;
  overflow: hidden;
}

.store-row__thumb img {
  width: 100%;
  height: 100%;
  transition: transform 0.6s var(--ease);
}

.store-row:hover .store-row__thumb img {
  transform: scale(1.1);
}

.store-row__arrow {
  color: var(--muted);
  transition: transform 0.3s var(--ease), color 0.3s ease;
}

.store-row:hover .store-row__arrow {
  color: var(--clay);
  transform: translate(3px, -3px);
}

/* ---------- CTA ---------- */
.cta {
  position: relative;
  display: flex;
  align-items: flex-end;
  min-height: clamp(460px, 66vh, 620px);
  overflow: hidden;
  color: var(--paper);
}

.cta > img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.cta__shade {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(15, 27, 19, 0.82), rgba(15, 27, 19, 0.18) 68%);
}

.cta__inner {
  position: relative;
  z-index: 2;
  padding-top: 80px;
  padding-bottom: 65px;
}

.cta__eyebrow {
  color: rgba(243, 238, 228, 0.6);
}

.cta__title {
  margin-top: 22px;
  font-size: clamp(48px, 7vw, 104px);
  line-height: 1.02;
}

.cta__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 30px;
}

.cta__side {
  position: absolute;
  right: 28px;
  bottom: 40px;
  z-index: 2;
  color: rgba(243, 238, 228, 0.4);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.16em;
  writing-mode: vertical-rl;
}

@media (max-width: 1100px) {
  .store-row {
    grid-template-columns: 28px 64px 1fr 1.2fr 130px 20px;
  }

  .store-row__thumb {
    display: none;
  }
}

@media (max-width: 900px) {
  .intro__grid,
  .origin__grid {
    grid-template-columns: 1fr;
  }

  .intro__body {
    padding-top: 0;
  }

  .intro__stats {
    grid-template-columns: repeat(3, 1fr);
  }

  .intro__stats .intro__stat-note {
    display: none;
  }

  .origin__media {
    height: min(105vw, 580px);
    order: 2;
  }

  .origin__content {
    order: 1;
  }

  .feature__grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .feature__grid > :last-child {
    grid-column: 1 / -1;
    max-width: calc(50% - 10px);
  }

  .store-row {
    grid-template-columns: 28px 52px 1fr 20px;
    gap: 12px;
  }

  .store-row__address,
  .store-row__hours {
    display: none;
  }
}

@media (max-width: 640px) {
  .intro__stats {
    grid-template-columns: 1fr;
  }

  .intro__stats > div,
  .intro__stats > div:first-child {
    padding: 18px 0;
    border-right: 0;
    border-bottom: 1px solid var(--line);
  }

  .intro__stats > div:last-child {
    border-bottom: 0;
  }

  .feature__grid {
    grid-template-columns: 1fr;
  }

  .feature__grid > :last-child {
    max-width: none;
  }

  .origin__media {
    border-radius: 2px 110px 2px 2px;
  }

  .origin__row {
    grid-template-columns: 24px 1fr 18px;
  }

  .origin__notes {
    display: none;
  }

  .quote-section__vertical {
    display: none;
  }

  .cta__side {
    display: none;
  }

  .cta__shade {
    background: linear-gradient(
      to top,
      rgba(15, 27, 19, 0.92) 0%,
      rgba(15, 27, 19, 0.62) 42%,
      rgba(15, 27, 19, 0.2) 100%
    );
  }

  .cta__actions .btn {
    flex: 1;
  }
}
</style>

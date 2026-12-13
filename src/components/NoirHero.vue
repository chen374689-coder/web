<script setup>
import BaseIcon from '@/components/BaseIcon.vue'
import lattePhoto from '@/assets/images/flat-white.jpg'

defineProps({
  openStores: { type: Number, default: 0 },
  totalStores: { type: Number, default: 0 },
})
</script>

<template>
  <section class="noir-hero" aria-labelledby="noir-brand">
    <div class="container noir-hero__grid">
      <div class="noir-hero__copy">
        <p class="noir-hero__label">
          <span>NOIR ROASTERY</span>
          <i aria-hidden="true">·</i>
          <span>LATE NIGHT BAR</span>
          <i aria-hidden="true">·</i>
          <span>EST. 2021</span>
        </p>

        <h1 id="noir-brand" class="noir-hero__title">
          山野咖啡 <span>SAN WILD COFFEE</span>
        </h1>

        <p class="noir-hero__bar">NOIR ESPRESSO BAR</p>

        <p class="noir-hero__intro">从第一杯拿铁，到最后一口甜点。</p>

        <div class="noir-hero__actions">
          <RouterLink to="/menu" class="btn noir-hero__order">
            查看今日菜单
            <BaseIcon name="arrow-right" :size="16" />
          </RouterLink>
          <RouterLink to="/beans" class="text-link noir-hero__beans">
            探索豆单
            <BaseIcon name="arrow-up-right" :size="14" />
          </RouterLink>
        </div>
      </div>

      <div class="noir-hero__visual">
        <div class="noir-hero__frame">
          <img
            class="noir-hero__photo"
            :src="lattePhoto"
            alt="山胡椒拿铁的拉花与杯碟"
            fetchpriority="high"
          />
        </div>
        <a
          href="#diner-picks"
          class="noir-hero__card"
          aria-label="查看本店推荐：山胡椒拿铁"
        >
          <small>NIGHT PICK · 深夜推荐</small>
          <div class="noir-hero__card-row">
            <strong>山胡椒拿铁</strong>
            <BaseIcon name="arrow-up-right" :size="16" />
          </div>
        </a>
      </div>
    </div>
  </section>

  <nav class="noir-guide" aria-label="山野快捷入口">
    <div class="container noir-guide__inner">
      <a href="#diner-picks">
        <span>01</span>
        本店推荐
        <BaseIcon name="chevron-down" :size="15" />
      </a>
      <RouterLink to="/beans">
        <span>02</span>
        咖啡豆单
        <BaseIcon name="arrow-up-right" :size="15" />
      </RouterLink>
      <RouterLink to="/stores">
        <span>03</span>
        门店与预约
        <BaseIcon name="arrow-up-right" :size="15" />
      </RouterLink>
      <p class="noir-guide__status">
        <i></i>
        {{ openStores }} / {{ totalStores }} 家门店营业中
      </p>
    </div>
  </nav>
</template>

<style scoped>
.noir-hero {
  position: relative;
  overflow: hidden;
  padding-block: clamp(32px, 4.5vw, 58px);
  color: var(--ink);
  background:
    radial-gradient(circle at 76% 24%, rgb(212 155 84 / 18%), transparent 40%),
    radial-gradient(circle at 12% 88%, rgb(212 155 84 / 8%), transparent 34%),
    #0b0a09;
  border-bottom: 1px solid var(--line-strong);
}

.noir-hero__grid {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(300px, 0.92fr);
  align-items: center;
  gap: clamp(28px, 5vw, 72px);
}

.noir-hero__copy {
  min-width: 0;
}

.noir-hero__label {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.22em;
}

.noir-hero__label i {
  font-style: normal;
  opacity: 0.55;
}

.noir-hero__title {
  margin-top: 20px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: clamp(46px, 5.8vw, 76px);
  font-weight: 500;
  line-height: 1.06;
  letter-spacing: 0.02em;
}

.noir-hero__title span {
  display: block;
  margin-top: 12px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: clamp(13px, 1.3vw, 17px);
  font-weight: 500;
  letter-spacing: 0.26em;
}

.noir-hero__bar {
  margin: 22px 0 12px;
  color: var(--gold);
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(22px, 2.5vw, 34px);
  font-style: italic;
  line-height: 1.15;
  letter-spacing: 0.06em;
}

.noir-hero__intro {
  max-width: 440px;
  color: var(--ink-soft);
  font-size: 16px;
  line-height: 1.8;
}

.noir-hero__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 18px 26px;
  margin-top: 28px;
}

.noir-hero__order {
  --btn-bg: var(--forest);
  --btn-fg: #0e0d0c;
}

.noir-hero__beans {
  color: var(--ink-soft);
}

.noir-hero__visual {
  position: relative;
  display: grid;
  justify-items: end;
  min-width: 0;
}

.noir-hero__frame {
  position: relative;
  width: min(100%, 500px);
  height: clamp(340px, 46vh, 450px);
  overflow: hidden;
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background: #161412;
  box-shadow: var(--shadow);
}

.noir-hero__frame::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgb(11 10 9 / 58%), transparent 48%);
  pointer-events: none;
}

.noir-hero__photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 52% 48%;
  filter: contrast(1.06) brightness(0.92);
  transition: transform 1.1s var(--ease);
}

.noir-hero__frame:hover .noir-hero__photo {
  transform: scale(1.03);
}

.noir-hero__card {
  position: absolute;
  bottom: 18px;
  left: 0;
  z-index: 2;
  display: grid;
  gap: 5px;
  min-width: 204px;
  padding: 13px 16px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  color: var(--ink);
  background: rgb(18 16 14 / 88%);
  backdrop-filter: blur(12px);
  box-shadow: var(--shadow-soft);
  transition:
    transform 0.35s var(--ease),
    border-color 0.3s ease;
}

.noir-hero__card:hover {
  border-color: var(--gold);
  transform: translateY(-3px);
}

.noir-hero__card small {
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.14em;
}

.noir-hero__card-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.noir-hero__card strong {
  font-family: var(--font-serif);
  font-size: 18px;
  font-weight: 500;
}

.noir-guide {
  color: var(--ink);
  background: #131110;
  border-bottom: 1px solid var(--line);
}

.noir-guide__inner {
  display: grid;
  grid-template-columns: repeat(3, 1fr) auto;
  align-items: stretch;
}

.noir-guide__inner a {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 14px;
  border-right: 1px solid var(--line);
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 500;
  transition:
    background 0.25s ease,
    color 0.25s ease;
}

.noir-guide__inner a:first-child {
  padding-left: 0;
}

.noir-guide__inner a:hover {
  color: var(--gold);
  background: rgb(212 155 84 / 8%);
}

.noir-guide__inner a span {
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.1em;
}

.noir-guide__inner a svg {
  margin-left: auto;
  color: var(--muted);
}

.noir-guide__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 0 0 18px;
  color: var(--ink-soft);
  font-size: 12px;
  white-space: nowrap;
}

.noir-guide__status i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #98c379;
  box-shadow: 0 0 8px rgb(152 195 121 / 55%);
}

@media (max-width: 960px) {
  .noir-hero__grid {
    grid-template-columns: 1fr 0.88fr;
    gap: 28px;
  }

  .noir-hero__frame {
    height: 330px;
  }

  .noir-guide__inner {
    grid-template-columns: repeat(3, 1fr);
  }

  .noir-guide__status {
    display: none;
  }

  .noir-guide__inner a:last-of-type {
    border-right: 0;
  }
}

@media (max-width: 740px) {
  .noir-hero {
    padding-block: 16px 20px;
  }

  .noir-hero__grid {
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .noir-hero__visual {
    order: -1;
    justify-items: stretch;
  }

  .noir-hero__frame {
    width: 100%;
    height: 148px;
  }

  .noir-hero__card {
    right: 10px;
    bottom: 10px;
    left: auto;
    min-width: 0;
    padding: 7px 10px;
    gap: 2px;
  }

  .noir-hero__card small {
    font-size: 8px;
  }

  .noir-hero__card strong {
    font-size: 13px;
  }

  .noir-hero__label {
    font-size: 9px;
    letter-spacing: 0.14em;
  }

  .noir-hero__title {
    margin-top: 8px;
    font-size: 38px;
  }

  .noir-hero__title span {
    margin-top: 5px;
    font-size: 11px;
    letter-spacing: 0.18em;
  }

  .noir-hero__bar {
    margin: 8px 0 6px;
    font-size: 20px;
  }

  .noir-hero__intro {
    font-size: 13px;
    line-height: 1.5;
  }

  .noir-hero__actions {
    gap: 14px;
    margin-top: 12px;
  }

  .noir-hero__order {
    min-height: 42px;
    padding-inline: 18px;
  }

  .noir-guide__inner a {
    justify-content: center;
    padding: 13px 6px;
    gap: 5px;
    font-size: 12px;
  }

  .noir-guide__inner a:first-child {
    padding-left: 6px;
  }

  .noir-guide__inner a span {
    display: none;
  }

  .noir-guide__inner a svg {
    margin-left: 0;
    width: 12px;
  }
}

@media (max-width: 360px) {
  .noir-hero {
    padding-block: 12px 14px;
  }

  .noir-hero__frame {
    height: 114px;
  }

  .noir-hero__title {
    font-size: 32px;
  }

  .noir-hero__bar {
    font-size: 17px;
  }

  .noir-hero__actions {
    margin-top: 10px;
  }

  .noir-hero__order {
    min-height: 38px;
  }
}
</style>

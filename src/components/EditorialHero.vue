<script setup>
import BaseIcon from '@/components/BaseIcon.vue'
import lattePhoto from '@/assets/images/flat-white.jpg'

defineProps({
  openStores: { type: Number, default: 0 },
  totalStores: { type: Number, default: 0 },
})
</script>

<template>
  <section class="editorial-hero" aria-labelledby="editorial-brand">
    <div class="container editorial-hero__grid">
      <div class="editorial-hero__copy">
        <p class="editorial-hero__label">
          <span>ISSUE 04</span>
          <i aria-hidden="true">·</i>
          <span>EST. 2021</span>
          <i aria-hidden="true">·</i>
          <span>SPECIALTY COFFEE</span>
        </p>

        <h1 id="editorial-brand" class="editorial-hero__title">
          山野咖啡 <span>SAN WILD COFFEE</span>
        </h1>

        <p class="editorial-hero__journal">COFFEE JOURNAL</p>

        <p class="editorial-hero__intro">从第一杯拿铁，到最后一口甜点。</p>

        <div class="editorial-hero__actions">
          <RouterLink to="/menu" class="btn editorial-hero__order">
            查看今日菜单
            <BaseIcon name="arrow-right" :size="16" />
          </RouterLink>
          <RouterLink to="/beans" class="text-link editorial-hero__beans">
            单一产地豆单
            <BaseIcon name="arrow-up-right" :size="14" />
          </RouterLink>
        </div>
      </div>

      <div class="editorial-hero__visual">
        <div class="editorial-hero__frame">
          <img
            class="editorial-hero__photo"
            :src="lattePhoto"
            alt="山胡椒拿铁的拉花与杯碟"
            fetchpriority="high"
          />
        </div>
        <a
          href="#diner-picks"
          class="editorial-hero__card"
          aria-label="查看本店推荐：山胡椒拿铁"
        >
          <small>HOUSE PICK · 季节推荐</small>
          <div class="editorial-hero__card-row">
            <strong>山胡椒拿铁</strong>
            <BaseIcon name="arrow-up-right" :size="16" />
          </div>
        </a>
      </div>
    </div>
  </section>

  <nav class="editorial-guide" aria-label="山野快捷入口">
    <div class="container editorial-guide__inner">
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
      <p class="editorial-guide__status">
        <i></i>
        {{ openStores }} / {{ totalStores }} 家门店营业中
      </p>
    </div>
  </nav>
</template>

<style scoped>
.editorial-hero {
  position: relative;
  overflow: hidden;
  padding-block: clamp(32px, 4.5vw, 58px);
  color: var(--ink);
  background:
    radial-gradient(circle at 82% 16%, rgb(207 166 104 / 18%), transparent 34%),
    var(--paper);
  border-bottom: 1px solid var(--line);
}

.editorial-hero__grid {
  display: grid;
  grid-template-columns: minmax(0, 1.08fr) minmax(300px, 0.92fr);
  align-items: center;
  gap: clamp(28px, 5vw, 72px);
}

.editorial-hero__copy {
  min-width: 0;
}

.editorial-hero__label {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.2em;
}

.editorial-hero__label i {
  font-style: normal;
  opacity: 0.55;
}

.editorial-hero__title {
  margin-top: 20px;
  font-family: var(--font-serif);
  font-size: clamp(46px, 5.8vw, 76px);
  font-weight: 500;
  line-height: 1.06;
  letter-spacing: 0.02em;
}

.editorial-hero__title span {
  display: block;
  margin-top: 12px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: clamp(13px, 1.3vw, 17px);
  font-weight: 500;
  letter-spacing: 0.24em;
}

.editorial-hero__journal {
  margin: 22px 0 12px;
  color: var(--clay);
  font-family: var(--font-display);
  font-size: clamp(22px, 2.5vw, 34px);
  font-style: italic;
  line-height: 1.15;
  letter-spacing: 0.06em;
}

.editorial-hero__intro {
  max-width: 440px;
  color: var(--ink-soft);
  font-size: 16px;
  line-height: 1.8;
}

.editorial-hero__actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 18px 26px;
  margin-top: 28px;
}

.editorial-hero__order {
  --btn-bg: var(--forest);
  --btn-fg: var(--paper-soft);
}

.editorial-hero__beans {
  color: var(--ink-soft);
}

.editorial-hero__visual {
  position: relative;
  display: grid;
  justify-items: end;
  min-width: 0;
}

.editorial-hero__frame {
  width: min(100%, 480px);
  height: clamp(340px, 46vh, 450px);
  overflow: hidden;
  border: 1px solid var(--line-strong);
  border-radius: 220px 220px 4px 4px;
  background: var(--paper-deep);
  box-shadow: var(--shadow);
}

.editorial-hero__photo {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: 52% 48%;
  transition: transform 1.1s var(--ease);
}

.editorial-hero__frame:hover .editorial-hero__photo {
  transform: scale(1.03);
}

.editorial-hero__card {
  position: absolute;
  bottom: 20px;
  left: 0;
  z-index: 2;
  display: grid;
  gap: 5px;
  min-width: 196px;
  padding: 13px 16px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  color: var(--ink);
  background: color-mix(in srgb, var(--paper-soft) 95%, transparent);
  backdrop-filter: blur(8px);
  box-shadow: var(--shadow-soft);
  transition:
    transform 0.35s var(--ease),
    border-color 0.3s ease;
}

.editorial-hero__card:hover {
  border-color: var(--clay);
  transform: translateY(-3px);
}

.editorial-hero__card small {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.14em;
}

.editorial-hero__card-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.editorial-hero__card strong {
  font-family: var(--font-serif);
  font-size: 18px;
  font-weight: 500;
}

.editorial-guide {
  color: var(--ink);
  background: var(--paper-soft);
  border-bottom: 1px solid var(--line);
}

.editorial-guide__inner {
  display: grid;
  grid-template-columns: repeat(3, 1fr) auto;
  align-items: stretch;
}

.editorial-guide__inner a {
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

.editorial-guide__inner a:first-child {
  padding-left: 0;
}

.editorial-guide__inner a:hover {
  color: var(--clay);
  background: rgb(234 225 210 / 45%);
}

.editorial-guide__inner a span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.1em;
}

.editorial-guide__inner a svg {
  margin-left: auto;
  color: var(--muted);
}

.editorial-guide__status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 0 0 18px;
  color: var(--muted);
  font-size: 12px;
  white-space: nowrap;
}

.editorial-guide__status i {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #6d8c5a;
}

@media (max-width: 960px) {
  .editorial-hero__grid {
    grid-template-columns: 1fr 0.88fr;
    gap: 28px;
  }

  .editorial-hero__frame {
    height: 330px;
  }

  .editorial-guide__inner {
    grid-template-columns: repeat(3, 1fr);
  }

  .editorial-guide__status {
    display: none;
  }

  .editorial-guide__inner a:last-of-type {
    border-right: 0;
  }
}

@media (max-width: 740px) {
  .editorial-hero {
    padding-block: 16px 20px;
  }

  .editorial-hero__grid {
    grid-template-columns: 1fr;
    gap: 14px;
  }

  .editorial-hero__visual {
    order: -1;
    justify-items: stretch;
  }

  .editorial-hero__frame {
    width: 100%;
    height: 148px;
    border-radius: 90px 90px 2px 2px;
  }

  .editorial-hero__card {
    right: 10px;
    bottom: 10px;
    left: auto;
    min-width: 0;
    padding: 7px 10px;
    gap: 2px;
  }

  .editorial-hero__card small {
    font-size: 8px;
  }

  .editorial-hero__card strong {
    font-size: 13px;
  }

  .editorial-hero__label {
    font-size: 9px;
    letter-spacing: 0.14em;
  }

  .editorial-hero__title {
    margin-top: 8px;
    font-size: 38px;
  }

  .editorial-hero__title span {
    margin-top: 5px;
    font-size: 11px;
    letter-spacing: 0.18em;
  }

  .editorial-hero__journal {
    margin: 8px 0 6px;
    font-size: 20px;
  }

  .editorial-hero__intro {
    font-size: 13px;
    line-height: 1.5;
  }

  .editorial-hero__actions {
    gap: 14px;
    margin-top: 12px;
  }

  .editorial-hero__order {
    min-height: 42px;
    padding-inline: 18px;
  }

  .editorial-guide__inner a {
    justify-content: center;
    padding: 13px 6px;
    gap: 5px;
    font-size: 12px;
  }

  .editorial-guide__inner a:first-child {
    padding-left: 6px;
  }

  .editorial-guide__inner a span {
    display: none;
  }

  .editorial-guide__inner a svg {
    margin-left: 0;
    width: 12px;
  }
}

@media (max-width: 360px) {
  .editorial-hero {
    padding-block: 12px 14px;
  }

  .editorial-hero__frame {
    height: 114px;
  }

  .editorial-hero__title {
    font-size: 32px;
  }

  .editorial-hero__journal {
    font-size: 17px;
  }

  .editorial-hero__actions {
    margin-top: 10px;
  }

  .editorial-hero__order {
    min-height: 38px;
  }
}
</style>

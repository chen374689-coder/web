<script setup>
import BaseIcon from '@/components/BaseIcon.vue'
import lattePhoto from '@/assets/images/flat-white.jpg'

defineProps({ openStores: Number, totalStores: Number })
</script>

<template>
  <section class="diner-hero" aria-labelledby="diner-brand">
    <img class="diner-hero__photo" :src="lattePhoto" alt="山胡椒拿铁的拉花与杯碟" fetchpriority="high" />
    <div class="container diner-hero__inner">
      <div class="diner-hero__copy">
        <p class="diner-hero__label">EST. 2021 <span aria-hidden="true">✦</span> SPECIALTY COFFEE</p>
        <h1 id="diner-brand">山野咖啡 <span>SAN WILD COFFEE</span></h1>
        <p class="diner-hero__club">COFFEE CLUB</p>
        <p class="diner-hero__intro">从第一杯拿铁，到最后一口甜点。</p>
        <RouterLink to="/menu" class="btn diner-hero__order">
          查看今日菜单 <BaseIcon name="arrow-right" :size="19" />
        </RouterLink>
      </div>
      <a href="#diner-picks" class="diner-hero__sticker" aria-label="查看本店推荐：山胡椒拿铁">
        <small>HOUSE PICK</small><strong>山胡椒拿铁</strong><BaseIcon name="arrow-up-right" :size="17" />
      </a>
    </div>
  </section>

  <nav class="diner-guide" aria-label="山野快捷入口">
    <div class="container diner-guide__inner">
      <a href="#diner-picks"><span>01</span> 本店推荐 <BaseIcon name="chevron-down" :size="16" /></a>
      <RouterLink to="/beans"><span>02</span> 咖啡豆单 <BaseIcon name="arrow-up-right" :size="16" /></RouterLink>
      <RouterLink to="/stores"><span>03</span> 门店与预约 <BaseIcon name="arrow-up-right" :size="16" /></RouterLink>
      <p>{{ openStores }} / {{ totalStores }} 家门店营业中</p>
    </div>
  </nav>
</template>

<style scoped>
.diner-hero {
  position: relative;
  isolation: isolate;
  display: grid;
  align-items: center;
  min-height: 490px;
  overflow: hidden;
  color: var(--cream);
  background: #4a251b;
  border-bottom: 3px solid var(--ink);
}

.diner-hero__photo {
  position: absolute;
  z-index: -2;
  inset: 0 0 0 auto;
  width: 63%;
  height: 100%;
  object-position: 52% 51%;
}

.diner-hero::after {
  content: '';
  position: absolute;
  z-index: -1;
  inset: 0;
  background: var(--clay);
  clip-path: polygon(0 0, 57% 0, 48% 100%, 0 100%);
}

.diner-hero__inner { position: relative; padding-block: 42px 54px; }
.diner-hero__copy { width: 51%; }
.diner-hero__label { font: 700 13px var(--font-mono); }
.diner-hero__label span { color: var(--gold); margin-inline: 6px; }
.diner-hero h1 { margin-top: 17px; font-size: 92px; font-weight: 900; line-height: 1; letter-spacing: 0; }
.diner-hero h1 span { display: block; font: 800 18px var(--font-display); margin-top: 12px; }
.diner-hero__club {
  color: var(--gold);
  font: italic 900 66px/1.1 var(--font-display);
  margin: 17px 0 13px;
  text-shadow: 3px 4px 0 var(--ink);
}
.diner-hero__intro { font-size: 16px; font-weight: 700; }
.diner-hero__order { --btn-bg: var(--gold); --btn-fg: var(--ink); margin-top: 22px; font-size: 15px; }
.diner-hero__sticker {
  position: absolute;
  bottom: 22px;
  right: 0;
  display: grid;
  grid-template-columns: auto auto;
  align-items: center;
  gap: 3px 12px;
  background: var(--gold);
  color: var(--ink);
  border: 3px solid var(--ink);
  box-shadow: 5px 5px 0 var(--ink);
  padding: 10px 14px;
  transform: rotate(-8deg);
}
.diner-hero__sticker small { grid-column: 1 / -1; font: 700 11px var(--font-mono); }
.diner-hero__sticker strong { font-size: 20px; }
.diner-hero__sticker:hover { transform: rotate(-3deg); }
.diner-guide { color: var(--cream); background: var(--forest); border-bottom: 3px solid var(--ink); }
.diner-guide__inner { display: grid; grid-template-columns: repeat(3, 1fr) auto; }
.diner-guide__inner a { display: flex; gap: 12px; align-items: center; padding: 15px 12px; font-weight: 800; }
.diner-guide__inner a:hover { color: var(--ink); background: var(--gold); }
.diner-guide__inner a span { font: 700 12px var(--font-mono); }
.diner-guide__inner a svg { margin-left: auto; }
.diner-guide__inner p { align-self: center; padding: 0 12px; color: var(--gold); font-size: 12px; }

@media (max-width: 1000px) {
  .diner-hero h1 { font-size: 68px; }
  .diner-hero__club { font-size: 48px; }
}

@media (max-width: 740px) {
  .diner-hero { align-items: end; min-height: 435px; }
  .diner-hero__inner { padding-block: 134px 24px; }
  .diner-hero__photo { inset: 0 0 auto; width: 100%; height: 73%; object-position: center 45%; }
  .diner-hero::after { clip-path: polygon(0 29%, 100% 48%, 100% 100%, 0 100%); }
  .diner-hero__copy { width: auto; }
  .diner-hero h1 { margin-top: 11px; font-size: 55px; }
  .diner-hero h1 span { margin-top: 8px; font-size: 13px; }
  .diner-hero__club { margin-block: 8px; font-size: 39px; }
  .diner-hero__intro { font-size: 14px; }
  .diner-hero__order { margin-top: 14px; }
  .diner-hero__sticker { top: 20px; bottom: auto; right: 5px; padding: 6px 8px; gap: 2px 5px; }
  .diner-hero__sticker strong { font-size: 14px; }
  .diner-guide__inner { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .diner-guide__inner a { justify-content: center; padding: 13px 0; gap: 4px; font-size: 12px; }
  .diner-guide__inner a svg { width: 12px; margin-left: 0; }
  .diner-guide__inner a span, .diner-guide__inner p { display: none; }
}

@media (max-width: 360px) {
  .diner-hero { min-height: 414px; }
  .diner-hero__inner { padding-top: 118px; }
  .diner-hero h1 { font-size: 48px; }
  .diner-hero__club { font-size: 35px; }
}
</style>

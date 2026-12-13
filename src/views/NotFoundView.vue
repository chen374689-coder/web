<script setup>
import BaseIcon from '@/components/BaseIcon.vue'
</script>

<template>
  <section class="not-found">
    <div class="container not-found__inner">
      <div class="not-found__copy">
        <p class="eyebrow eyebrow--plain">404 / LOST ON THE MOUNTAIN</p>
        <h1 class="not-found__title display">好像走错<br /><em>一条山路。</em></h1>
        <p>这个页面不在地图上。也许咖啡已经喝完，也许链接少了一个字母。</p>
        <div class="not-found__actions">
          <RouterLink to="/" class="btn">
            回到山脚
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
          <RouterLink to="/menu" class="btn btn--outline">去喝一杯</RouterLink>
        </div>
      </div>

      <div class="not-found__visual" aria-hidden="true">
        <span class="not-found__num display-en">404</span>
        <div class="not-found__cup">
          <span class="not-found__steam"></span>
          <span class="not-found__steam not-found__steam--two"></span>
          <span class="not-found__handle"></span>
        </div>
        <span class="not-found__note">NO COFFEE HERE · KEEP WALKING</span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.not-found {
  display: grid;
  align-items: center;
  min-height: 92vh;
  padding-top: calc(var(--header-h) + 40px);
  padding-bottom: 60px;
  overflow: hidden;
  background:
    radial-gradient(circle at 78% 38%, rgba(199, 161, 101, 0.16), transparent 24%),
    var(--paper);
}

.not-found__inner {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 50px;
  align-items: center;
}

.not-found__title {
  margin-top: 22px;
  font-size: clamp(52px, 7vw, 100px);
  line-height: 1.02;
}

.not-found__title em {
  color: var(--clay);
  font-style: italic;
}

.not-found__copy > p:not(.eyebrow) {
  max-width: 370px;
  margin-top: 22px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.9;
}

.not-found__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  margin-top: 27px;
}

.not-found__visual {
  position: relative;
  display: grid;
  place-items: center;
  min-height: 470px;
}

.not-found__num {
  position: absolute;
  color: transparent;
  font-size: clamp(190px, 28vw, 360px);
  line-height: 0.8;
  -webkit-text-stroke: 1px rgba(28, 36, 29, 0.12);
}

.not-found__cup {
  position: relative;
  z-index: 1;
  width: 175px;
  height: 130px;
  margin-top: 30px;
  border: 1px solid var(--forest);
  border-radius: 4px 4px 50px 50px;
  background: rgba(250, 247, 240, 0.4);
}

.not-found__cup::after {
  content: "";
  position: absolute;
  right: 8px;
  bottom: 8px;
  left: 8px;
  height: 44%;
  border-radius: 3px 3px 42px 42px;
  background: #6d432c;
  opacity: 0.8;
}

.not-found__handle {
  position: absolute;
  top: 29px;
  right: -34px;
  width: 48px;
  height: 58px;
  border: 1px solid var(--forest);
  border-left: 0;
  border-radius: 0 30px 30px 0;
}

.not-found__steam {
  position: absolute;
  top: -42px;
  left: 57px;
  width: 1px;
  height: 30px;
  background: var(--line-strong);
  transform: rotate(9deg);
}

.not-found__steam--two {
  left: 94px;
  height: 23px;
  transform: rotate(-9deg);
}

.not-found__note {
  position: absolute;
  bottom: 30px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.14em;
}

@media (max-width: 820px) {
  .not-found__inner {
    grid-template-columns: 1fr;
  }

  .not-found__visual {
    min-height: 320px;
    order: -1;
  }

  .not-found__num {
    font-size: 50vw;
  }

  .not-found__cup {
    width: 130px;
    height: 98px;
  }

  .not-found__handle {
    top: 22px;
    right: -27px;
    width: 38px;
    height: 44px;
  }
}
</style>

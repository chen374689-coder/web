<script setup>
import BaseIcon from './BaseIcon.vue'

/**
 * 异步组件示例：
 * 在 <script setup> 顶层使用 await，组件会以 async setup 运行。
 * 首页用 <Suspense> 包裹它，在 Promise 完成前展示骨架屏。
 */
const quote = await new Promise((resolve) => {
  window.setTimeout(
    () =>
      resolve({
        text: '咖啡不是用来赶走困意的，\n它只是给忙碌的一天，留一条缝。',
        source: '山野手记 · 第 07 页',
      }),
    900,
  )
})
</script>

<template>
  <figure class="quote">
    <BaseIcon name="quote" :size="40" :stroke-width="1" class="quote__mark" />
    <blockquote class="quote__text display">{{ quote.text }}</blockquote>
    <figcaption class="quote__source">
      <span class="quote__line"></span>
      {{ quote.source }}
    </figcaption>
  </figure>
</template>

<style scoped>
.quote {
  display: grid;
  justify-items: center;
  gap: 28px;
  max-width: 920px;
  margin-inline: auto;
  padding: 30px;
  text-align: center;
}

.quote__mark {
  color: var(--gold);
  opacity: 0.7;
}

.quote__text {
  font-size: clamp(28px, 4vw, 54px);
  line-height: 1.45;
  white-space: pre-line;
}

.quote__source {
  display: inline-flex;
  align-items: center;
  gap: 14px;
  color: rgba(243, 238, 228, 0.58);
  font-size: 10px;
  letter-spacing: 0.12em;
}

.quote__line {
  width: 32px;
  height: 1px;
  background: currentColor;
  opacity: 0.5;
}
</style>

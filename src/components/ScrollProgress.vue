<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'

const progress = ref(0)
const visible = ref(false)

function onScroll() {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight
  progress.value = scrollable > 0 ? Math.min(1, window.scrollY / scrollable) : 0
  visible.value = window.scrollY > 120
}

onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})

onUnmounted(() => window.removeEventListener('scroll', onScroll))

const percent = computed(() => `${(progress.value * 100).toFixed(1)}%`)
</script>

<template>
  <div class="progress" :class="{ 'progress--visible': visible }" aria-hidden="true">
    <span class="progress__track">
      <span class="progress__bar" :style="{ transform: `scaleY(${progress})` }"></span>
    </span>
    <span class="progress__value">{{ Math.round(progress * 100) }}</span>
  </div>
</template>

<style scoped>
.progress {
  position: fixed;
  right: 22px;
  bottom: 26px;
  z-index: 25;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  opacity: 0;
  transform: translateY(10px);
  pointer-events: none;
  transition:
    opacity 0.35s ease,
    transform 0.35s ease;
}

.progress--visible {
  opacity: 1;
  transform: translateY(0);
}

.progress__track {
  position: relative;
  width: 1px;
  height: 54px;
  overflow: hidden;
  background: rgba(28, 36, 29, 0.18);
}

.progress__bar {
  position: absolute;
  inset: 0;
  background: var(--clay);
  transform-origin: top;
  transition: transform 0.15s linear;
}

.progress__value {
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.06em;
  writing-mode: vertical-rl;
}

@media (max-width: 720px) {
  .progress {
    display: none;
  }
}
</style>

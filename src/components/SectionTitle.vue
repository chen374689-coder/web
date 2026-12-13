<script setup>
import BaseIcon from './BaseIcon.vue'

defineProps({
  index: { type: String, default: '' },
  eyebrow: { type: String, default: '' },
  title: { type: String, required: true },
  description: { type: String, default: '' },
  link: { type: [String, Object], default: '' },
  linkText: { type: String, default: '探索更多' },
  light: { type: Boolean, default: false },
})
</script>

<template>
  <header class="section-head" :class="{ 'section-head--light': light }">
    <div class="section-head__top">
      <div class="section-head__label">
        <span v-if="index" class="section-head__index">{{ index }}</span>
        <span v-if="eyebrow" class="section-head__eyebrow">{{ eyebrow }}</span>
      </div>
      <slot name="aside" />
    </div>

    <div class="section-head__main">
      <h2 class="section-head__title display">{{ title }}</h2>
      <div class="section-head__right">
        <p v-if="description" class="section-head__desc">{{ description }}</p>
        <RouterLink v-if="link" :to="link" class="text-link">
          {{ linkText }}
          <BaseIcon name="arrow-up-right" :size="14" />
        </RouterLink>
        <slot />
      </div>
    </div>
  </header>
</template>

<style scoped>
.section-head {
  padding-bottom: 38px;
  border-bottom: 1px solid var(--line);
}

.section-head__top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 24px;
}

.section-head__label {
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-head__index {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.12em;
}

.section-head__eyebrow {
  color: var(--muted);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.22em;
}

.section-head__main {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(260px, 0.8fr);
  align-items: end;
  gap: 32px;
}

.section-head__title {
  max-width: 760px;
  font-size: clamp(34px, 4.4vw, 66px);
}

.section-head__right {
  display: grid;
  justify-items: start;
  gap: 16px;
  padding-bottom: 4px;
}

.section-head__desc {
  max-width: 380px;
  color: var(--muted);
  font-size: 13px;
  line-height: 1.8;
}

.section-head--light {
  color: var(--paper);
  border-color: rgba(243, 238, 228, 0.18);
}

.section-head--light .section-head__desc,
.section-head--light .section-head__eyebrow {
  color: rgba(243, 238, 228, 0.58);
}

.section-head--light .section-head__index {
  color: var(--gold);
}

@media (max-width: 760px) {
  .section-head__main {
    grid-template-columns: 1fr;
    gap: 18px;
  }

  .section-head {
    padding-bottom: 26px;
  }
}
</style>

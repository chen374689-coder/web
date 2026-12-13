<script setup>
defineProps({
  eyebrow: { type: String, default: '' },
  index: { type: String, default: '' },
  title: { type: String, required: true },
  en: { type: String, default: '' },
  intro: { type: String, default: '' },
  tone: { type: String, default: 'paper' },
})
</script>

<template>
  <header class="page-hero" :class="`page-hero--${tone}`">
    <div class="container page-hero__inner">
      <div class="page-hero__copy">
        <div class="page-hero__eyebrow-row">
          <span v-if="index" class="page-hero__index">{{ index }}</span>
          <span v-if="eyebrow" class="eyebrow eyebrow--plain">{{ eyebrow }}</span>
        </div>
        <h1 class="page-hero__title display">{{ title }}</h1>
        <p v-if="intro" class="page-hero__intro">{{ intro }}</p>
        <slot name="actions" />
      </div>

      <div class="page-hero__side">
        <slot name="aside" />
      </div>

      <span v-if="en" class="page-hero__en display-en" aria-hidden="true">{{ en }}</span>
    </div>
  </header>
</template>

<style scoped>
.page-hero {
  position: relative;
  overflow: hidden;
  padding: calc(var(--header-h) + 64px) 0 72px;
  border-bottom: var(--page-hero-border, 1px solid var(--line));
  color: var(--page-hero-text, inherit);
  background: var(--page-hero-background,
    radial-gradient(circle at 86% 14%, rgba(199, 161, 101, 0.13), transparent 25%),
    var(--paper));
}

.page-hero--dark {
  color: var(--page-hero-text, var(--paper));
  border-bottom: var(--page-hero-border, 1px solid rgba(243, 238, 228, 0.15));
  background: var(--page-hero-background,
    radial-gradient(circle at 82% 18%, rgba(199, 161, 101, 0.18), transparent 28%),
    var(--forest));
}

.page-hero__inner {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(240px, 0.85fr);
  align-items: end;
  gap: 56px;
}

.page-hero__eyebrow-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 24px;
}

.page-hero__index {
  color: var(--page-hero-accent, var(--clay));
  font-family: var(--font-display);
  font-size: 12px;
  letter-spacing: 0.12em;
}

.page-hero--dark .page-hero__index {
  color: var(--page-hero-accent, var(--gold));
}

.page-hero__eyebrow-row .eyebrow {
  color: var(--page-hero-accent, var(--muted));
}

.page-hero__title {
  position: relative;
  z-index: 1;
  font-size: clamp(50px, 7.6vw, 110px);
  line-height: 0.94;
  white-space: pre-line;
}

.page-hero__intro {
  max-width: 510px;
  margin-top: 26px;
  color: var(--page-hero-text, var(--muted));
  font-size: 14px;
  line-height: 1.85;
}

.page-hero--dark .page-hero__intro {
  color: var(--page-hero-text, rgba(243, 238, 228, 0.62));
}

.page-hero__side {
  position: relative;
  z-index: 2;
  display: grid;
  justify-items: end;
}

.page-hero__en {
  position: absolute;
  right: 0;
  bottom: -0.16em;
  z-index: 0;
  color: transparent;
  font-size: clamp(70px, 11vw, 170px);
  line-height: 1;
  letter-spacing: -0.03em;
  -webkit-text-stroke: 1px var(--page-hero-outline, rgba(28, 36, 29, 0.1));
  pointer-events: none;
  user-select: none;
}

.page-hero--dark .page-hero__en {
  -webkit-text-stroke-color: var(--page-hero-outline, rgba(243, 238, 228, 0.12));
}

.page-hero :slotted(.hero-note) {
  max-width: 250px;
  padding-left: 18px;
  border-left: 1px solid var(--line-strong);
  color: var(--muted);
  font-size: 12px;
  line-height: 1.8;
}

.page-hero--dark :slotted(.hero-note) {
  color: rgba(243, 238, 228, 0.58);
  border-color: rgba(243, 238, 228, 0.22);
}

@media (max-width: 820px) {
  .page-hero {
    padding: calc(var(--header-h) + 42px) 0 48px;
  }

  .page-hero__inner {
    grid-template-columns: 1fr;
    gap: 30px;
  }

  .page-hero__side {
    justify-items: start;
  }

  .page-hero__en {
    bottom: 0;
    font-size: 24vw;
    opacity: 0.75;
  }
}
</style>

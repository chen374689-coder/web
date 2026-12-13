<script setup>
defineProps({
  light: { type: Boolean, default: false },
  compact: { type: Boolean, default: false },
})
</script>

<template>
  <RouterLink to="/" class="brand" :class="{ 'brand--light': light, 'brand--compact': compact }" aria-label="山野咖啡首页">
    <span class="brand__seal">
      <span class="brand__cn">山野</span>
      <span class="brand__dot"></span>
    </span>
    <span class="brand__word">
      <strong>SAN WILD</strong>
      <small>COFFEE · 咖啡</small>
    </span>
  </RouterLink>
</template>

<style scoped>
.brand {
  display: inline-flex;
  align-items: center;
  gap: 12px;
  color: var(--ink);
}

.brand__seal {
  position: relative;
  display: grid;
  place-items: center;
  width: 42px;
  height: 42px;
  border: 1px solid currentColor;
  border-radius: 2px;
  transition: background 0.35s var(--ease), color 0.35s var(--ease);
}

.brand__seal::before {
  content: "";
  position: absolute;
  inset: 4px;
  border: 1px solid currentColor;
  border-radius: 1px;
  opacity: 0.35;
}

.brand__cn {
  font-family: var(--font-serif);
  font-size: 15px;
  line-height: 1;
  letter-spacing: 0.04em;
}

.brand__dot {
  position: absolute;
  right: 7px;
  bottom: 7px;
  width: 3px;
  height: 3px;
  border-radius: 50%;
  background: var(--clay);
}

.brand__word {
  display: grid;
  gap: 2px;
}

.brand__word strong {
  font-family: var(--font-display);
  font-size: 15px;
  font-weight: 500;
  line-height: 1;
  letter-spacing: 0.09em;
}

.brand__word small {
  color: var(--muted);
  font-size: 7px;
  font-weight: 600;
  letter-spacing: 0.22em;
  line-height: 1.2;
}

.brand:hover .brand__seal {
  color: var(--paper-soft);
  background: var(--forest);
}

.brand--light {
  color: var(--paper-soft);
}

.brand--light .brand__word small {
  color: rgba(243, 238, 228, 0.55);
}

.brand--light:hover .brand__seal {
  color: var(--forest);
  background: var(--paper-soft);
}

.brand--compact .brand__word {
  display: none;
}

@media (max-width: 360px) {
  .brand__word small {
    display: none;
  }
}
</style>

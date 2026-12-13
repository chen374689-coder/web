<script setup>
defineProps({
  profile: { type: Array, required: true },
  accent: { type: String, default: '#b35f38' },
})
</script>

<template>
  <div class="flavor" v-reveal>
    <div v-for="item in profile" :key="item.label" class="flavor__row">
      <span class="flavor__label">{{ item.label }}</span>
      <span class="flavor__track">
        <i :style="{ '--bar': `${item.value}%`, background: accent }"></i>
      </span>
      <span class="flavor__value">{{ item.value }}</span>
    </div>
  </div>
</template>

<style scoped>
.flavor {
  display: grid;
  gap: 13px;
}

.flavor__row {
  display: grid;
  grid-template-columns: 38px 1fr 24px;
  align-items: center;
  gap: 12px;
}

.flavor__label,
.flavor__value {
  color: var(--muted);
  font-size: 9px;
}

.flavor__value {
  font-family: var(--font-display);
  text-align: right;
}

.flavor__track {
  height: 2px;
  overflow: hidden;
  background: rgba(28, 36, 29, 0.1);
}

.flavor__track i {
  display: block;
  height: 100%;
  width: 0;
  transition: width 1.1s var(--ease) 0.15s;
}

.flavor.is-visible .flavor__track i {
  width: var(--bar);
}
</style>

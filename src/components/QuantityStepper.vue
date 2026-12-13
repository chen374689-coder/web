<script setup>
import BaseIcon from './BaseIcon.vue'

const model = defineModel({ type: Number, default: 1 })

const props = defineProps({
  min: { type: Number, default: 1 },
  max: { type: Number, default: 99 },
  light: { type: Boolean, default: false },
})

function decrease() {
  model.value = Math.max(props.min, model.value - 1)
}

function increase() {
  model.value = Math.min(props.max, model.value + 1)
}
</script>

<template>
  <div class="stepper" :class="{ 'stepper--light': light }">
    <button type="button" aria-label="减少数量" :disabled="model <= min" @click="decrease">
      <BaseIcon name="minus" :size="13" />
    </button>
    <input
      v-model.number="model"
      type="number"
      :min="min"
      :max="max"
      aria-label="数量"
      @blur="model = Math.min(max, Math.max(min, Number(model) || min))"
    />
    <button type="button" aria-label="增加数量" :disabled="model >= max" @click="increase">
      <BaseIcon name="plus" :size="13" />
    </button>
  </div>
</template>

<style scoped>
.stepper {
  display: inline-flex;
  align-items: center;
  height: 38px;
  border: 1px solid var(--line);
  border-radius: 999px;
  overflow: hidden;
}

.stepper button {
  display: grid;
  place-items: center;
  width: 34px;
  height: 100%;
  color: var(--ink-soft);
  transition: background 0.2s ease, color 0.2s ease;
}

.stepper button:hover:not(:disabled) {
  color: var(--paper-soft);
  background: var(--forest);
}

.stepper button:disabled {
  opacity: 0.28;
  cursor: not-allowed;
}

.stepper input {
  width: 30px;
  border: 0;
  outline: 0;
  color: inherit;
  background: transparent;
  font-size: 12px;
  font-weight: 600;
  text-align: center;
  -moz-appearance: textfield;
}

.stepper input::-webkit-outer-spin-button,
.stepper input::-webkit-inner-spin-button {
  margin: 0;
  -webkit-appearance: none;
}

.stepper--light {
  border-color: rgba(243, 238, 228, 0.24);
}

.stepper--light button {
  color: var(--paper);
}

.stepper--light button:hover:not(:disabled) {
  color: var(--forest);
  background: var(--paper-soft);
}
</style>

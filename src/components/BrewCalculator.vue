<script setup>
import { computed, ref, watch } from 'vue'
import BaseIcon from './BaseIcon.vue'

const dose = ref(15)
const ratio = ref(16)
const cups = ref(1)
const ice = ref(false)

const water = computed(() => Math.round(dose.value * ratio.value * cups.value))
const iceWater = computed(() => Math.round(water.value * 0.6))
const temp = computed(() => (ratio.value >= 16 ? 92 : 93))
const grind = computed(() => (ratio.value >= 16 ? '中细 · 白砂糖' : '中细 · 细砂糖'))
const time = computed(() => {
  const base = 130 + (dose.value - 15) * 4 + (ratio.value - 16) * 3
  const minutes = Math.floor(base / 60)
  const seconds = String(base % 60).padStart(2, '0')
  return `${minutes}:${seconds}`
})
const strength = computed(() => {
  if (ratio.value <= 14) return '浓郁'
  if (ratio.value <= 16) return '平衡'
  return '清透'
})

const presets = [
  { label: '浓郁', ratio: 14 },
  { label: '平衡', ratio: 16 },
  { label: '清透', ratio: 18 },
]

watch(dose, (value) => {
  if (value < 10) dose.value = 10
  if (value > 30) dose.value = 30
})

function applyPreset(value) {
  ratio.value = value
}
</script>

<template>
  <div class="brew">
    <div class="brew__head">
      <div>
        <p class="eyebrow eyebrow--plain">BREW LAB / 冲煮实验室</p>
        <h3 class="brew__title display">今天，想喝多浓？</h3>
      </div>
      <span class="brew__strength">{{ strength }}</span>
    </div>

    <div class="brew__controls">
      <label class="range">
        <span class="range__label">
          <span>粉量</span>
          <strong>{{ dose }}<small>g</small></strong>
        </span>
        <input v-model.number="dose" type="range" min="10" max="30" step="1" />
        <span class="range__scale"><i>10g</i><i>30g</i></span>
      </label>

      <div class="brew__ratio">
        <span class="range__label"><span>粉水比</span><strong>1 : {{ ratio }}</strong></span>
        <div class="brew__presets">
          <button
            v-for="preset in presets"
            :key="preset.label"
            type="button"
            :class="{ 'is-active': ratio === preset.ratio }"
            @click="applyPreset(preset.ratio)"
          >
            {{ preset.label }}
          </button>
        </div>
      </div>

      <div class="brew__ice">
        <span class="range__label"><span>杯数</span><strong>{{ cups }}<small>杯</small></strong></span>
        <div class="brew__cups">
          <button
            v-for="n in 3"
            :key="n"
            type="button"
            :class="{ 'is-active': cups === n }"
            @click="cups = n"
          >
            {{ n }}
          </button>
        </div>
      </div>

      <label class="brew__toggle">
        <input v-model="ice" type="checkbox" />
        <span class="brew__toggle-track"><i></i></span>
        <span>加冰（日式冰手冲）</span>
      </label>
    </div>

    <div class="brew__result">
      <div class="brew__numbers">
        <div>
          <small>总水量</small>
          <strong>{{ ice ? iceWater : water }}<em>g</em></strong>
        </div>
        <div>
          <small>水温</small>
          <strong>{{ temp }}<em>°C</em></strong>
        </div>
        <div>
          <small>研磨度</small>
          <strong class="brew__grind">{{ grind }}</strong>
        </div>
        <div>
          <small>目标时间</small>
          <strong>{{ time }}</strong>
        </div>
      </div>

      <div class="brew__cup" :style="{ '--fill': `${Math.min(100, 34 + ratio * 2.8)}%` }">
        <span class="brew__cup-liquid"></span>
        <span class="brew__cup-handle"></span>
        <span class="brew__steam brew__steam--one"></span>
        <span class="brew__steam brew__steam--two"></span>
      </div>
    </div>

    <p class="brew__tip">
      <BaseIcon name="info" :size="12" />
      {{ ice ? `使用 ${iceWater}g 热水 + ${water - iceWater}g 冰，风味更干净。` : '注水分为三段：闷蒸 30g、第二段至 60%、第三段收尾。' }}
    </p>
  </div>
</template>

<style scoped>
.brew {
  padding: 28px;
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.brew__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  padding-bottom: 22px;
  border-bottom: 1px solid var(--line);
}

.brew__title {
  margin-top: 8px;
  font-size: 30px;
}

.brew__strength {
  padding: 5px 10px;
  border: 1px solid rgba(179, 95, 56, 0.35);
  border-radius: 999px;
  color: var(--clay);
  font-size: 9px;
}

.brew__controls {
  display: grid;
  gap: 21px;
  padding: 22px 0;
}

.range {
  display: grid;
  gap: 10px;
}

.range__label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
  color: var(--muted);
  font-size: 10px;
}

.range__label strong {
  color: var(--ink);
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 400;
}

.range__label small {
  margin-left: 2px;
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 8px;
}

.range input[type="range"] {
  width: 100%;
  height: 2px;
  margin: 8px 0 2px;
  appearance: none;
  background: var(--line);
  cursor: pointer;
}

.range input[type="range"]::-webkit-slider-thumb {
  width: 15px;
  height: 15px;
  border: 2px solid var(--paper-soft);
  border-radius: 50%;
  background: var(--clay);
  box-shadow: 0 0 0 1px var(--clay);
  appearance: none;
}

.range input[type="range"]::-moz-range-thumb {
  width: 13px;
  height: 13px;
  border: 2px solid var(--paper-soft);
  border-radius: 50%;
  background: var(--clay);
}

.range__scale {
  display: flex;
  justify-content: space-between;
  color: #a7a495;
  font-size: 7px;
}

.range__scale i {
  font-style: normal;
}

.brew__presets,
.brew__cups {
  display: flex;
  gap: 6px;
  margin-top: 8px;
}

.brew__presets button,
.brew__cups button {
  flex: 1;
  min-height: 34px;
  border: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
  transition:
    background 0.25s ease,
    color 0.25s ease,
    border-color 0.25s ease;
}

.brew__presets button:hover,
.brew__cups button:hover {
  border-color: var(--line-strong);
}

.brew__presets button.is-active,
.brew__cups button.is-active {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.brew__toggle {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--muted);
  font-size: 9px;
  cursor: pointer;
}

.brew__toggle input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.brew__toggle-track {
  position: relative;
  width: 34px;
  height: 18px;
  border-radius: 999px;
  background: var(--line);
  transition: background 0.25s ease;
}

.brew__toggle-track i {
  position: absolute;
  top: 3px;
  left: 3px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--paper-soft);
  transition: transform 0.25s var(--ease);
}

.brew__toggle input:checked + .brew__toggle-track {
  background: var(--clay);
}

.brew__toggle input:checked + .brew__toggle-track i {
  transform: translateX(16px);
}

.brew__result {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  padding: 20px 0;
  border-top: 1px solid var(--line);
}

.brew__numbers {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px 28px;
}

.brew__numbers div {
  display: grid;
  gap: 1px;
}

.brew__numbers small {
  color: var(--muted);
  font-size: 7px;
  letter-spacing: 0.05em;
}

.brew__numbers strong {
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 400;
  line-height: 1.15;
}

.brew__numbers em {
  margin-left: 2px;
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 8px;
  font-style: normal;
}

.brew__grind {
  font-family: var(--font-sans) !important;
  font-size: 12px !important;
  line-height: 2 !important;
}

.brew__cup {
  position: relative;
  width: 82px;
  height: 68px;
  flex: none;
  overflow: hidden;
  border: 1px solid var(--line-strong);
  border-radius: 4px 4px 18px 18px;
}

.brew__cup::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 1;
  background: linear-gradient(to top, rgba(255, 253, 248, 0.12), transparent);
}

.brew__cup-liquid {
  position: absolute;
  right: 4px;
  bottom: 4px;
  left: 4px;
  height: var(--fill);
  border-radius: 2px 2px 13px 13px;
  background: #6e3f28;
  transition: height 0.55s var(--ease);
}

.brew__cup-handle {
  position: absolute;
  top: 17px;
  right: -15px;
  width: 22px;
  height: 28px;
  border: 1px solid var(--line-strong);
  border-left: 0;
  border-radius: 0 14px 14px 0;
}

.brew__steam {
  position: absolute;
  top: -14px;
  width: 1px;
  height: 16px;
  background: var(--line-strong);
  opacity: 0.55;
}

.brew__steam--one {
  left: 28px;
  transform: rotate(8deg);
}

.brew__steam--two {
  left: 46px;
  height: 12px;
  transform: rotate(-8deg);
}

.brew__tip {
  display: flex;
  gap: 8px;
  padding-top: 13px;
  border-top: 1px solid var(--line);
  color: var(--muted);
  font-size: 8px;
  line-height: 1.7;
}

.brew__tip svg {
  margin-top: 2px;
  flex: none;
}

@media (max-width: 520px) {
  .brew {
    padding: 20px;
  }

  .brew__cup {
    display: none;
  }

  .brew__numbers {
    width: 100%;
  }
}
</style>

<script setup>
defineProps({
  stores: { type: Array, required: true },
  activeId: { type: String, default: '' },
})

defineEmits(['select'])
</script>

<template>
  <div class="map">
    <svg class="map__canvas" viewBox="0 0 800 560" preserveAspectRatio="none" aria-hidden="true">
      <path d="M-20 390C120 330 190 420 300 360S520 300 620 340s160 30 220 0" fill="none" stroke="#b8c0ac" stroke-width="1.2" />
      <path d="M-20 410C120 350 190 440 300 380S520 320 620 360s160 30 220 0" fill="none" stroke="#b8c0ac" stroke-width="0.6" opacity="0.6" />
      <path d="M90 0C140 120 80 210 180 300s100 140 70 260" fill="none" stroke="#d0c6b3" stroke-width="0.8" />
      <path d="M600 0c-30 120 60 180 20 280s-60 170 10 280" fill="none" stroke="#d0c6b3" stroke-width="0.8" />
      <path d="M0 120c180 20 240 70 340 40s260-70 460-10" fill="none" stroke="#d0c6b3" stroke-width="0.7" stroke-dasharray="2 5" />
      <path d="M0 270c180-40 260 30 390-10s260 0 410-30" fill="none" stroke="#d0c6b3" stroke-width="0.7" stroke-dasharray="2 5" />
    </svg>

    <span class="map__label map__label--north">N ↑</span>
    <span class="map__label map__label--title">SAN WILD / 门店分布</span>
    <span class="map__label map__label--note">杭州 · 上海 · 成都</span>

    <button
      v-for="(store, index) in stores"
      :key="store.id"
      type="button"
      class="pin"
      :class="{ 'pin--active': activeId === store.id }"
      :style="{ left: `${store.x}%`, top: `${store.y}%` }"
      :aria-label="`选择${store.city}${store.name}`"
      :aria-pressed="activeId === store.id"
      @click="$emit('select', store.id)"
    >
      <span class="pin__dot"><i></i></span>
      <span class="pin__card">
        <small>0{{ index + 1 }} / {{ store.city }}</small>
        <strong>{{ store.name }}</strong>
        <em>{{ store.hours }}</em>
      </span>
    </button>

    <div class="map__compass" aria-hidden="true">
      <span></span>
      <span></span>
      <span></span>
      <span></span>
    </div>
  </div>
</template>

<style scoped>
.map {
  position: relative;
  min-height: 480px;
  overflow: hidden;
  border: 1px solid rgba(28, 36, 29, 0.18);
  background:
    radial-gradient(circle at 30% 30%, rgba(255, 253, 248, 0.7), transparent 30%),
    #e7ddcc;
}

.map::before {
  content: "";
  position: absolute;
  inset: 0;
  opacity: 0.22;
  background-image: radial-gradient(rgba(28, 36, 29, 0.45) 0.6px, transparent 0.6px);
  background-size: 8px 8px;
}

.map__canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.map__label {
  position: absolute;
  color: rgba(28, 36, 29, 0.48);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.12em;
}

.map__label--north {
  top: 22px;
  right: 24px;
  color: var(--ink-soft);
  font-size: 10px;
}

.map__label--title {
  top: 22px;
  left: 24px;
}

.map__label--note {
  right: 24px;
  bottom: 20px;
  font-family: var(--font-sans);
  font-size: 8px;
}

.pin {
  position: absolute;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 9px;
  transform: translate(-50%, -50%);
}

.pin__dot {
  position: relative;
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  flex: none;
  border: 1px solid rgba(243, 238, 228, 0.55);
  border-radius: 50%;
  color: var(--paper);
  background: var(--forest);
  box-shadow: 0 4px 14px rgba(21, 36, 27, 0.22);
  transition:
    background 0.3s ease,
    transform 0.3s var(--ease);
}

.pin__dot i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: currentColor;
}

.pin__dot::after {
  content: "";
  position: absolute;
  inset: -7px;
  border: 1px solid var(--forest);
  border-radius: 50%;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.pin:hover .pin__dot,
.pin--active .pin__dot {
  background: var(--clay);
  transform: scale(1.08);
}

.pin--active .pin__dot::after {
  opacity: 0.45;
  animation: pulse-soft 1.8s ease-in-out infinite;
}

.pin__card {
  display: grid;
  gap: 1px;
  min-width: 128px;
  padding: 8px 11px;
  border: 1px solid rgba(28, 36, 29, 0.14);
  color: var(--ink);
  background: rgba(255, 253, 248, 0.88);
  box-shadow: 0 8px 24px rgba(35, 42, 33, 0.08);
  text-align: left;
  backdrop-filter: blur(5px);
  transition:
    background 0.3s ease,
    color 0.3s ease;
}

.pin__card small {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.08em;
}

.pin__card strong {
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 400;
}

.pin__card em {
  color: var(--muted);
  font-size: 7px;
  font-style: normal;
}

.pin:hover .pin__card,
.pin--active .pin__card {
  color: var(--paper);
  background: var(--forest);
}

.pin:hover .pin__card em,
.pin--active .pin__card em {
  color: rgba(243, 238, 228, 0.58);
}

.map__compass {
  position: absolute;
  bottom: 20px;
  left: 24px;
  width: 36px;
  height: 36px;
  border: 1px solid rgba(28, 36, 29, 0.2);
  border-radius: 50%;
}

.map__compass span {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 1px;
  height: 8px;
  background: rgba(28, 36, 29, 0.35);
  transform-origin: top;
}

.map__compass span:nth-child(1) {
  transform: rotate(0deg);
}

.map__compass span:nth-child(2) {
  transform: rotate(90deg);
}

.map__compass span:nth-child(3) {
  transform: rotate(180deg);
}

.map__compass span:nth-child(4) {
  transform: rotate(270deg);
}

@media (max-width: 760px) {
  .map {
    min-height: 380px;
  }

  .pin__card {
    display: none;
  }

  .pin--active .pin__card {
    display: grid;
    position: absolute;
    top: 34px;
    left: 50%;
    transform: translateX(-50%);
  }
}
</style>

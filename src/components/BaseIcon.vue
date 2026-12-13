<script setup>
import { computed } from 'vue'

const props = defineProps({
  name: { type: String, required: true },
  size: { type: [Number, String], default: 18 },
  strokeWidth: { type: [Number, String], default: 1.6 },
  filled: { type: Boolean, default: false },
  label: { type: String, default: '' },
})

/**
 * 用“标签名 + 属性”描述每个图标，再通过动态组件渲染。
 * 这样无需引入图标库，也能保持统一的线性风格。
 */
const icons = {
  'arrow-right': [['path', { d: 'M4 12h16M13 5l7 7-7 7' }]],
  'arrow-left': [['path', { d: 'M20 12H4M11 5l-7 7 7 7' }]],
  'arrow-up-right': [['path', { d: 'M7 17 17 7M8 7h9v9' }]],
  'arrow-down': [['path', { d: 'M12 4v16M5 13l7 7 7-7' }]],
  'chevron-down': [['path', { d: 'm6 9 6 6 6-6' }]],
  'chevron-right': [['path', { d: 'm9 5 7 7-7 7' }]],
  'chevron-left': [['path', { d: 'm15 5-7 7 7 7' }]],
  search: [
    ['circle', { cx: 11, cy: 11, r: 7 }],
    ['path', { d: 'm20 20-4-4' }],
  ],
  close: [['path', { d: 'M18 6 6 18M6 6l12 12' }]],
  menu: [['path', { d: 'M4 7h16M4 12h16M4 17h16' }]],
  cart: [
    ['path', { d: 'M5.5 7h14l-1.4 8.5H7L5.5 7Z' }],
    ['path', { d: 'M5.5 7 4.5 4H2' }],
    ['circle', { cx: 9, cy: 20, r: 1.3 }],
    ['circle', { cx: 17, cy: 20, r: 1.3 }],
  ],
  plus: [['path', { d: 'M12 5v14M5 12h14' }]],
  minus: [['path', { d: 'M5 12h14' }]],
  check: [['path', { d: 'm4 12 5 5L20 6' }]],
  heart: [
    [
      'path',
      {
        d: 'M20.8 4.7a5.4 5.4 0 0 0-7.6 0L12 5.9l-1.2-1.2a5.4 5.4 0 0 0-7.6 7.6L12 21l8.8-8.7a5.4 5.4 0 0 0 0-7.6Z',
      },
    ],
  ],
  clock: [
    ['circle', { cx: 12, cy: 12, r: 9 }],
    ['path', { d: 'M12 7v5l3 2' }],
  ],
  pin: [
    ['path', { d: 'M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z' }],
    ['circle', { cx: 12, cy: 10, r: 2.5 }],
  ],
  phone: [
    [
      'path',
      {
        d: 'M6.5 3h3l1.5 4-2 1.5a14 14 0 0 0 6.5 6.5l1.5-2 4 1.5v3a2 2 0 0 1-2.2 2A17 17 0 0 1 4.5 5.2 2 2 0 0 1 6.5 3Z',
      },
    ],
  ],
  calendar: [
    ['rect', { x: 3, y: 5, width: 18, height: 16, rx: 2 }],
    ['path', { d: 'M16 3v4M8 3v4M3 11h18' }],
  ],
  user: [
    ['circle', { cx: 12, cy: 8, r: 4 }],
    ['path', { d: 'M4 21c0-4 3.6-7 8-7s8 3 8 7' }],
  ],
  trash: [
    ['path', { d: 'M3 6h18M8 6V4h8v2M19 6l-1 15H6L5 6' }],
    ['path', { d: 'M10 11v6M14 11v6' }],
  ],
  spark: [
    [
      'path',
      {
        d: 'M12 2.5 13.8 9l6.2 1.8-6.2 1.8L12 19l-1.8-6.4L4 10.8 10.2 9 12 2.5Z',
      },
    ],
  ],
  bean: [
    [
      'path',
      {
        d: 'M5 19c5.5 3 14-2.5 14-9.5C19 4.5 15 2.5 12 4.5c-5 3.2-2 8.3-5.2 11.2C6 16.5 5.2 17.7 5 19Z',
      },
    ],
    ['path', { d: 'M8.5 15.5c2-2.3 1.5-5 3.5-7' }],
  ],
  cup: [
    ['path', { d: 'M5 8h12v6a6 6 0 0 1-12 0V8Z' }],
    ['path', { d: 'M17 9h2a3 3 0 0 1 0 6h-2' }],
    ['path', { d: 'M8 3v2M12 3v2M16 3v2' }],
  ],
  leaf: [
    [
      'path',
      {
        d: 'M20.5 3.5C10 3.5 4 8.5 4 15.5c0 3 2 4.5 4 4.5 7 0 12.5-6 12.5-16.5Z',
      },
    ],
    ['path', { d: 'M4 20c3.5-5.5 8-10 14-13' }],
  ],
  sun: [
    ['circle', { cx: 12, cy: 12, r: 4 }],
    [
      'path',
      {
        d: 'M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4',
      },
    ],
  ],
  instagram: [
    ['rect', { x: 3, y: 3, width: 18, height: 18, rx: 5 }],
    ['circle', { cx: 12, cy: 12, r: 4 }],
    ['path', { d: 'M17.5 6.5h.01' }],
  ],
  mail: [
    ['rect', { x: 3, y: 5, width: 18, height: 14, rx: 2 }],
    ['path', { d: 'm3 7 9 6 9-6' }],
  ],
  filter: [['path', { d: 'M4 6h16M7 12h10M10 18h4' }]],
  star: [
    [
      'path',
      {
        d: 'm12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1 3-6Z',
      },
    ],
  ],
  quote: [
    [
      'path',
      {
        d: 'M9.5 11H5.5V7.5a4 4 0 0 1 4-4v7.5Zm9 0h-4V7.5a4 4 0 0 1 4-4v7.5Z',
      },
    ],
    ['path', { d: 'M5.5 11v2.5a3 3 0 0 0 3 3M14.5 11v2.5a3 3 0 0 0 3 3' }],
  ],
  info: [
    ['circle', { cx: 12, cy: 12, r: 9 }],
    ['path', { d: 'M12 11v5M12 8h.01' }],
  ],
  map: [
    ['path', { d: 'M9 18l-6 3V6l6-3 6 3 6-3v15l-6 3-6-3Z' }],
    ['path', { d: 'M9 3v15M15 6v15' }],
  ],
}

const icon = computed(() => icons[props.name] || icons.spark)
</script>

<template>
  <svg
    class="base-icon"
    :class="{ 'base-icon--filled': filled }"
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    :stroke-width="strokeWidth"
    stroke-linecap="round"
    stroke-linejoin="round"
    :aria-hidden="label ? undefined : 'true'"
    :role="label ? 'img' : undefined"
  >
    <title v-if="label">{{ label }}</title>
    <component :is="shape[0]" v-for="(shape, index) in icon" :key="index" v-bind="shape[1]" />
  </svg>
</template>

<style scoped>
.base-icon {
  flex: none;
  overflow: visible;
}

.base-icon--filled {
  fill: currentColor;
}
</style>

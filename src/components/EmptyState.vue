<script setup>
import BaseIcon from './BaseIcon.vue'

defineProps({
  icon: { type: String, default: 'cup' },
  title: { type: String, default: '这里还是空的' },
  description: { type: String, default: '' },
  actionText: { type: String, default: '' },
  light: { type: Boolean, default: false },
})

defineEmits(['action'])
</script>

<template>
  <div class="empty" :class="{ 'empty--light': light }">
    <span class="empty__icon">
      <BaseIcon :name="icon" :size="28" :stroke-width="1.2" />
    </span>
    <h3 class="empty__title display">{{ title }}</h3>
    <p v-if="description" class="empty__desc">{{ description }}</p>
    <button v-if="actionText" class="btn btn--outline btn--sm" type="button" @click="$emit('action')">
      {{ actionText }}
      <BaseIcon name="arrow-right" :size="14" />
    </button>
    <slot />
  </div>
</template>

<style scoped>
.empty {
  display: grid;
  justify-items: center;
  gap: 14px;
  padding: 64px 24px;
  border: 1px dashed var(--line-strong);
  border-radius: 4px;
  text-align: center;
}

.empty__icon {
  display: grid;
  place-items: center;
  width: 64px;
  height: 64px;
  margin-bottom: 4px;
  border: 1px solid var(--line);
  border-radius: 50%;
  color: var(--clay);
}

.empty__title {
  font-size: 26px;
}

.empty__desc {
  max-width: 360px;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.8;
}

.empty .btn {
  margin-top: 8px;
}

.empty--light {
  border-color: rgba(243, 238, 228, 0.22);
}

.empty--light .empty__icon {
  color: var(--gold);
  border-color: rgba(243, 238, 228, 0.2);
}

.empty--light .empty__desc {
  color: rgba(243, 238, 228, 0.56);
}
</style>

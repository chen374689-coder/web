<script setup>
import { computed } from 'vue'
import BaseIcon from './BaseIcon.vue'
import QuantityStepper from './QuantityStepper.vue'
import { formatPrice, optionLabel } from '@/utils/format'

const props = defineProps({
  item: { type: Object, required: true },
  compact: { type: Boolean, default: false },
})

defineEmits(['update-qty', 'remove', 'navigate'])

const optionsText = computed(() => optionLabel(props.item.options))
</script>

<template>
  <article class="line" :class="{ 'line--compact': compact }">
    <RouterLink to="/menu" class="line__media" :aria-label="`回到菜单查看 ${item.name}`" @click="$emit('navigate')">
      <img :src="item.image" :alt="item.name" />
    </RouterLink>

    <div class="line__body">
      <div class="line__head">
        <div>
          <h3 class="line__name">{{ item.name }}</h3>
          <p class="line__options">{{ optionsText || '标准出品' }}</p>
        </div>
        <button class="line__remove" type="button" aria-label="移除商品" @click="$emit('remove', item.id)">
          <BaseIcon name="close" :size="13" />
        </button>
      </div>

      <div class="line__foot">
        <QuantityStepper
          :model-value="item.qty"
          :max="20"
          @update:model-value="$emit('update-qty', item.id, $event)"
        />
        <div class="line__price">
          <span v-if="item.qty > 1">{{ formatPrice(item.unitPrice) }} × {{ item.qty }}</span>
          <strong>{{ formatPrice(item.unitPrice * item.qty) }}</strong>
        </div>
      </div>
    </div>
  </article>
</template>

<style scoped>
.line {
  display: grid;
  grid-template-columns: 112px 1fr;
  gap: 18px;
  padding: 18px 0;
  border-bottom: 1px solid var(--line);
}

.line__media {
  overflow: hidden;
  border-radius: 2px;
  background: var(--paper-deep);
}

.line__media img {
  width: 100%;
  height: 100%;
  min-height: 124px;
  transition: transform 0.5s var(--ease);
}

.line__media:hover img {
  transform: scale(1.04);
}

.line__body {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-width: 0;
}

.line__head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.line__name {
  font-family: var(--font-serif);
  font-size: 19px;
  line-height: 1.3;
}

.line__options {
  margin-top: 5px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.6;
}

.line__remove {
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  flex: none;
  border-radius: 50%;
  color: var(--muted);
  transition: color 0.2s ease, background 0.2s ease;
}

.line__remove:hover {
  color: var(--clay);
  background: rgba(179, 95, 56, 0.08);
}

.line__foot {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 10px;
  margin-top: 12px;
}

.line__price {
  display: grid;
  justify-items: end;
  gap: 1px;
}

.line__price span {
  color: var(--muted);
  font-size: 8px;
}

.line__price strong {
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 400;
}

.line--compact {
  grid-template-columns: 74px 1fr;
  gap: 13px;
  padding: 14px 0;
}

.line--compact .line__media img {
  min-height: 90px;
}

.line--compact .line__name {
  font-size: 16px;
}

.line--compact .line__options {
  font-size: 8px;
}

.line--compact .line__foot {
  margin-top: 8px;
}

.line--compact :deep(.stepper) {
  height: 32px;
}

.line--compact :deep(.stepper button) {
  width: 28px;
}

.line--compact .line__price strong {
  font-size: 15px;
}
</style>

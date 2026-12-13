<script setup>
import { computed } from 'vue'
import BaseIcon from './BaseIcon.vue'
import { formatPrice } from '@/utils/format'

const props = defineProps({
  product: { type: Object, required: true },
  index: { type: Number, default: 0 },
})

const emit = defineEmits(['open'])

const badgeClass = computed(() => (props.product.badge === '招牌' ? 'product-card__badge--solid' : ''))
</script>

<template>
  <article
    class="product-card"
    v-reveal="(index % 3) * 80"
    tabindex="0"
    role="button"
    :aria-label="`查看 ${product.name} 详情`"
    @click="emit('open', product)"
    @keydown.enter="emit('open', product)"
    @keydown.space.prevent="emit('open', product)"
  >
    <div class="product-card__media">
      <img :src="product.image" :alt="product.alt" loading="lazy" />
      <span v-if="product.badge" class="product-card__badge" :class="badgeClass">
        {{ product.badge }}
      </span>
      <div class="product-card__hover">
        <span>定制这一杯</span>
        <BaseIcon name="arrow-up-right" :size="14" />
      </div>
      <button class="product-card__add" type="button" :aria-label="`添加 ${product.name}`" @click.stop="emit('open', product)">
        <BaseIcon name="plus" :size="15" />
      </button>
    </div>

    <div class="product-card__body">
      <div class="product-card__top">
        <div>
          <p class="product-card__en">{{ product.en }}</p>
          <h3 class="product-card__name display">{{ product.name }}</h3>
        </div>
        <span class="product-card__price">{{ formatPrice(product.price) }}</span>
      </div>
      <p class="product-card__desc">{{ product.description }}</p>
      <div class="product-card__meta">
        <span v-for="note in product.flavor" :key="note">{{ note }}</span>
        <i></i>
        <span>{{ product.caffeine }}咖啡因</span>
      </div>
    </div>
  </article>
</template>

<style scoped>
.product-card {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: 1px solid var(--line);
  background: rgba(250, 247, 240, 0.5);
  cursor: pointer;
  transition:
    border-color 0.35s var(--ease),
    background 0.35s var(--ease),
    transform 0.45s var(--ease),
    box-shadow 0.45s var(--ease);
}

.product-card:hover,
.product-card:focus-visible {
  border-color: var(--line-strong);
  background: var(--paper-soft);
  transform: translateY(-5px);
  box-shadow: var(--shadow-soft);
}

.product-card__media {
  position: relative;
  aspect-ratio: 4 / 4.55;
  overflow: hidden;
  background: var(--paper-deep);
}

.product-card__media img {
  width: 100%;
  height: 100%;
  transition: transform 0.9s var(--ease), filter 0.9s var(--ease);
}

.product-card:hover .product-card__media img {
  transform: scale(1.045);
  filter: saturate(0.92);
}

.product-card__media::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.28), transparent 45%);
  opacity: 0;
  transition: opacity 0.4s ease;
}

.product-card:hover .product-card__media::after {
  opacity: 1;
}

.product-card__badge {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 2;
  padding: 6px 11px;
  border-radius: 999px;
  color: var(--paper-soft);
  background: rgba(21, 36, 27, 0.72);
  backdrop-filter: blur(6px);
  font-size: 9px;
  letter-spacing: 0.08em;
}

.product-card__badge--solid {
  color: var(--forest);
  background: var(--gold);
}

.product-card__add {
  position: absolute;
  right: 14px;
  bottom: 14px;
  z-index: 3;
  display: grid;
  place-items: center;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  color: var(--forest);
  background: var(--paper-soft);
  box-shadow: 0 8px 22px rgba(21, 36, 27, 0.2);
  transition:
    background 0.3s ease,
    color 0.3s ease,
    transform 0.3s var(--ease);
}

.product-card__add:hover {
  color: var(--paper-soft);
  background: var(--clay);
  transform: rotate(90deg);
}

.product-card__hover {
  position: absolute;
  bottom: 23px;
  left: 18px;
  z-index: 2;
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--paper);
  font-size: 10px;
  letter-spacing: 0.09em;
  opacity: 0;
  transform: translateY(8px);
  transition:
    opacity 0.35s ease,
    transform 0.35s var(--ease);
}

.product-card:hover .product-card__hover {
  opacity: 1;
  transform: translateY(0);
}

.product-card__body {
  display: flex;
  flex: 1;
  flex-direction: column;
  padding: 19px 19px 17px;
}

.product-card__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.product-card__en {
  margin-bottom: 4px;
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.12em;
}

.product-card__name {
  font-size: clamp(21px, 1.8vw, 27px);
  line-height: 1.2;
}

.product-card__price {
  flex: none;
  padding-top: 10px;
  font-family: var(--font-display);
  font-size: 16px;
  letter-spacing: 0.02em;
}

.product-card__desc {
  display: -webkit-box;
  margin-top: 12px;
  overflow: hidden;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.75;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.product-card__meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 10px;
  margin-top: auto;
  padding-top: 15px;
  color: var(--ink-soft);
  font-size: 9px;
  letter-spacing: 0.03em;
}

.product-card__meta i {
  width: 2px;
  height: 2px;
  border-radius: 50%;
  background: var(--clay);
}

@media (max-width: 720px) {
  .product-card__media {
    aspect-ratio: 1 / 1.05;
  }
}
</style>

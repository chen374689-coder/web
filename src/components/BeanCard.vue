<script setup>
import BaseIcon from './BaseIcon.vue'
import { formatPrice } from '@/utils/format'

defineProps({
  bean: { type: Object, required: true },
  index: { type: Number, default: 0 },
  saved: { type: Boolean, default: false },
})

defineEmits(['favorite', 'ask-ai'])
</script>

<template>
  <article class="bean-card" v-reveal="(index % 3) * 70">
    <div class="bean-card__media">
      <RouterLink :to="`/beans/${bean.id}`" :aria-label="`查看 ${bean.name} 详情`">
        <img :src="bean.image" :alt="`${bean.name} 咖啡豆`" loading="lazy" />
      </RouterLink>
      <span class="bean-card__score">
        <small>SCA</small>
        {{ bean.score }}
      </span>
      <button
        class="bean-card__save"
        :class="{ 'bean-card__save--active': saved }"
        type="button"
        :aria-label="saved ? '取消收藏' : '收藏豆子'"
        @click="$emit('favorite', bean.id)"
      >
        <BaseIcon name="heart" :size="16" :filled="saved" />
      </button>
    </div>

    <div class="bean-card__body">
      <div class="bean-card__meta">
        <span>{{ bean.country }}</span>
        <span>{{ bean.process }}</span>
        <span>{{ bean.roast }}</span>
      </div>
      <div class="bean-card__title-row">
        <div>
          <p class="bean-card__en">{{ bean.en }}</p>
          <h3 class="bean-card__name display">
            <RouterLink :to="`/beans/${bean.id}`">{{ bean.name }}</RouterLink>
          </h3>
        </div>
        <span class="bean-card__price">{{ formatPrice(bean.price) }}<small>/{{ bean.weight }}</small></span>
      </div>
      <div class="bean-card__notes">
        <span v-for="note in bean.notes" :key="note">{{ note }}</span>
      </div>
      <div class="bean-card__foot">
        <RouterLink :to="`/beans/${bean.id}`" class="bean-card__link">
          查看风味档案
          <BaseIcon name="arrow-up-right" :size="13" />
        </RouterLink>
        <button
          type="button"
          class="bean-card__ai"
          :aria-label="`向 AI 提问 ${bean.name}`"
          @click="$emit('ask-ai', bean.id)"
        >
          <BaseIcon name="spark" :size="12" />
          AI 讲解
        </button>
      </div>
    </div>
  </article>
</template>

<style scoped>
.bean-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: 1px solid var(--line);
  background: rgba(250, 247, 240, 0.45);
  transition:
    background 0.35s ease,
    border-color 0.35s ease,
    transform 0.4s var(--ease);
}

.bean-card:hover {
  border-color: var(--line-strong);
  background: var(--paper-soft);
  transform: translateY(-4px);
}

.bean-card__media {
  position: relative;
  aspect-ratio: 1 / 0.94;
  overflow: hidden;
  background: var(--paper-deep);
}

.bean-card__media img {
  width: 100%;
  height: 100%;
  transition: transform 0.9s var(--ease);
}

.bean-card:hover .bean-card__media img {
  transform: scale(1.04);
}

.bean-card__score {
  position: absolute;
  right: 12px;
  bottom: 12px;
  display: grid;
  justify-items: center;
  width: 47px;
  height: 47px;
  padding-top: 5px;
  border: 1px solid rgba(243, 238, 228, 0.5);
  border-radius: 50%;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.52);
  backdrop-filter: blur(5px);
  font-family: var(--font-display);
  font-size: 16px;
  line-height: 1.1;
}

.bean-card__score small {
  font-family: var(--font-sans);
  font-size: 6px;
  letter-spacing: 0.1em;
  opacity: 0.7;
}

.bean-card__save {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 2;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border: 1px solid rgba(243, 238, 228, 0.35);
  border-radius: 50%;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.36);
  backdrop-filter: blur(6px);
  transition:
    color 0.25s ease,
    background 0.25s ease,
    transform 0.25s var(--ease);
}

.bean-card__save:hover {
  color: var(--clay);
  background: var(--paper-soft);
  transform: scale(1.06);
}

.bean-card__save--active {
  color: var(--clay);
  background: var(--paper-soft);
}

.bean-card__body {
  display: flex;
  flex-direction: column;
  flex: 1;
  padding: 17px 18px 18px;
}

.bean-card__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 13px;
  color: var(--muted);
  font-size: 8px;
  letter-spacing: 0.04em;
}

.bean-card__meta span {
  position: relative;
}

.bean-card__meta span + span::before {
  content: "·";
  position: absolute;
  left: -8px;
  color: var(--clay);
}

.bean-card__title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  margin-top: 12px;
}

.bean-card__en {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.1em;
}

.bean-card__name {
  margin-top: 2px;
  font-size: 27px;
  line-height: 1.2;
}

.bean-card__name a:hover {
  color: var(--clay);
}

.bean-card__price {
  flex: none;
  padding-top: 10px;
  font-family: var(--font-display);
  font-size: 15px;
}

.bean-card__price small {
  color: var(--muted);
  font-family: var(--font-sans);
  font-size: 7px;
}

.bean-card__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 15px;
}

.bean-card__notes span {
  padding: 3px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 8px;
}

.bean-card__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: auto;
  padding-top: 17px;
}

.bean-card__link {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--ink-soft);
  font-size: 9px;
  letter-spacing: 0.06em;
  transition: gap 0.25s ease, color 0.25s ease;
}

.bean-card__link:hover {
  gap: 11px;
  color: var(--clay);
}

.bean-card__ai {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  color: var(--clay);
  font-size: 9px;
  letter-spacing: 0.04em;
  transition:
    color 0.2s ease,
    background 0.2s ease,
    border-color 0.2s ease;
}

.bean-card__ai:hover {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}
</style>

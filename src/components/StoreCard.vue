<script setup>
import BaseIcon from './BaseIcon.vue'

defineProps({
  store: { type: Object, required: true },
  active: { type: Boolean, default: false },
  open: { type: Boolean, default: true },
  index: { type: Number, default: 0 },
})

defineEmits(['select'])
</script>

<template>
  <article
    class="store-card"
    :class="{ 'store-card--active': active }"
    v-reveal="index * 70"
    tabindex="0"
    @click="$emit('select', store.id)"
    @keydown.enter="$emit('select', store.id)"
  >
    <div class="store-card__media">
      <img :src="store.image" :alt="`${store.name}店内环境`" loading="lazy" />
      <span class="store-card__city">{{ store.city }}</span>
      <span class="store-card__status" :class="{ 'is-closed': !open }">
        <i></i>
        {{ open ? '营业中' : '已打烊' }}
      </span>
    </div>

    <div class="store-card__body">
      <div class="store-card__head">
        <div>
          <p class="store-card__en">{{ store.en }}</p>
          <h3 class="store-card__name display">{{ store.name }}</h3>
        </div>
        <BaseIcon name="arrow-up-right" :size="17" class="store-card__arrow" />
      </div>

      <p class="store-card__note">{{ store.note }}</p>

      <ul class="store-card__info">
        <li>
          <BaseIcon name="pin" :size="12" />
          {{ store.address }}
        </li>
        <li>
          <BaseIcon name="clock" :size="12" />
          每日 {{ store.hours }}
        </li>
        <li>
          <BaseIcon name="phone" :size="12" />
          {{ store.phone }}
        </li>
      </ul>

      <div class="store-card__tags">
        <span v-for="tag in store.tags" :key="tag">{{ tag }}</span>
      </div>
    </div>
  </article>
</template>

<style scoped>
.store-card {
  overflow: hidden;
  border: 1px solid var(--line);
  background: var(--paper-soft);
  cursor: pointer;
  transition:
    border-color 0.3s ease,
    transform 0.4s var(--ease),
    box-shadow 0.4s var(--ease);
}

.store-card:hover,
.store-card--active {
  border-color: var(--forest);
  transform: translateY(-4px);
  box-shadow: var(--shadow-soft);
}

.store-card__media {
  position: relative;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: var(--paper-deep);
}

.store-card__media img {
  width: 100%;
  height: 100%;
  transition: transform 0.8s var(--ease);
}

.store-card:hover .store-card__media img {
  transform: scale(1.04);
}

.store-card__media::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.4), transparent 45%);
}

.store-card__city {
  position: absolute;
  top: 13px;
  left: 13px;
  z-index: 1;
  padding: 4px 9px;
  border: 1px solid rgba(243, 238, 228, 0.4);
  border-radius: 999px;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.3);
  backdrop-filter: blur(4px);
  font-family: var(--font-serif);
  font-size: 9px;
}

.store-card__status {
  position: absolute;
  right: 13px;
  bottom: 13px;
  z-index: 1;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--paper);
  font-size: 8px;
  letter-spacing: 0.06em;
}

.store-card__status i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #a9c98f;
  box-shadow: 0 0 0 3px rgba(169, 201, 143, 0.2);
}

.store-card__status.is-closed i {
  background: var(--clay-soft);
  box-shadow: 0 0 0 3px rgba(201, 134, 97, 0.2);
}

.store-card__body {
  padding: 19px;
}

.store-card__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.store-card__en {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.12em;
}

.store-card__name {
  margin-top: 3px;
  font-size: 26px;
}

.store-card__arrow {
  margin-top: 9px;
  color: var(--muted);
  transition: transform 0.3s var(--ease), color 0.3s ease;
}

.store-card:hover .store-card__arrow {
  color: var(--clay);
  transform: translate(3px, -3px);
}

.store-card__note {
  margin-top: 10px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.75;
}

.store-card__info {
  display: grid;
  gap: 7px;
  margin-top: 15px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
}

.store-card__info li {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  color: var(--ink-soft);
  font-size: 9px;
  line-height: 1.6;
}

.store-card__info svg {
  margin-top: 2px;
  flex: none;
  color: var(--clay);
}

.store-card__tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 13px;
}

.store-card__tags span {
  padding: 3px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 8px;
}
</style>

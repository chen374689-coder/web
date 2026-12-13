<script setup>
import { storeToRefs } from 'pinia'
import { useUiStore } from '@/stores/ui'
import BaseIcon from './BaseIcon.vue'

const ui = useUiStore()
const { toasts } = storeToRefs(ui)
</script>

<template>
  <Teleport to="body">
    <div class="toasts" aria-live="polite" aria-atomic="true">
      <TransitionGroup name="toast">
        <div
          v-for="toast in toasts"
          :key="toast.id"
          class="toast"
          :class="`toast--${toast.type}`"
        >
          <span class="toast__icon">
            <BaseIcon :name="toast.type === 'error' ? 'info' : 'check'" :size="13" />
          </span>
          <span class="toast__text">{{ toast.message }}</span>
          <button class="toast__close" type="button" aria-label="关闭提示" @click="ui.dismiss(toast.id)">
            <BaseIcon name="close" :size="12" />
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.toasts {
  position: fixed;
  top: calc(var(--header-h) + 14px);
  right: 24px;
  z-index: 120;
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: min(360px, calc(100vw - 32px));
  pointer-events: none;
}

.toast {
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 54px;
  padding: 10px 12px 10px 16px;
  border: 1px solid rgba(243, 238, 228, 0.14);
  border-radius: 3px;
  color: var(--paper-soft);
  background: var(--forest-deep);
  box-shadow: 0 18px 40px rgba(21, 36, 27, 0.22);
  pointer-events: auto;
}

.toast--error {
  background: #6b2d22;
}

.toast__icon {
  display: grid;
  place-items: center;
  width: 22px;
  height: 22px;
  flex: none;
  border-radius: 50%;
  color: var(--forest);
  background: var(--gold);
}

.toast--error .toast__icon {
  background: var(--paper);
}

.toast__text {
  flex: 1;
  font-size: 12px;
  line-height: 1.55;
}

.toast__close {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  flex: none;
  color: rgba(243, 238, 228, 0.55);
}

.toast__close:hover {
  color: var(--paper);
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.35s var(--ease),
    transform 0.35s var(--ease);
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(-18px);
}

.toast-move {
  transition: transform 0.35s var(--ease);
}

@media (max-width: 720px) {
  .toasts {
    top: calc(var(--header-h) + 10px);
    right: 16px;
  }
}
</style>

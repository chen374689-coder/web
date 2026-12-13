<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import BaseIcon from './BaseIcon.vue'
import { useScrollLock } from '@/composables/useLocalStorage'

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: '' },
  size: { type: String, default: 'normal' },
  closeOnBackdrop: { type: Boolean, default: true },
})

const emit = defineEmits(['close'])
const panel = ref(null)
let previousFocus = null
const openRef = computed(() => props.open)
useScrollLock(openRef)

function close() {
  emit('close')
}

function onKeydown(event) {
  if (!props.open) return
  if (event.key === 'Escape') {
    close()
    return
  }

  // 简易焦点陷阱：Tab 在弹窗内部循环。
  if (event.key !== 'Tab' || !panel.value) return
  const focusables = panel.value.querySelectorAll(
    'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])',
  )
  if (!focusables.length) return
  const first = focusables[0]
  const last = focusables[focusables.length - 1]
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault()
    last.focus()
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault()
    first.focus()
  }
}

watch(
  () => props.open,
  async (open) => {
    if (open) {
      previousFocus = document.activeElement
      await nextTick()
      panel.value?.querySelector('[data-autofocus]')?.focus()
    } else {
      previousFocus?.focus?.()
    }
  },
)

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="open" class="modal" @click.self="closeOnBackdrop && close()">
        <div
          ref="panel"
          class="modal__panel"
          :class="`modal__panel--${size}`"
          role="dialog"
          aria-modal="true"
          :aria-label="title || undefined"
        >
          <button class="modal__close" type="button" aria-label="关闭弹窗" @click="close">
            <BaseIcon name="close" :size="18" />
          </button>
          <slot />
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal {
  position: fixed;
  inset: 0;
  z-index: 100;
  display: grid;
  place-items: center;
  padding: 24px;
  background: rgba(21, 36, 27, 0.55);
  backdrop-filter: blur(8px);
}

.modal__panel {
  position: relative;
  width: min(100%, 720px);
  max-height: min(90vh, 900px);
  overflow-y: auto;
  border: 1px solid rgba(255, 253, 248, 0.3);
  border-radius: 4px;
  background: var(--paper-soft);
  box-shadow: 0 40px 100px rgba(10, 18, 13, 0.35);
  scrollbar-width: thin;
}

.modal__panel--wide {
  width: min(100%, 980px);
}

.modal__panel--small {
  width: min(100%, 480px);
}

.modal__close {
  position: sticky;
  top: 14px;
  z-index: 5;
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  margin: 14px 14px -52px auto;
  border: 1px solid rgba(243, 238, 228, 0.28);
  border-radius: 50%;
  color: var(--paper);
  background: rgba(21, 36, 27, 0.5);
  backdrop-filter: blur(6px);
  transition: background 0.25s ease, transform 0.25s ease;
}

.modal__close:hover {
  background: var(--forest);
  transform: rotate(90deg);
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.3s var(--ease);
}

.modal-enter-active .modal__panel,
.modal-leave-active .modal__panel {
  transition:
    transform 0.4s var(--ease),
    opacity 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-from .modal__panel,
.modal-leave-to .modal__panel {
  opacity: 0;
  transform: translateY(24px) scale(0.98);
}

@media (max-width: 720px) {
  .modal {
    padding: 0;
    place-items: end center;
  }

  .modal__panel {
    max-height: 94vh;
    border-radius: 12px 12px 0 0;
    border-bottom: 0;
  }
}
</style>

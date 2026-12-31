<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { storeToRefs } from 'pinia'
import BrandLogo from './BrandLogo.vue'
import BaseIcon from './BaseIcon.vue'
import { useCartStore } from '@/stores/cart'
import { useUiStore } from '@/stores/ui'
import { useScrollLock } from '@/composables/useLocalStorage'

const route = useRoute()
const cart = useCartStore()
const ui = useUiStore()
const { count } = storeToRefs(cart)

const navItems = [
  { to: '/', label: '首页', en: 'HOME', index: '01' },
  { to: '/menu', label: '菜单', en: 'MENU', index: '02' },
  { to: '/beans', label: '豆子', en: 'BEANS', index: '03' },
  { to: '/stores', label: '门店', en: 'STORES', index: '04' },
  { to: '/insights', label: '洞察', en: 'INSIGHTS', index: '05' },
  { to: '/about', label: '关于', en: 'ABOUT', index: '06' },
]

const mobileOpen = ref(false)
const scrolled = ref(false)
const cartBump = ref(false)
useScrollLock(mobileOpen)

function isActive(path) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

function onScroll() {
  scrolled.value = window.scrollY > 24
}

function onKeydown(event) {
  if (event.key === 'Escape') mobileOpen.value = false
}

function openCart() {
  mobileOpen.value = false
  ui.openCart()
}

watch(
  () => route.fullPath,
  () => {
    mobileOpen.value = false
  },
)

watch(count, (value, oldValue) => {
  if (value > oldValue) {
    cartBump.value = true
    window.setTimeout(() => (cartBump.value = false), 500)
  }
})

onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
  window.removeEventListener('keydown', onKeydown)
})
</script>

<template>
  <header class="header" :class="{ 'header--scrolled': scrolled, 'header--open': mobileOpen }">
    <div class="container header__inner">
      <BrandLogo />

      <nav class="nav" aria-label="主导航">
        <RouterLink
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav__item"
          :class="{ 'nav__item--active': isActive(item.to) }"
        >
          <span class="nav__label">{{ item.label }}</span>
          <span class="nav__en">{{ item.en }}</span>
        </RouterLink>
      </nav>

      <div class="header__actions">
        <RouterLink to="/menu" class="header__search" aria-label="搜索菜单">
          <BaseIcon name="search" :size="17" />
        </RouterLink>

        <button class="cart-btn" type="button" aria-label="打开购物车" @click="openCart">
          <BaseIcon name="cart" :size="18" />
          <span class="cart-btn__label">购物车</span>
          <Transition name="badge">
            <span v-if="count" class="cart-btn__badge" :class="{ 'is-bump': cartBump }">{{ count }}</span>
          </Transition>
        </button>

        <RouterLink to="/menu" class="btn btn--sm header__order">
          即刻点单
          <BaseIcon name="arrow-up-right" :size="13" />
        </RouterLink>

        <button
          class="menu-toggle"
          type="button"
          :aria-expanded="mobileOpen"
          aria-label="打开菜单"
          @click="mobileOpen = !mobileOpen"
        >
          <span></span>
          <span></span>
        </button>
      </div>
    </div>

    <Transition name="mobile">
      <div v-if="mobileOpen" class="mobile-nav">
        <div class="mobile-nav__head container">
          <span class="eyebrow eyebrow--plain">SAN WILD COFFEE</span>
          <button class="icon-btn" type="button" aria-label="关闭菜单" @click="mobileOpen = false">
            <BaseIcon name="close" :size="17" />
          </button>
        </div>

        <nav class="mobile-nav__list container" aria-label="移动端导航">
          <RouterLink
            v-for="(item, index) in navItems"
            :key="item.to"
            :to="item.to"
            class="mobile-nav__item"
            :style="{ transitionDelay: `${index * 55 + 80}ms` }"
          >
            <span class="mobile-nav__index">{{ item.index }}</span>
            <span class="mobile-nav__label display">{{ item.label }}</span>
            <span class="mobile-nav__en">{{ item.en }}</span>
            <BaseIcon name="arrow-up-right" :size="18" />
          </RouterLink>
        </nav>

        <div class="mobile-nav__foot container">
          <p>把山野的风，装进一杯咖啡。</p>
          <div class="mobile-nav__meta">
            <a href="tel:057188881024">0571-8888 1024</a>
            <span>杭州 · 上海 · 成都</span>
          </div>
        </div>
      </div>
    </Transition>
  </header>
</template>

<style scoped>
.header {
  position: fixed;
  background: var(--paper);
  border-bottom: 1px solid var(--line);
  inset: 0 0 auto;
  z-index: 80;
  border-bottom: 1px solid transparent;
  transition:
    background 0.4s var(--ease),
    border-color 0.4s var(--ease),
    backdrop-filter 0.4s var(--ease);
}

.header--scrolled {
  border-color: var(--line);
  background: color-mix(in srgb, var(--paper) 94%, transparent);
  backdrop-filter: blur(16px);
}

.header--open {
  background: var(--paper);
}

.header__inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  height: var(--header-h);
}

.nav {
  display: flex;
  align-items: center;
  gap: 30px;
  margin-left: auto;
  margin-right: 10px;
}

.nav__item {
  position: relative;
  display: grid;
  gap: 1px;
  padding: 8px 0;
  text-align: center;
}

.nav__label {
  font-family: var(--font-serif);
  font-size: 14px;
  letter-spacing: 0.06em;
}

.nav__en {
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.14em;
  transition: color 0.3s ease;
}

.nav__item::after {
  content: "";
  position: absolute;
  right: 0;
  bottom: 2px;
  left: 0;
  height: 1px;
  background: var(--clay);
  transform: scaleX(0);
  transform-origin: right;
  transition: transform 0.35s var(--ease);
}

.nav__item:hover::after,
.nav__item--active::after {
  transform: scaleX(1);
  transform-origin: left;
}

.nav__item--active .nav__label {
  color: var(--clay);
}

.nav__item--active .nav__en {
  color: var(--clay);
}

.header__actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header__search {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  transition: background 0.3s ease;
}

.header__search:hover {
  background: rgba(28, 36, 29, 0.06);
}

.cart-btn {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 38px;
  padding: 0 6px;
  font-size: 11px;
  letter-spacing: 0.05em;
}

.cart-btn__label {
  display: none;
}

.cart-btn__badge {
  display: grid;
  place-items: center;
  min-width: 17px;
  height: 17px;
  padding: 0 4px;
  border-radius: 999px;
  color: var(--paper-soft);
  background: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
  line-height: 1;
}

.cart-btn__badge.is-bump {
  animation: bump 0.45s var(--ease);
}

@keyframes bump {
  50% {
    transform: scale(1.35);
  }
}

.badge-enter-active,
.badge-leave-active {
  transition:
    opacity 0.2s ease,
    transform 0.2s ease;
}

.badge-enter-from,
.badge-leave-to {
  opacity: 0;
  transform: scale(0.5);
}

.menu-toggle {
  display: none;
  width: 38px;
  height: 38px;
  padding: 12px 9px;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
}

.menu-toggle span {
  display: block;
  width: 20px;
  height: 1px;
  background: var(--ink);
  transition: transform 0.35s var(--ease);
}

.header--open .menu-toggle span:first-child {
  transform: translateY(3.5px) rotate(45deg);
}

.header--open .menu-toggle span:last-child {
  transform: translateY(-3.5px) rotate(-45deg);
}

.mobile-nav {
  position: fixed;
  inset: var(--header-h) 0 0;
  z-index: 79;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  background: var(--paper);
}

.mobile-nav__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 22px;
}

.mobile-nav__list {
  display: grid;
  margin-top: 14px;
}

.mobile-nav__item {
  display: grid;
  grid-template-columns: 26px 1fr auto 22px;
  align-items: center;
  gap: 12px;
  padding: 17px 0;
  border-bottom: 1px solid var(--line);
  opacity: 0;
  transform: translateY(16px);
  transition:
    opacity 0.45s var(--ease),
    transform 0.45s var(--ease);
}

.header--open .mobile-nav__item {
  opacity: 1;
  transform: translateY(0);
}

.mobile-nav__index {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.1em;
}

.mobile-nav__label {
  font-size: 38px;
  line-height: 1;
}

.mobile-nav__en {
  color: var(--muted);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.12em;
}

.mobile-nav__foot {
  margin-top: auto;
  padding-top: 32px;
  padding-bottom: 32px;
}

.mobile-nav__foot p {
  font-family: var(--font-serif);
  font-size: 15px;
}

.mobile-nav__meta {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  margin-top: 12px;
  color: var(--muted);
  font-size: 10px;
  letter-spacing: 0.04em;
}

.mobile-enter-active,
.mobile-leave-active {
  transition: opacity 0.35s var(--ease);
}

.mobile-enter-active .mobile-nav__item,
.mobile-leave-active .mobile-nav__item {
  transition: none;
}

.mobile-enter-from,
.mobile-leave-to {
  opacity: 0;
}

@media (min-width: 1101px) {
  .cart-btn__label {
    display: inline;
  }
}

@media (max-width: 1100px) {
  .nav {
    display: none;
  }

  .menu-toggle {
    display: flex;
  }

  .header__search {
    display: none;
  }

  .header__order {
    display: none;
  }

  .header__inner {
    gap: 16px;
  }
}

@media (max-width: 720px) {
  .mobile-nav__label {
    font-size: 32px;
  }

  .mobile-nav__meta {
    flex-direction: column;
    gap: 6px;
  }
}
</style>

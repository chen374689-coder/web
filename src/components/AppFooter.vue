<script setup>
import { inject, ref } from 'vue'
import BrandLogo from './BrandLogo.vue'
import BaseIcon from './BaseIcon.vue'
import { useUiStore } from '@/stores/ui'

const brand = inject('brand')
const ui = useUiStore()
const email = ref('')
const year = new Date().getFullYear()

function subscribe() {
  const value = email.value.trim()
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
    ui.notify('请填写一个有效的邮箱地址', 'error')
    return
  }
  ui.notify('订阅成功，下一封山野来信很快就到')
  email.value = ''
}

const footerLinks = [
  { to: '/menu', label: '今日菜单' },
  { to: '/beans', label: '咖啡豆档案' },
  { to: '/stores', label: '门店与预约' },
  { to: '/about', label: '关于山野' },
]

const socials = [
  { label: 'Instagram', icon: 'instagram', href: 'https://instagram.com' },
  { label: '邮件', icon: 'mail', href: 'mailto:hello@sanwild.coffee' },
]
</script>

<template>
  <footer class="footer">
    <div class="container footer__top">
      <div class="footer__brand">
        <BrandLogo light />
        <p class="footer__slogan display">{{ brand.slogan }}</p>
        <div class="footer__socials">
          <a
            v-for="social in socials"
            :key="social.label"
            :href="social.href"
            class="icon-btn footer__social"
            :aria-label="social.label"
            target="_blank"
            rel="noreferrer"
          >
            <BaseIcon :name="social.icon" :size="16" />
          </a>
        </div>
      </div>

      <div class="footer__nav">
        <div class="footer__col">
          <span class="footer__caption">EXPLORE / 逛逛</span>
          <RouterLink v-for="link in footerLinks" :key="link.to" :to="link.to" class="footer__link">
            {{ link.label }}
            <BaseIcon name="arrow-up-right" :size="12" />
          </RouterLink>
        </div>

        <div class="footer__col">
          <span class="footer__caption">VISIT / 到店</span>
          <p>杭州 · 天目里 1F</p>
          <p>上海 · 武康路 376 号</p>
          <p>成都 · 玉林西路 18 号</p>
          <a href="tel:057188881024" class="footer__phone">0571-8888 1024</a>
        </div>

        <div class="footer__col footer__subscribe">
          <span class="footer__caption">LETTER / 山野来信</span>
          <p>每月一封，关于豆子、季节和店里发生的小事。</p>
          <form class="footer__form" @submit.prevent="subscribe">
            <label class="sr-only" for="footer-email">邮箱地址</label>
            <input
              id="footer-email"
              v-model.trim="email"
              class="footer__input"
              type="email"
              placeholder="your@email.com"
              autocomplete="email"
            />
            <button type="submit" aria-label="订阅">
              <BaseIcon name="arrow-right" :size="15" />
            </button>
          </form>
        </div>
      </div>
    </div>

    <div class="footer__marquee" aria-hidden="true">
      <div class="footer__marquee-track">
        <span>SAN WILD COFFEE</span>
        <i>✳</i>
        <span>顺时而饮</span>
        <i>✳</i>
        <span>SLOW DOWN</span>
        <i>✳</i>
        <span>SAN WILD COFFEE</span>
        <i>✳</i>
        <span>顺时而饮</span>
        <i>✳</i>
        <span>SLOW DOWN</span>
        <i>✳</i>
      </div>
    </div>

    <div class="container footer__bottom">
      <p>© {{ year }} {{ brand.name }} {{ brand.en }}. 保留所有权利。</p>
      <p class="footer__tech">Vue 3 · Vite · Pinia · Vue Router</p>
      <p>本站为课程练习作品，图片来自 Unsplash。</p>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  position: relative;
  overflow: hidden;
  color: var(--paper);
  background: var(--forest-deep);
}

.footer__top {
  display: grid;
  grid-template-columns: 1.05fr 1.4fr;
  gap: 70px;
  padding-top: 78px;
  padding-bottom: 66px;
}

.footer__brand {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.footer__slogan {
  max-width: 320px;
  margin-top: 26px;
  font-size: clamp(26px, 2.8vw, 40px);
  line-height: 1.45;
}

.footer__socials {
  display: flex;
  gap: 9px;
  margin-top: auto;
  padding-top: 34px;
}

.footer__social {
  color: var(--paper);
  border-color: rgba(243, 238, 228, 0.24);
}

.footer__social:hover {
  color: var(--forest);
  background: var(--paper);
  border-color: var(--paper);
}

.footer__nav {
  display: grid;
  grid-template-columns: 0.8fr 0.9fr 1.3fr;
  gap: 36px;
}

.footer__col {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 9px;
  font-size: 12px;
  color: rgba(243, 238, 228, 0.65);
}

.footer__caption {
  margin-bottom: 11px;
  color: rgba(243, 238, 228, 0.36);
  font-size: 8px;
  font-weight: 600;
  letter-spacing: 0.18em;
}

.footer__link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  transition: color 0.25s ease, gap 0.25s ease;
}

.footer__link:hover {
  gap: 10px;
  color: var(--gold);
}

.footer__phone {
  margin-top: 8px;
  color: var(--paper);
  font-family: var(--font-display);
  font-size: 15px;
  letter-spacing: 0.04em;
}

.footer__subscribe p {
  max-width: 250px;
  line-height: 1.8;
}

.footer__form {
  display: flex;
  width: 100%;
  margin-top: 8px;
  border-bottom: 1px solid rgba(243, 238, 228, 0.3);
}

.footer__input {
  flex: 1;
  min-width: 0;
  height: 42px;
  border: 0;
  outline: 0;
  color: var(--paper);
  background: transparent;
  font-size: 12px;
}

.footer__input::placeholder {
  color: rgba(243, 238, 228, 0.3);
}

.footer__form button {
  display: grid;
  place-items: center;
  width: 40px;
  color: var(--gold);
  transition: transform 0.25s ease;
}

.footer__form button:hover {
  transform: translateX(4px);
}

.footer__marquee {
  overflow: hidden;
  border-top: 1px solid rgba(243, 238, 228, 0.12);
  border-bottom: 1px solid rgba(243, 238, 228, 0.12);
}

.footer__marquee-track {
  display: flex;
  align-items: center;
  gap: 34px;
  width: max-content;
  padding: 16px 0;
  color: rgba(243, 238, 228, 0.32);
  font-family: var(--font-display);
  font-size: clamp(22px, 3vw, 42px);
  letter-spacing: 0.04em;
  white-space: nowrap;
  animation: marquee 28s linear infinite;
}

.footer__marquee-track i {
  color: var(--clay-soft);
  font-size: 8px;
  font-style: normal;
}

.footer__bottom {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 30px;
  padding-top: 25px;
  padding-bottom: 30px;
  color: rgba(243, 238, 228, 0.3);
  font-size: 9px;
  letter-spacing: 0.04em;
}

.footer__tech {
  color: rgba(243, 238, 228, 0.42);
  letter-spacing: 0.08em;
}

@media (max-width: 980px) {
  .footer__top {
    grid-template-columns: 1fr;
    gap: 48px;
    padding-top: 58px;
  }

  .footer__slogan {
    margin-top: 18px;
  }

  .footer__socials {
    padding-top: 24px;
  }
}

@media (max-width: 720px) {
  .footer__nav {
    grid-template-columns: 1fr 1fr;
    gap: 36px 24px;
  }

  .footer__subscribe {
    grid-column: 1 / -1;
  }

  .footer__bottom {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>

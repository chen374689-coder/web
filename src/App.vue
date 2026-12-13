<script setup>
import { RouterView } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import AppFooter from '@/components/AppFooter.vue'
import CartDrawer from '@/components/CartDrawer.vue'
import ToastStack from '@/components/ToastStack.vue'
import ScrollProgress from '@/components/ScrollProgress.vue'
</script>

<template>
  <a class="skip-link" href="#main">跳到主要内容</a>
  <AppHeader />

  <main id="main" class="main">
    <RouterView v-slot="{ Component, route }">
      <Transition name="page" mode="out-in">
        <KeepAlive :include="['MenuView']">
          <component :is="Component" :key="route.name === 'bean-detail' ? route.fullPath : route.name" />
        </KeepAlive>
      </Transition>
    </RouterView>
  </main>

  <AppFooter />
  <CartDrawer />
  <ToastStack />
  <ScrollProgress />
</template>

<style scoped>
.main {
  min-height: 70vh;
}

.skip-link {
  position: fixed;
  top: 10px;
  left: 10px;
  z-index: 200;
  padding: 10px 16px;
  border-radius: 2px;
  color: var(--paper);
  background: var(--forest);
  font-size: 12px;
  transform: translateY(-150%);
  transition: transform 0.25s ease;
}

.skip-link:focus {
  transform: translateY(0);
}
</style>

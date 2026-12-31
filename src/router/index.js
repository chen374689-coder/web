import { createRouter, createWebHistory } from 'vue-router'
import { trackEvent } from '@/utils/tracker'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '把山野的风，装进一杯咖啡' },
  },
  {
    path: '/menu',
    name: 'menu',
    component: () => import('@/views/MenuView.vue'),
    meta: { title: '今日菜单' },
  },
  {
    path: '/beans',
    name: 'beans',
    component: () => import('@/views/BeansView.vue'),
    meta: { title: '咖啡豆档案' },
  },
  {
    path: '/beans/:id',
    name: 'bean-detail',
    component: () => import('@/views/BeanDetailView.vue'),
    meta: { title: '豆子档案' },
    props: true,
  },
  {
    path: '/stores',
    name: 'stores',
    component: () => import('@/views/StoresView.vue'),
    meta: { title: '门店与预约' },
  },
  {
    path: '/cart',
    name: 'cart',
    component: () => import('@/views/CartView.vue'),
    meta: { title: '购物车与取餐' },
  },
  {
    path: '/insights',
    name: 'insights',
    component: () => import('@/views/InsightsView.vue'),
    meta: { title: '数据洞察与AI分析' },
  },
  {
    path: '/about',
    name: 'about',
    component: () => import('@/views/AboutView.vue'),
    meta: { title: '关于与代码手记' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { title: '页面不存在' },
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, behavior: 'smooth', top: 96 }
    return { top: 0, behavior: 'smooth' }
  },
})

router.afterEach((to) => {
  const base = '山野咖啡 SAN WILD'
  document.title = to.meta.title ? `${to.meta.title} · ${base}` : base
  trackEvent('page_view', { page: to.path })
})

export default router

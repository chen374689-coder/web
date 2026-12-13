<script setup>
import { inject } from 'vue'
import PageHero from '@/components/PageHero.vue'
import SectionTitle from '@/components/SectionTitle.vue'
import BaseIcon from '@/components/BaseIcon.vue'

const brand = inject('brand')

const techItems = [
  {
    index: '01',
    icon: 'spark',
    title: '响应式系统',
    en: 'REACTIVITY',
    text: '用 ref、reactive 管理菜品、筛选条件和表单；computed 负责价格、数量与筛选结果；watch 同步 URL 和本地存储。',
    files: 'stores/cart.js · MenuView.vue',
  },
  {
    index: '02',
    icon: 'cup',
    title: '组件通信',
    en: 'COMPONENTS',
    text: '父组件通过 props 传数据，子组件用 emit 上报事件。BaseModal 用默认插槽与具名插槽承载不同内容。',
    files: 'ProductCard.vue · BaseModal.vue',
  },
  {
    index: '03',
    icon: 'cart',
    title: '全局状态',
    en: 'PINIA',
    text: '购物车和收藏被提升到 Pinia，任何页面都能读取。所有增删改都由 action 统一处理，数据流清晰可追踪。',
    files: 'stores/cart.js · stores/favorites.js',
  },
  {
    index: '04',
    icon: 'map',
    title: '路由与按需加载',
    en: 'VUE ROUTER',
    text: '7 个路由页面全部使用动态 import，实现代码分割；菜单页被 KeepAlive 缓存，返回时保留筛选条件。',
    files: 'router/index.js · App.vue',
  },
  {
    index: '05',
    icon: 'clock',
    title: '生命周期与副作用',
    en: 'LIFECYCLE',
    text: '滚动监听、键盘快捷键、营业状态定时器都在 onMounted 注册、onUnmounted 清理，避免内存泄漏。',
    files: 'AppHeader.vue · useLocalStorage.js',
  },
  {
    index: '06',
    icon: 'leaf',
    title: '过渡与异步',
    en: 'TRANSITIONS',
    text: '页面、弹窗、购物车行和 Toast 都有过渡；首页用 Suspense 等待一段异步引言，骨架屏先出现。',
    files: 'App.vue · HomeView.vue',
  },
]

const workflow = [
  {
    step: '01',
    title: '先看数据',
    text: 'products.js 与 beans.js 是所有页面的数据源。菜单、豆单、详情页都从同一份数据读取，避免复制粘贴。',
  },
  {
    step: '02',
    title: '再看组件',
    text: 'App.vue 搭出全局骨架，RouterView 负责页面切换。商品卡、豆卡、弹窗、表单都是可复用组件。',
  },
  {
    step: '03',
    title: '然后看状态',
    text: '点“加入购物车”时，ProductModal 计算价格并调用 cart.addItem；Pinia 更新后，页头徽标和抽屉同时响应。',
  },
  {
    step: '04',
    title: '最后看路由',
    text: 'Router 把 URL 映射到页面，详情页从 route.params.id 取豆子；刷新页面时 Netlify 的 rewrite 保证不会 404。',
  },
  {
    step: '05',
    title: '演示主线',
    text: '首页 → 菜单定制 → 加入购物车 → 填写取餐 → 下单成功。沿这条线走一遍，就能讲清大部分代码。',
  },
]

const knowledge = [
  ['模板语法', '插值、v-bind、v-on、v-if、v-for、class/style 绑定', '全站'],
  ['响应式 API', 'ref、reactive、computed、watch、watchEffect', 'MenuView / BeanDetail / stores'],
  ['表单绑定', 'v-model、.trim、.number、.lazy、自定义 v-model', 'BookingForm / CartView / QuantityStepper'],
  ['组件基础', 'props、emits、插槽、动态组件、异步组件', 'ProductCard / BaseModal / BaseIcon'],
  ['内置组件', 'Transition、TransitionGroup、Teleport、KeepAlive、Suspense', 'App / CartDrawer / HomeView'],
  ['逻辑复用', '组合式函数、自定义指令、插件、provide/inject', 'useLocalStorage / v-reveal / appPlugin'],
  ['路由与状态', 'Vue Router、动态路由、Pinia、localStorage 持久化', 'router / stores'],
]

const snippet = `// stores/cart.js
const items = useLocalStorage('sanwild-cart-v1', [])
const count = computed(() =>
  items.value.reduce((sum, item) => sum + item.qty, 0)
)

function addItem({ product, options, unitPrice, qty = 1 }) {
  const signature = [product.id, ...options.map(o => o.value)].join('|')
  const existing = items.value.find(item => item.id === signature)
  if (existing) existing.qty += qty
  else items.value.push({ id: signature, productId: product.id, unitPrice, qty, options })
}`
</script>

<template>
  <div class="about-page">
    <PageHero
      index="06"
      eyebrow="STORY & CODE / 关于"
      title="一杯咖啡的
前端练习"
      en="ABOUT"
      intro="这是一个关于咖啡的品牌站，也是一次完整的 Vue 3 练习：从数据、组件、状态到路由，全部跑在浏览器里。"
    >
      <template #aside>
        <div class="about-stamp">
          <span class="about-stamp__ring"></span>
          <strong class="display-en">VUE<br />3.5</strong>
          <small>COMPOSITION API<br />SINCE 2026</small>
        </div>
      </template>
    </PageHero>

    <section class="section about-intro">
      <div class="container about-intro__grid">
        <div class="about-intro__media" v-reveal>
          <img src="@/assets/images/portrait.jpg" alt="咖啡馆内的灯光与座位" loading="lazy" />
          <span class="about-intro__caption">CAFÉ / SOMEWHERE BETWEEN MOUNTAINS</span>
        </div>

        <div class="about-intro__copy">
          <p class="eyebrow">THE STORY / 故事</p>
          <h2 class="display">{{ brand.name }}，<br />从一条小路开始。</h2>
          <p class="about-intro__lead">
            2021 年，我们在杭州天目里支起第一张吧台。菜单只有六款，豆子来自云南和埃塞俄比亚。五年后，店多了两家，但“慢一点”仍然是唯一的原则。
          </p>
          <p>
            这个网站是课程的期末作品。我们想把在店里感受到的那种节奏，做成一个可以点单、看豆子、预约座位的线上空间。它没有后端，所有数据都存在浏览器里，但每一个交互都认真对待。
          </p>

          <div class="about-intro__facts">
            <div>
              <strong class="display-en">2021</strong>
              <span>第一家店<br />杭州天目里</span>
            </div>
            <div>
              <strong class="display-en">03</strong>
              <span>城市<br />杭州 / 上海 / 成都</span>
            </div>
            <div>
              <strong class="display-en">∞</strong>
              <span>杯咖啡<br />和很多个下午</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="timeline">
      <div class="container">
        <div class="timeline__head">
          <p class="eyebrow">A SHORT TIMELINE / 时间</p>
          <span>从一家小店，到三个城市</span>
        </div>
        <div class="timeline__grid">
          <div v-for="(item, index) in ['2021 · 杭州', '2023 · 上海', '2025 · 成都', '2026 · 线上']" :key="item" class="timeline__item" v-reveal="index * 70">
            <span>0{{ index + 1 }}</span>
            <strong class="display">{{ item }}</strong>
            <p>
              {{
                [
                  '天目里首店开业，只有六个座位。',
                  '武康路店开进老房子，开始自家烘焙。',
                  '玉林店把夜晚也留给咖啡。',
                  '这个网站上线，把山野带到更多屏幕里。',
                ][index]
              }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="section tech-section">
      <div class="container">
        <SectionTitle
          index="01"
          eyebrow="UNDER THE HOOD / 技术"
          title="这杯咖啡，是怎么写出来的"
          description="没有炫技，只有把每个知识点放在它该在的位置。下面六张卡片，是整站的技术骨架。"
          light
        />

        <div class="tech-grid">
          <article v-for="(item, index) in techItems" :key="item.index" class="tech-card" v-reveal="(index % 3) * 70">
            <div class="tech-card__top">
              <span class="tech-card__index">{{ item.index }}</span>
              <BaseIcon :name="item.icon" :size="22" :stroke-width="1.2" />
            </div>
            <span class="tech-card__en">{{ item.en }}</span>
            <h3 class="tech-card__title display">{{ item.title }}</h3>
            <p>{{ item.text }}</p>
            <span class="tech-card__files">{{ item.files }}</span>
          </article>
        </div>
      </div>
    </section>

    <section class="section dataflow">
      <div class="container">
        <SectionTitle
          index="02"
          eyebrow="DATA FLOW / 数据流"
          title="一次“加入购物车”，发生了什么？"
          description="从点击到界面更新，数据沿着单向路径流动。理解这条路径，就能理解整站。"
        />

        <div class="dataflow__grid">
          <div class="flow">
            <div class="flow__step">
              <span>01 / UI</span>
              <strong>ProductModal</strong>
              <p>用户选择杯型、温度、甜度，点击“加入购物车”。</p>
            </div>
            <i class="flow__arrow"><BaseIcon name="arrow-down" :size="15" /></i>
            <div class="flow__step">
              <span>02 / ACTION</span>
              <strong>cart.addItem()</strong>
              <p>计算单价与签名，合并相同配置，更新 items 数组。</p>
            </div>
            <i class="flow__arrow"><BaseIcon name="arrow-down" :size="15" /></i>
            <div class="flow__step">
              <span>03 / STATE</span>
              <strong>Pinia Store</strong>
              <p>count、subtotal 等 computed 自动重新计算。</p>
            </div>
            <i class="flow__arrow"><BaseIcon name="arrow-down" :size="15" /></i>
            <div class="flow__step">
              <span>04 / STORAGE</span>
              <strong>localStorage</strong>
              <p>deep watch 把最新购物车写进浏览器，刷新后仍在。</p>
            </div>
          </div>

          <div class="dataflow__code">
            <div class="code-head">
              <span><i></i><i></i><i></i></span>
              <small>stores/cart.js</small>
              <span class="code-head__tag">COMPOSITION API</span>
            </div>
            <pre><code>{{ snippet }}</code></pre>
            <div class="code-foot">
              <span><BaseIcon name="info" :size="12" /> 用对象签名去重，同一配置不会重复添加。</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section knowledge-section">
      <div class="container">
        <SectionTitle
          index="03"
          eyebrow="KNOWLEDGE MAP / 知识覆盖"
          title="Vue 教程知识点，落在哪里"
          description="对照 Vue 官方教程的核心章节，每一项都能在仓库里找到对应的文件和真实用途。"
        />

        <div class="knowledge-table">
          <div class="knowledge-row knowledge-row--head">
            <span>知识点</span>
            <span>具体实现</span>
            <span>代表文件</span>
          </div>
          <div v-for="(row, index) in knowledge" :key="row[0]" class="knowledge-row">
            <span><i>0{{ index + 1 }}</i>{{ row[0] }}</span>
            <span>{{ row[1] }}</span>
            <span>{{ row[2] }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="section workflow-section">
      <div class="container workflow-grid">
        <div class="workflow-copy">
          <p class="eyebrow">HOW TO PRESENT / 讲解</p>
          <h2 class="display">如果只有<br /><em>十分钟。</em></h2>
          <p>
            不需要逐行念代码。先讲清楚“用户做了什么、数据去了哪里、界面为什么变化”，再打开对应的文件，挑一个最熟悉的组件深入。
          </p>
          <RouterLink to="/menu" class="btn">
            从菜单开始演示
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
        </div>

        <ol class="workflow-list">
          <li v-for="item in workflow" :key="item.step" v-reveal="Number(item.step) * 35">
            <span class="workflow-list__step">{{ item.step }}</span>
            <div>
              <h3>{{ item.title }}</h3>
              <p>{{ item.text }}</p>
            </div>
          </li>
        </ol>
      </div>
    </section>

    <section class="about-cta">
      <div class="container about-cta__inner">
        <div>
          <p class="eyebrow eyebrow--plain">THANKS FOR SCROLLING</p>
          <h2 class="display">现在，去喝一杯吧。</h2>
        </div>
        <div class="about-cta__actions">
          <RouterLink to="/menu" class="btn btn--light">
            点一杯
            <BaseIcon name="arrow-right" :size="15" />
          </RouterLink>
          <RouterLink to="/beans" class="btn btn--ghost-light">
            看豆单
            <BaseIcon name="bean" :size="15" />
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.about-stamp {
  position: relative;
  display: grid;
  place-items: center;
  align-content: center;
  width: 170px;
  height: 170px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
  text-align: center;
}

.about-stamp__ring {
  position: absolute;
  inset: 9px;
  border: 1px dashed var(--line);
  border-radius: 50%;
  animation: spin 50s linear infinite;
}

.about-stamp strong {
  color: var(--page-hero-accent, var(--clay));
  font-size: 36px;
  font-weight: 400;
  line-height: 0.9;
}

.about-stamp small {
  margin-top: 9px;
  color: var(--page-hero-text, var(--muted));
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.1em;
  line-height: 1.6;
}

.about-intro {
  background: var(--paper-soft);
}

.about-intro__grid {
  display: grid;
  grid-template-columns: minmax(0, 0.85fr) minmax(0, 1.15fr);
  gap: clamp(40px, 7vw, 100px);
  align-items: center;
}

.about-intro__media {
  position: relative;
  height: clamp(420px, 60vh, 620px);
  overflow: hidden;
  border-radius: 2px 160px 2px 2px;
}

.about-intro__media::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.48), transparent 45%);
}

.about-intro__media img {
  width: 100%;
  height: 100%;
  transition: transform 1.1s var(--ease);
}

.about-intro__media:hover img {
  transform: scale(1.035);
}

.about-intro__caption {
  position: absolute;
  bottom: 20px;
  left: 22px;
  z-index: 1;
  color: rgba(243, 238, 228, 0.65);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.12em;
}

.about-intro__copy h2 {
  margin-top: 22px;
  font-size: clamp(40px, 5.5vw, 70px);
  line-height: 1.15;
}

.about-intro__lead {
  margin-top: 22px;
  color: var(--ink-soft);
  font-family: var(--font-serif);
  font-size: clamp(16px, 1.6vw, 19px);
  line-height: 1.9;
}

.about-intro__copy > p:not(.eyebrow):not(.about-intro__lead) {
  margin-top: 15px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.95;
}

.about-intro__facts {
  display: flex;
  flex-wrap: wrap;
  gap: 25px 38px;
  margin-top: 27px;
  padding-top: 19px;
  border-top: 1px solid var(--line);
}

.about-intro__facts div {
  display: flex;
  align-items: flex-end;
  gap: 10px;
}

.about-intro__facts strong {
  color: var(--clay);
  font-size: 27px;
  font-weight: 400;
  line-height: 0.9;
}

.about-intro__facts span {
  color: var(--muted);
  font-size: 8px;
  line-height: 1.6;
}

.timeline {
  padding: 36px 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  background: var(--paper);
}

.timeline__head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
  color: var(--muted);
  font-size: 9px;
}

.timeline__grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
  margin-top: 24px;
  border-left: 1px solid var(--line);
}

.timeline__item {
  padding: 4px 19px;
  border-right: 1px solid var(--line);
}

.timeline__item > span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
}

.timeline__item strong {
  display: block;
  margin-top: 7px;
  font-size: 18px;
  font-weight: 400;
}

.timeline__item p {
  margin-top: 5px;
  color: var(--muted);
  font-size: 8px;
  line-height: 1.7;
}

.tech-section {
  color: var(--paper);
  background:
    radial-gradient(circle at 84% 15%, rgba(199, 161, 101, 0.13), transparent 24%),
    var(--forest);
}

.tech-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
  margin-top: 34px;
  border-top: 1px solid rgba(243, 238, 228, 0.17);
  border-left: 1px solid rgba(243, 238, 228, 0.17);
}

.tech-card {
  display: flex;
  flex-direction: column;
  min-height: 268px;
  padding: 24px;
  border-right: 1px solid rgba(243, 238, 228, 0.17);
  border-bottom: 1px solid rgba(243, 238, 228, 0.17);
  transition: background 0.35s ease;
}

.tech-card:hover {
  background: rgba(243, 238, 228, 0.045);
}

.tech-card__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  color: var(--gold);
}

.tech-card__index {
  font-family: var(--font-display);
  font-size: 8px;
}

.tech-card__en {
  margin-top: 24px;
  color: rgba(243, 238, 228, 0.35);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.12em;
}

.tech-card__title {
  margin-top: 5px;
  font-size: 27px;
}

.tech-card p {
  margin-top: 9px;
  color: rgba(243, 238, 228, 0.52);
  font-size: 9px;
  line-height: 1.85;
}

.tech-card__files {
  margin-top: auto;
  padding-top: 18px;
  color: rgba(243, 238, 228, 0.28);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.05em;
}

.dataflow {
  background: var(--paper);
}

.dataflow__grid {
  display: grid;
  grid-template-columns: 0.78fr 1.22fr;
  gap: clamp(35px, 6vw, 80px);
  align-items: center;
  margin-top: 38px;
}

.flow {
  display: grid;
  justify-items: stretch;
}

.flow__step {
  position: relative;
  padding: 15px 17px;
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.flow__step span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.flow__step strong {
  display: block;
  margin-top: 3px;
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 400;
}

.flow__step p {
  margin-top: 2px;
  color: var(--muted);
  font-size: 8px;
  line-height: 1.65;
}

.flow__arrow {
  display: grid;
  place-items: center;
  height: 24px;
  color: var(--clay);
}

.dataflow__code {
  overflow: hidden;
  border: 1px solid var(--line);
  background: #1b241d;
  box-shadow: var(--shadow-soft);
}

.code-head {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 11px 15px;
  border-bottom: 1px solid rgba(243, 238, 228, 0.1);
  color: rgba(243, 238, 228, 0.4);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.07em;
}

.code-head > span:first-child {
  display: flex;
  gap: 4px;
}

.code-head i {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: rgba(243, 238, 228, 0.22);
}

.code-head i:first-child {
  background: var(--clay);
}

.code-head__tag {
  margin-left: auto;
  color: var(--gold);
}

.dataflow__code pre {
  margin: 0;
  padding: 22px;
  overflow-x: auto;
  color: #d8d2c5;
  font-family: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
  font-size: 10px;
  line-height: 1.9;
}

.code-foot {
  padding: 10px 15px;
  border-top: 1px solid rgba(243, 238, 228, 0.1);
  color: rgba(243, 238, 228, 0.38);
  font-size: 8px;
}

.code-foot span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.knowledge-section {
  background: var(--paper-soft);
}

.knowledge-table {
  margin-top: 35px;
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}

.knowledge-row {
  display: grid;
  grid-template-columns: 0.8fr 1.5fr 1.1fr;
  border-bottom: 1px solid var(--line);
}

.knowledge-row > span {
  padding: 14px 16px;
  border-right: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
  line-height: 1.7;
}

.knowledge-row > span:first-child {
  color: var(--ink-soft);
  font-weight: 600;
}

.knowledge-row i {
  margin-right: 10px;
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
  font-style: normal;
  font-weight: 400;
}

.knowledge-row--head > span {
  color: var(--clay);
  background: rgba(216, 203, 184, 0.18);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.1em;
}

.workflow-section {
  background: var(--paper);
}

.workflow-grid {
  display: grid;
  grid-template-columns: 0.8fr 1.2fr;
  gap: clamp(40px, 7vw, 100px);
  align-items: start;
}

.workflow-copy {
  position: sticky;
  top: calc(var(--header-h) + 25px);
}

.workflow-copy h2 {
  margin-top: 21px;
  font-size: clamp(44px, 5.8vw, 76px);
  line-height: 1.12;
}

.workflow-copy h2 em {
  color: var(--clay);
  font-style: italic;
}

.workflow-copy > p:not(.eyebrow) {
  max-width: 370px;
  margin-top: 21px;
  color: var(--muted);
  font-size: 11px;
  line-height: 1.9;
}

.workflow-copy .btn {
  margin-top: 25px;
}

.workflow-list {
  display: grid;
  border-top: 1px solid var(--line);
}

.workflow-list li {
  display: grid;
  grid-template-columns: 42px 1fr;
  gap: 15px;
  padding: 17px 0;
  border-bottom: 1px solid var(--line);
}

.workflow-list__step {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 9px;
}

.workflow-list h3 {
  font-family: var(--font-serif);
  font-size: 19px;
  font-weight: 400;
}

.workflow-list p {
  margin-top: 3px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.8;
}

.about-cta {
  padding: 55px 0;
  color: var(--paper);
  background: var(--clay);
}

.about-cta__inner {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 30px;
}

.about-cta .eyebrow {
  color: rgba(243, 238, 228, 0.55);
}

.about-cta h2 {
  margin-top: 8px;
  font-size: clamp(32px, 4vw, 52px);
}

.about-cta__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}

@media (max-width: 980px) {
  .about-intro__grid,
  .dataflow__grid,
  .workflow-grid {
    grid-template-columns: 1fr;
  }

  .about-intro__media {
    height: min(95vw, 520px);
  }

  .tech-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .timeline__grid {
    grid-template-columns: repeat(2, 1fr);
    border-top: 1px solid var(--line);
  }

  .timeline__item {
    padding: 17px;
    border-bottom: 1px solid var(--line);
  }

  .workflow-copy {
    position: static;
  }
}

@media (max-width: 700px) {
  .about-stamp {
    width: 130px;
    height: 130px;
  }

  .about-stamp strong {
    font-size: 27px;
  }

  .tech-grid {
    grid-template-columns: 1fr;
  }

  .timeline__grid {
    grid-template-columns: 1fr;
  }

  .knowledge-row {
    grid-template-columns: 1fr;
  }

  .knowledge-row > span {
    border-right: 0;
  }

  .knowledge-row > span:not(:last-child) {
    padding-bottom: 4px;
  }

  .knowledge-row > span:last-child {
    padding-top: 4px;
    color: var(--clay);
  }

  .knowledge-row--head {
    display: none;
  }

  .about-cta__inner {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>

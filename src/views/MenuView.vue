<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { categories, products } from '@/data/products'
import ProductCard from '@/components/ProductCard.vue'
import ProductModal from '@/components/ProductModal.vue'
import EmptyState from '@/components/EmptyState.vue'
import BaseIcon from '@/components/BaseIcon.vue'
import { trackEvent } from '@/utils/tracker'

defineOptions({ name: 'MenuView' })

const route = useRoute()
const router = useRouter()
const searchInput = ref(null)
const category = ref(
  categories.some((item) => item.id === route.query.cat) ? String(route.query.cat) : 'all',
)
const keyword = ref(typeof route.query.q === 'string' ? route.query.q : '')
const sort = ref('recommended')
const activeProduct = ref(null)
const modalOpen = ref(false)

const sortOptions = [
  { value: 'recommended', label: '推荐排序' },
  { value: 'price-asc', label: '价格从低到高' },
  { value: 'price-desc', label: '价格从高到低' },
]

const categoryCounts = computed(() =>
  Object.fromEntries(
    categories.map((item) => [
      item.id,
      item.id === 'all'
        ? products.length
        : products.filter((product) => product.category === item.id).length,
    ]),
  ),
)

const filteredProducts = computed(() => {
  const query = keyword.value.trim().toLowerCase()
  const list = products.filter((product) => {
    const inCategory = category.value === 'all' || product.category === category.value
    const inSearch =
      !query ||
      [product.name, product.en, product.description, ...product.flavor]
        .join(' ')
        .toLowerCase()
        .includes(query)
    return inCategory && inSearch
  })

  if (sort.value === 'price-asc') return [...list].sort((a, b) => a.price - b.price)
  if (sort.value === 'price-desc') return [...list].sort((a, b) => b.price - a.price)
  return list
})

const activeCategoryLabel = computed(
  () => categories.find((item) => item.id === category.value)?.label || '全部',
)
const hasFilters = computed(() => category.value !== 'all' || keyword.value.trim() !== '')

let filterTrackTimer = null

watch(
  [category, keyword],
  ([nextCategory, nextKeyword], [prevCategory, prevKeyword]) => {
    // 把筛选条件同步到 URL，刷新后仍然保留；也方便直接分享菜单链接。
    const trimmedKeyword = nextKeyword.trim()
    const query = { ...route.query }
    if (nextCategory !== 'all') query.cat = nextCategory
    else delete query.cat
    if (trimmedKeyword) query.q = trimmedKeyword
    else delete query.q
    router.replace({ query }).catch(() => {})

    const categoryChanged = nextCategory !== prevCategory
    const keywordChanged = trimmedKeyword !== (prevKeyword || '').trim()
    if (!categoryChanged && !keywordChanged) return

    if (filterTrackTimer) {
      window.clearTimeout(filterTrackTimer)
      filterTrackTimer = null
    }

    const report = () => {
      trackEvent('menu_filter', {
        page: '/menu',
        meta: { category: nextCategory, keyword: trimmedKeyword },
      })
    }

    if (categoryChanged && !keywordChanged) {
      report()
    } else if (trimmedKeyword) {
      filterTrackTimer = window.setTimeout(report, 450)
    }
  },
)

function openProduct(product) {
  activeProduct.value = product
  modalOpen.value = true
}

function closeModal() {
  modalOpen.value = false
}

function resetFilters() {
  category.value = 'all'
  keyword.value = ''
  sort.value = 'recommended'
  searchInput.value?.focus()
}

function handleShortcut(event) {
  const tag = document.activeElement?.tagName
  const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(tag)
  if (event.key === '/' && !typing) {
    event.preventDefault()
    searchInput.value?.focus()
  }
}

onMounted(() => window.addEventListener('keydown', handleShortcut))
onUnmounted(() => {
  window.removeEventListener('keydown', handleShortcut)
  if (filterTrackTimer) {
    window.clearTimeout(filterTrackTimer)
    filterTrackTimer = null
  }
})
</script>

<template>
  <div class="menu-page">
    <header class="noir-menu">
      <div class="container noir-menu__inner">
        <div>
          <p class="noir-menu__label">SAN WILD NOIR BAR / MENU INDEX</p>
          <h1>今日菜单</h1>
          <p class="noir-menu__sub">现做咖啡、特调与甜点。</p>
        </div>
        <aside class="noir-menu__colophon" aria-label="夜色吧台注记">
          <small>NIGHT ROAST / BAR MENU</small>
          <strong>深焙 · 冷萃 · 夜间特调</strong>
          <p>默认采用当季中深焙拼配，支持冷萃、燕麦奶与甜度细调。</p>
        </aside>
      </div>
    </header>

    <section class="section menu-body">
      <div class="container">
        <div class="toolbar">
          <div class="chips" role="tablist" aria-label="菜单分类">
            <button
              v-for="item in categories"
              :key="item.id"
              type="button"
              role="tab"
              class="chip"
              :class="{ 'chip--active': category === item.id }"
              :aria-selected="category === item.id"
              @click="category = item.id"
            >
              <span>{{ item.label }}</span>
              <small>{{ categoryCounts[item.id] }}</small>
            </button>
          </div>

          <div class="toolbar__controls">
            <label class="search">
              <BaseIcon name="search" :size="15" />
              <input
                ref="searchInput"
                v-model.trim="keyword"
                type="search"
                placeholder="搜索咖啡、风味…"
                aria-label="搜索菜单"
              />
              <button
                v-if="keyword"
                type="button"
                class="search__clear"
                aria-label="清空搜索"
                @click="keyword = ''"
              >
                <BaseIcon name="close" :size="12" />
              </button>
              <kbd v-else>/</kbd>
            </label>

            <label class="sort">
              <span class="sr-only">排序方式</span>
              <select v-model="sort">
                <option v-for="option in sortOptions" :key="option.value" :value="option.value">
                  {{ option.label }}
                </option>
              </select>
              <BaseIcon name="chevron-down" :size="12" />
            </label>
          </div>
        </div>

        <div class="result-bar">
          <p>
            <span>{{ activeCategoryLabel }}</span>
            <small>共 {{ filteredProducts.length }} 款</small>
          </p>
          <button v-if="hasFilters" type="button" class="result-bar__reset" @click="resetFilters">
            清除筛选
            <BaseIcon name="close" :size="11" />
          </button>
          <p v-else class="result-bar__tip">选择困难的话，试试招牌「云雾冷萃」。</p>
        </div>

        <TransitionGroup v-if="filteredProducts.length" name="cards" tag="div" class="product-grid">
          <ProductCard
            v-for="(product, index) in filteredProducts"
            :key="product.id"
            :product="product"
            :index="index"
            @open="openProduct"
          />
        </TransitionGroup>

        <EmptyState
          v-else
          icon="search"
          title="没有找到这一杯"
          :description="`没有与「${keyword || activeCategoryLabel}」匹配的饮品，换个关键词试试。`"
          action-text="清除筛选"
          @action="resetFilters"
        />

        <div class="menu-note">
          <div>
            <span class="eyebrow eyebrow--plain">GOOD TO KNOW</span>
            <p>所有咖啡默认使用当季拼配豆；手冲可另选单一产地豆，详情请询问咖啡师。</p>
          </div>
          <div class="menu-note__items">
            <span><BaseIcon name="leaf" :size="13" /> 自带杯减 ¥3</span>
            <span><BaseIcon name="clock" :size="13" /> 现点现做约 10 分钟</span>
            <span><BaseIcon name="bean" :size="13" /> 咖啡渣免费自取</span>
          </div>
        </div>
      </div>
    </section>

    <ProductModal :product="activeProduct" :open="modalOpen" @close="closeModal" />
  </div>
</template>

<style scoped>
.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 26px;
}

.hero-note {
  position: relative;
  width: 245px;
  padding: 20px;
  border: 1px solid var(--line);
  background: rgba(250, 247, 240, 0.7);
}

.hero-note__label {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.12em;
}

.hero-note strong {
  display: block;
  margin-top: 7px;
  font-size: 25px;
  font-weight: 400;
}

.hero-note p {
  margin-top: 5px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.8;
}

.hero-note__link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-top: 12px;
  color: var(--clay);
  font-size: 9px;
}

.menu-body {
  background: var(--paper);
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding-bottom: 22px;
  border-bottom: 1px solid var(--line);
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 38px;
  padding: 0 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 11px;
  transition:
    border-color 0.25s ease,
    color 0.25s ease,
    background 0.25s ease;
}

.chip small {
  display: grid;
  place-items: center;
  min-width: 15px;
  height: 15px;
  padding: 0 3px;
  border-radius: 999px;
  background: rgba(28, 36, 29, 0.06);
  font-family: var(--font-display);
  font-size: 7px;
}

.chip:hover {
  color: var(--ink);
  border-color: var(--line-strong);
}

.chip--active {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.chip--active small {
  color: var(--forest);
  background: var(--gold);
}

.toolbar__controls {
  display: flex;
  align-items: center;
  gap: 9px;
}

.search {
  display: flex;
  align-items: center;
  gap: 9px;
  width: 205px;
  height: 38px;
  padding: 0 11px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  transition: border-color 0.25s ease, background 0.25s ease;
}

.search:focus-within {
  border-color: var(--forest-soft);
  background: var(--paper-soft);
}

.search input {
  width: 100%;
  min-width: 0;
  border: 0;
  outline: 0;
  background: transparent;
  font-size: 10px;
}

.search input::placeholder {
  color: #9f9d90;
}

.search kbd {
  display: grid;
  place-items: center;
  width: 18px;
  height: 18px;
  border: 1px solid var(--line);
  border-radius: 3px;
  color: #9a988b;
  font-family: var(--font-sans);
  font-size: 9px;
}

.search__clear {
  display: grid;
  place-items: center;
  color: var(--muted);
}

.sort {
  position: relative;
  display: flex;
  align-items: center;
  height: 38px;
  border: 1px solid var(--line);
  border-radius: 999px;
}

.sort select {
  height: 100%;
  padding: 0 28px 0 12px;
  border: 0;
  outline: 0;
  color: var(--muted);
  background: transparent;
  font-size: 9px;
  appearance: none;
  cursor: pointer;
}

.sort svg {
  position: absolute;
  right: 10px;
  pointer-events: none;
}

.result-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 18px 0;
}

.result-bar p {
  display: flex;
  align-items: baseline;
  gap: 10px;
  font-size: 11px;
}

.result-bar p span {
  font-weight: 600;
}

.result-bar small {
  color: var(--muted);
  font-size: 9px;
  font-weight: 400;
}

.result-bar__reset {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--clay);
  font-size: 9px;
}

.result-bar__tip {
  color: var(--muted);
  font-size: 9px !important;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.cards-enter-active,
.cards-leave-active {
  transition:
    opacity 0.3s ease,
    transform 0.35s var(--ease);
}

.cards-enter-from,
.cards-leave-to {
  opacity: 0;
  transform: scale(0.97) translateY(10px);
}

.cards-move {
  transition: transform 0.4s var(--ease);
}

.menu-note {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 30px;
  margin-top: 50px;
  padding-top: 22px;
  border-top: 1px solid var(--line);
}

.menu-note p {
  max-width: 530px;
  margin-top: 7px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.8;
}

.menu-note__items {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 20px;
  color: var(--muted);
  font-size: 9px;
}

.menu-note__items span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.menu-note__items svg {
  color: var(--clay);
}

@media (max-width: 1100px) {
  .toolbar {
    align-items: flex-start;
    flex-direction: column;
    gap: 15px;
  }

  .toolbar__controls {
    width: 100%;
    justify-content: space-between;
  }

  .search {
    flex: 1;
    width: auto;
  }
}

@media (max-width: 900px) {
  .product-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .hero-note {
    width: 100%;
    max-width: 360px;
  }
}

@media (max-width: 640px) {
  .product-grid {
    grid-template-columns: 1fr;
  }

  .chips {
    flex-wrap: nowrap;
    width: 100%;
    padding-bottom: 3px;
    overflow-x: auto;
    scrollbar-width: none;
  }

  .chips::-webkit-scrollbar {
    display: none;
  }

  .chip {
    flex: none;
  }

  .result-bar__tip {
    display: none !important;
  }

  .menu-note {
    align-items: flex-start;
    flex-direction: column;
  }

  .menu-note__items {
    flex-direction: column;
    gap: 8px;
  }
}
</style>

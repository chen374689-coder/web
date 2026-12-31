<script setup>
import { computed, ref } from 'vue'
import { stores } from '@/data/stores'
import { isStoreOpen } from '@/utils/format'
import { useNow } from '@/composables/useLocalStorage'
import PageHero from '@/components/PageHero.vue'
import SectionTitle from '@/components/SectionTitle.vue'
import StoreMap from '@/components/StoreMap.vue'
import StoreCard from '@/components/StoreCard.vue'
import BookingForm from '@/components/BookingForm.vue'
import BaseIcon from '@/components/BaseIcon.vue'

const now = useNow(30_000)
const activeId = ref(stores[0].id)
const latestBooking = ref(null)

const activeStore = computed(() => stores.find((store) => store.id === activeId.value) || stores[0])
const openCount = computed(() => stores.filter((store) => isStoreOpen(store, now.value)).length)

function selectStore(id) {
  activeId.value = id
}

function scrollToBooking() {
  document.querySelector('#booking')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function handleBooking(payload) {
  const resolvedStore =
    payload.store || stores.find((store) => store.id === payload.storeId) || activeStore.value
  latestBooking.value = {
    ...payload,
    store: resolvedStore,
  }
  activeId.value = resolvedStore.id
}
</script>

<template>
  <div class="stores-page">
    <PageHero
      index="04"
      eyebrow="VISIT US / 到店"
      title="门店
与预约"
      en="STORES"
      intro="我们在这里烘豆、冲咖啡，也留了一张靠窗的桌子。选一家离你最近的门店，来坐一会儿。"
    >
      <template #actions>
        <div class="hero-status">
          <span class="hero-status__dot"></span>
          今日 {{ openCount }} / {{ stores.length }} 家门店营业中
        </div>
      </template>
      <template #aside>
        <div class="hero-hours">
          <span>OPENING HOURS</span>
          <p>杭州 08:00 – 21:00<br />上海 09:00 – 20:00<br />成都 10:00 – 22:00</p>
          <em>节假日请以门店公告为准</em>
        </div>
      </template>
    </PageHero>

    <section class="section explore">
      <div class="container">
        <SectionTitle
          index="01"
          eyebrow="FIND A SEAT / 找店"
          title="三座城市，三种光线"
          description="点击地图上的坐标，看看每家店的样子。选好后，可以直接预约座位。"
        />

        <div class="explorer">
          <StoreMap :stores="stores" :active-id="activeId" @select="selectStore" />

          <div class="explorer__side">
            <StoreCard
              :store="activeStore"
              :active="true"
              :open="isStoreOpen(activeStore, now)"
              @select="selectStore"
            />
            <button class="btn btn--block explorer__book" type="button" @click="scrollToBooking">
              预约 {{ activeStore.name }}
              <BaseIcon name="arrow-right" :size="15" />
            </button>
          </div>
        </div>

        <div class="store-switcher">
          <button
            v-for="(store, index) in stores"
            :key="store.id"
            type="button"
            class="store-switcher__item"
            :class="{ 'is-active': activeId === store.id }"
            @click="selectStore(store.id)"
          >
            <span>0{{ index + 1 }}</span>
            <strong class="display">{{ store.name }}</strong>
            <small>{{ store.city }} · {{ store.hours }}</small>
            <i :class="{ 'is-open': isStoreOpen(store, now) }"></i>
          </button>
        </div>
      </div>
    </section>

    <section id="booking" class="section booking-section">
      <div class="container booking-grid">
        <div class="booking-copy">
          <p class="eyebrow">RESERVATION / 预约</p>
          <h2 class="booking-copy__title display">来坐一会儿，<br /><em>不必有理由。</em></h2>
          <p class="booking-copy__desc">
            周末的靠窗座位有限，建议提前预约。填写下面的信息，我们会为你留好位置；如果临时来不了，也请提前告诉我们。
          </p>

          <Transition name="success" mode="out-in">
            <div v-if="latestBooking" class="booking-success" key="success">
              <div class="booking-success__top">
                <span class="booking-success__icon"><BaseIcon name="check" :size="18" /></span>
                <div>
                  <small>RESERVATION CONFIRMED</small>
                  <h3 class="display">已为你留好位置</h3>
                </div>
              </div>
              <div v-if="latestBooking.bookingNo" class="booking-success__no">
                <span>预约单号</span>
                <strong class="display-en">{{ latestBooking.bookingNo }}</strong>
              </div>
              <dl>
                <div>
                  <dt>门店</dt>
                  <dd>{{ latestBooking.store.city }} · {{ latestBooking.store.name }}</dd>
                </div>
                <div>
                  <dt>时间</dt>
                  <dd>{{ latestBooking.dateLabel }} {{ latestBooking.time }}</dd>
                </div>
                <div>
                  <dt>人数</dt>
                  <dd>{{ latestBooking.guests }} 人</dd>
                </div>
                <div>
                  <dt>称呼</dt>
                  <dd>{{ latestBooking.name }}</dd>
                </div>
              </dl>
              <p>确认短信将发送至 {{ latestBooking.phone }}。到店后报手机号即可。</p>
              <button type="button" class="booking-success__reset" @click="latestBooking = null">
                再约一次
              </button>
            </div>

            <ul v-else class="booking-notes" key="notes">
              <li>
                <span>01</span>
                <div>
                  <strong>留座 20 分钟</strong>
                  <p>如果会迟到，提前致电门店，我们会帮你保留座位。</p>
                </div>
              </li>
              <li>
                <span>02</span>
                <div>
                  <strong>宠物友好</strong>
                  <p>天目里店欢迎牵绳的小动物，其他门店请提前咨询。</p>
                </div>
              </li>
              <li>
                <span>03</span>
                <div>
                  <strong>八人以上</strong>
                  <p>团体预约请直接致电，我们会为你安排长桌和手冲分享。</p>
                </div>
              </li>
            </ul>
          </Transition>
        </div>

        <BookingForm
          :stores="stores"
          :selected-store-id="activeId"
          @submitted="handleBooking"
        />
      </div>
    </section>

    <section class="visit-strip">
      <div class="container visit-strip__inner">
        <div>
          <span class="eyebrow eyebrow--plain">BEFORE YOU GO</span>
          <p>自带杯减 ¥3，咖啡渣免费自取。我们也在寻找下一家门店的地址。</p>
        </div>
        <a href="mailto:hello@sanwild.coffee" class="text-link">
          推荐一个街角
          <BaseIcon name="arrow-up-right" :size="14" />
        </a>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero-status {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: 24px;
  color: var(--page-hero-text, var(--muted));
  font-size: 9px;
}

.hero-status__dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #7e9c68;
  box-shadow: 0 0 0 4px rgba(126, 156, 104, 0.14);
}

.hero-hours {
  width: 230px;
  padding-left: 18px;
  border-left: 1px solid var(--line-strong);
}

.hero-hours > span {
  color: var(--page-hero-accent, var(--clay));
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.12em;
}

.hero-hours p {
  margin-top: 9px;
  color: var(--page-hero-text, var(--ink-soft));
  font-size: 10px;
  line-height: 2;
}

.hero-hours em {
  display: block;
  margin-top: 6px;
  color: var(--page-hero-text, var(--muted));
  font-size: 8px;
  font-style: normal;
}

.explore {
  background: var(--paper);
}

.explorer {
  display: grid;
  grid-template-columns: 1.25fr 0.75fr;
  gap: 20px;
  margin-top: 38px;
}

.explorer__side {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.explorer__side :deep(.store-card) {
  flex: 1;
}

.explorer__side :deep(.store-card__media) {
  aspect-ratio: 16 / 8.3;
}

.explorer__book {
  flex: none;
}

.store-switcher {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0;
  margin-top: 20px;
  border-top: 1px solid var(--line);
  border-left: 1px solid var(--line);
}

.store-switcher__item {
  position: relative;
  display: grid;
  gap: 2px;
  padding: 16px 17px;
  border-right: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  text-align: left;
  transition: background 0.3s ease;
}

.store-switcher__item:hover,
.store-switcher__item.is-active {
  background: var(--paper-soft);
}

.store-switcher__item > span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 7px;
}

.store-switcher__item strong {
  font-size: 22px;
  font-weight: 400;
}

.store-switcher__item small {
  color: var(--muted);
  font-size: 8px;
}

.store-switcher__item i {
  position: absolute;
  top: 18px;
  right: 17px;
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--clay-soft);
}

.store-switcher__item i.is-open {
  background: #7e9c68;
}

.booking-section {
  background: var(--paper-soft);
}

.booking-grid {
  display: grid;
  grid-template-columns: 0.92fr 1.08fr;
  gap: clamp(40px, 7vw, 100px);
  align-items: start;
}

.booking-copy {
  position: sticky;
  top: calc(var(--header-h) + 24px);
}

.booking-copy__title {
  margin-top: 22px;
  font-size: clamp(40px, 5.5vw, 70px);
  line-height: 1.14;
}

.booking-copy__title em {
  color: var(--clay);
  font-style: italic;
}

.booking-copy__desc {
  max-width: 440px;
  margin-top: 21px;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.95;
}

.booking-notes {
  display: grid;
  margin-top: 32px;
  border-top: 1px solid var(--line);
}

.booking-notes li {
  display: grid;
  grid-template-columns: 32px 1fr;
  gap: 10px;
  padding: 14px 0;
  border-bottom: 1px solid var(--line);
}

.booking-notes li > span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
}

.booking-notes strong {
  font-family: var(--font-serif);
  font-size: 14px;
  font-weight: 400;
}

.booking-notes p {
  margin-top: 2px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.7;
}

.booking-success {
  margin-top: 31px;
  padding: 24px;
  border: 1px solid rgba(34, 54, 42, 0.22);
  background: var(--forest);
  color: var(--paper);
}

.booking-success__top {
  display: flex;
  align-items: center;
  gap: 13px;
  padding-bottom: 17px;
  border-bottom: 1px solid rgba(243, 238, 228, 0.18);
}

.booking-success__icon {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  flex: none;
  border-radius: 50%;
  color: var(--forest);
  background: var(--gold);
}

.booking-success small {
  color: rgba(243, 238, 228, 0.45);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.12em;
}

.booking-success h3 {
  margin-top: 3px;
  font-size: 25px;
}

.booking-success__no {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-top: 14px;
  padding: 10px 12px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  background: rgb(212 155 84 / 8%);
}

.booking-success__no span {
  color: var(--muted);
  font-size: 8px;
  letter-spacing: 0.08em;
}

.booking-success__no strong {
  color: var(--gold);
  font-size: 13px;
  letter-spacing: 0.08em;
}

.booking-success dl {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin: 17px 0;
}

.booking-success dt {
  color: rgba(243, 238, 228, 0.42);
  font-size: 7px;
}

.booking-success dd {
  margin: 2px 0 0;
  font-size: 10px;
}

.booking-success > p {
  color: rgba(243, 238, 228, 0.55);
  font-size: 8px;
  line-height: 1.7;
}

.booking-success__reset {
  margin-top: 13px;
  color: var(--gold);
  font-size: 9px;
  text-decoration: underline;
  text-underline-offset: 4px;
}

.success-enter-active,
.success-leave-active {
  transition:
    opacity 0.35s ease,
    transform 0.35s var(--ease);
}

.success-enter-from,
.success-leave-to {
  opacity: 0;
  transform: translateY(12px);
}

.visit-strip {
  padding: 28px 0;
  border-top: 1px solid var(--line);
  background: var(--paper);
}

.visit-strip__inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
}

.visit-strip p {
  margin-top: 6px;
  color: var(--muted);
  font-size: 10px;
}

@media (max-width: 980px) {
  .explorer,
  .booking-grid {
    grid-template-columns: 1fr;
  }

  .explorer__side {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: stretch;
  }

  .explorer__book {
    width: auto;
    align-self: stretch;
    padding-inline: 24px;
    writing-mode: vertical-rl;
  }

  .booking-copy {
    position: static;
  }
}

@media (max-width: 700px) {
  .explorer__side {
    grid-template-columns: 1fr;
  }

  .explorer__book {
    writing-mode: horizontal-tb;
  }

  .store-switcher {
    grid-template-columns: 1fr;
  }

  .visit-strip__inner {
    align-items: flex-start;
    flex-direction: column;
    gap: 15px;
  }
}
</style>

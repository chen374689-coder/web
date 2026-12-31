<script setup>
import { computed, reactive, ref, watch } from 'vue'
import BaseIcon from './BaseIcon.vue'
import { createBooking } from '@/api'
import { useUiStore } from '@/stores/ui'
import { todayISO } from '@/utils/format'
import { getSessionId } from '@/utils/tracker'

const props = defineProps({
  stores: { type: Array, required: true },
  selectedStoreId: { type: String, default: '' },
})

const emit = defineEmits(['submitted'])
const ui = useUiStore()

const form = reactive({
  name: '',
  phone: '',
  storeId: props.selectedStoreId || props.stores[0]?.id || '',
  date: todayISO(),
  time: '',
  guests: 2,
  note: '',
  agreement: false,
})

const touched = reactive({})
const errors = reactive({})
const submitting = ref(false)

const currentStore = computed(() => props.stores.find((store) => store.id === form.storeId))
const maxDate = computed(() => {
  const date = new Date()
  date.setDate(date.getDate() + 14)
  return todayISO(date)
})
const slots = computed(() => {
  if (!currentStore.value) return []
  const result = []
  const end = Math.min(currentStore.value.closeHour, 20)
  for (let hour = Math.max(9, currentStore.value.openHour); hour <= end; hour += 1) {
    result.push(`${String(hour).padStart(2, '0')}:00`)
  }
  return result
})

watch(
  () => form.storeId,
  () => {
    if (!slots.value.includes(form.time)) form.time = slots.value[0] || ''
  },
  { immediate: true },
)

watch(
  () => props.selectedStoreId,
  (id) => {
    if (id) form.storeId = id
  },
)

function validate(key) {
  const rules = {
    name: () => (form.name.trim().length >= 2 ? '' : '请填写至少 2 个字的称呼'),
    phone: () => (/^1[3-9]\d{9}$/.test(form.phone) ? '' : '请填写 11 位中国大陆手机号'),
    storeId: () => (form.storeId ? '' : '请选择门店'),
    date: () => (form.date && form.date >= todayISO() ? '' : '请选择今天或之后的日期'),
    time: () => (form.time ? '' : '请选择到店时间'),
    guests: () => (form.guests >= 1 && form.guests <= 8 ? '' : '预约人数为 1–8 人'),
    agreement: () => (form.agreement ? '' : '请先同意预约须知'),
  }
  const message = rules[key]?.() || ''
  errors[key] = message
  return !message
}

function touch(key) {
  touched[key] = true
  validate(key)
}

function validateAll() {
  Object.keys(form).forEach((key) => {
    if (key === 'note') return
    touched[key] = true
    validate(key)
  })
  return Object.values(errors).every((message) => !message)
}

const isValid = computed(() => {
  return (
    form.name.trim().length >= 2 &&
    /^1[3-9]\d{9}$/.test(form.phone) &&
    Boolean(form.storeId) &&
    Boolean(form.date) &&
    Boolean(form.time) &&
    form.guests >= 1 &&
    form.guests <= 8 &&
    form.agreement
  )
})

async function submit() {
  if (submitting.value) return
  if (!validateAll()) {
    ui.notify('还有几项信息需要检查一下', 'error')
    return
  }

  submitting.value = true
  try {
    const payload = {
      storeId: form.storeId,
      date: form.date,
      time: form.time,
      guests: form.guests,
      name: form.name.trim(),
      phone: form.phone.trim(),
      note: form.note.trim(),
      sessionId: getSessionId(),
    }
    const saved = await createBooking(payload)
    const bookingNo = saved?.bookingNo || saved?.booking_no || ''

    emit('submitted', {
      ...payload,
      ...(saved || {}),
      bookingNo,
      store: currentStore.value,
      dateLabel: form.date.replaceAll('-', '.'),
    })

    ui.notify(
      bookingNo
        ? `预约已确认（单号 ${bookingNo}），我们会为你留好座位`
        : '预约已提交，我们会为你留好座位',
    )
    form.name = ''
    form.phone = ''
    form.note = ''
    form.agreement = false
    Object.keys(touched).forEach((key) => delete touched[key])
    Object.keys(errors).forEach((key) => delete errors[key])
  } catch (error) {
    ui.notify(error.message || '预约提交失败，请确认后端服务已启动', 'error')
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <form class="booking" novalidate @submit.prevent="submit">
    <div class="booking__head">
      <div>
        <p class="eyebrow eyebrow--plain">RESERVATION</p>
        <h3 class="booking__title display">来店里坐坐</h3>
      </div>
      <span class="booking__free">预约免费</span>
    </div>

    <div class="booking__grid">
      <div class="field booking__full">
        <label class="field__label" for="booking-store">选择门店</label>
        <select
          id="booking-store"
          v-model="form.storeId"
          class="select"
          :class="{ 'input--error': touched.storeId && errors.storeId }"
          @blur="touch('storeId')"
        >
          <option v-for="store in stores" :key="store.id" :value="store.id">
            {{ store.city }} · {{ store.name }}（{{ store.hours }}）
          </option>
        </select>
        <span v-if="touched.storeId && errors.storeId" class="error-text">{{ errors.storeId }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="booking-date">到店日期</label>
        <input
          id="booking-date"
          v-model.lazy="form.date"
          class="input"
          :class="{ 'input--error': touched.date && errors.date }"
          type="date"
          :min="todayISO()"
          :max="maxDate"
          @change="touch('date')"
        />
        <span v-if="touched.date && errors.date" class="error-text">{{ errors.date }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="booking-time">到店时间</label>
        <select
          id="booking-time"
          v-model="form.time"
          class="select"
          :class="{ 'input--error': touched.time && errors.time }"
          @blur="touch('time')"
        >
          <option v-for="slot in slots" :key="slot" :value="slot">{{ slot }}</option>
        </select>
        <span v-if="touched.time && errors.time" class="error-text">{{ errors.time }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="booking-name">怎么称呼</label>
        <input
          id="booking-name"
          v-model.trim="form.name"
          class="input"
          :class="{ 'input--error': touched.name && errors.name }"
          type="text"
          placeholder="例如：林小姐"
          autocomplete="name"
          @blur="touch('name')"
        />
        <span v-if="touched.name && errors.name" class="error-text">{{ errors.name }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="booking-phone">手机号码</label>
        <input
          id="booking-phone"
          v-model.trim="form.phone"
          class="input"
          :class="{ 'input--error': touched.phone && errors.phone }"
          type="tel"
          placeholder="用于接收预约确认"
          autocomplete="tel"
          inputmode="numeric"
          @blur="touch('phone')"
        />
        <span v-if="touched.phone && errors.phone" class="error-text">{{ errors.phone }}</span>
      </div>

      <div class="field">
        <label class="field__label" for="booking-guests">人数</label>
        <select
          id="booking-guests"
          v-model.number="form.guests"
          class="select"
          :class="{ 'input--error': touched.guests && errors.guests }"
          @change="touch('guests')"
        >
          <option v-for="n in 8" :key="n" :value="n">{{ n }} 人</option>
        </select>
        <span v-if="touched.guests && errors.guests" class="error-text">{{ errors.guests }}</span>
      </div>

      <div class="field booking__full">
        <label class="field__label" for="booking-note">
          备注
          <span class="field__hint">选填</span>
        </label>
        <textarea
          id="booking-note"
          v-model.lazy="form.note"
          class="textarea"
          placeholder="需要靠窗的位置、带宠物、生日……都可以告诉我们"
        ></textarea>
      </div>
    </div>

    <label class="booking__agree">
      <input v-model="form.agreement" type="checkbox" @change="touch('agreement')" />
      <span class="booking__check"><BaseIcon name="check" :size="10" /></span>
      <span>我已阅读并同意《到店预约须知》，迟到 20 分钟将释放座位。</span>
    </label>
    <span v-if="touched.agreement && errors.agreement" class="error-text booking__error">
      {{ errors.agreement }}
    </span>

    <button class="btn btn--block booking__submit" type="submit" :disabled="!isValid || submitting">
      {{ submitting ? '正在提交预约…' : '提交预约' }}
      <BaseIcon name="arrow-right" :size="15" />
    </button>
    <p class="booking__tip">
      提交后，我们会在 30 分钟内通过短信确认。临时来不了也没关系，提前取消即可。
    </p>
  </form>
</template>

<style scoped>
.booking {
  padding: 27px;
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.booking__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--line);
}

.booking__title {
  margin-top: 7px;
  font-size: 30px;
}

.booking__free {
  padding: 5px 10px;
  border: 1px solid rgba(179, 95, 56, 0.35);
  border-radius: 999px;
  color: var(--clay);
  font-size: 8px;
}

.booking__grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  padding: 21px 0;
}

.booking__full {
  grid-column: 1 / -1;
}

.booking__agree {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.6;
  cursor: pointer;
}

.booking__agree input {
  position: absolute;
  opacity: 0;
}

.booking__check {
  display: grid;
  place-items: center;
  width: 15px;
  height: 15px;
  margin-top: 1px;
  flex: none;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  color: transparent;
  transition:
    color 0.2s ease,
    background 0.2s ease,
    border-color 0.2s ease;
}

.booking__agree input:checked + .booking__check {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.booking__error {
  display: block;
  margin-top: 5px;
}

.booking__submit {
  margin-top: 19px;
}

.booking__tip {
  margin-top: 10px;
  color: var(--muted);
  font-size: 8px;
  line-height: 1.7;
  text-align: center;
}

@media (max-width: 520px) {
  .booking {
    padding: 20px;
  }

  .booking__grid {
    grid-template-columns: 1fr;
  }
}
</style>

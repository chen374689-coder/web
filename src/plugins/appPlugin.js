import { reveal } from '@/directives/reveal'
import { formatPrice } from '@/utils/format'

/**
 * 一个最小的 Vue 插件：
 * 1. 全局注册 v-reveal 指令；
 * 2. 注入品牌信息，任何后代组件都能用 inject('brand') 读取；
 * 3. 挂载 $money 过滤器式的全局方法，便于模板中使用。
 */
export default {
  install(app) {
    app.directive('reveal', reveal)
    app.provide('brand', {
      name: '山野咖啡',
      en: 'SAN WILD COFFEE',
      slogan: '把山野的风，装进一杯咖啡。',
      founded: 2021,
      email: 'hello@sanwild.coffee',
    })
    app.config.globalProperties.$money = formatPrice
  },
}

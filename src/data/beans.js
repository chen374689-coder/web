import beansImg from '@/assets/images/beans.jpg'
import beansBag from '@/assets/images/beans-bag.jpg'
import espresso from '@/assets/images/espresso.jpg'
import coffeeTable from '@/assets/images/coffee-table.jpg'
import latteArt from '@/assets/images/latte-art.jpg'

export const processes = ['全部', '水洗', '日晒', '厌氧']

export const beans = [
  {
    id: 'yirgacheffe',
    name: '耶加雪菲',
    en: 'YIRGACHEFFE',
    country: '埃塞俄比亚',
    region: 'Gedeo · 耶加雪菲',
    altitude: '1,900 – 2,200m',
    process: '水洗',
    roast: '浅烘',
    score: 88,
    price: 128,
    weight: '200g',
    image: beansImg,
    accent: '#c7a26a',
    notes: ['茉莉', '柠檬', '红茶'],
    flavor: [
      { label: '花香', value: 92 },
      { label: '酸质', value: 78 },
      { label: '甜感', value: 64 },
      { label: '醇厚', value: 42 },
    ],
    story:
      '它来自埃塞俄比亚南部的高海拔小农合作社。清晨的雾气、缓慢的成熟期，让咖啡樱桃把花香和柑橘酸牢牢锁在果肉里。我们喜欢在上午喝它，像给一天开一扇窗。',
    brew: { ratio: '1 : 16', temp: '92°C', grind: '中细', time: '2:30' },
    pairing: '巴斯克芝士 / 可颂',
  },
  {
    id: 'huila',
    name: '慧兰',
    en: 'HUILA',
    country: '哥伦比亚',
    region: 'Huila · 慧兰',
    altitude: '1,700 – 1,900m',
    process: '水洗',
    roast: '中浅烘',
    score: 86,
    price: 118,
    weight: '200g',
    image: beansBag,
    accent: '#a86b48',
    notes: ['焦糖', '碧根果', '可可'],
    flavor: [
      { label: '花香', value: 46 },
      { label: '酸质', value: 58 },
      { label: '甜感', value: 82 },
      { label: '醇厚', value: 72 },
    ],
    story:
      '慧兰产区的咖啡经常带着一种“刚烤好的坚果”气息。处理厂会把采摘后的果实放在遮阴棚里缓慢干燥，让甜感更加完整。它是我们最常做冷萃的一款豆子。',
    brew: { ratio: '1 : 15', temp: '93°C', grind: '中细', time: '2:20' },
    pairing: '黄油可颂 / 栗子焙茶',
  },
  {
    id: 'baoshan',
    name: '保山',
    en: 'BAOSHAN',
    country: '中国 · 云南',
    region: '保山 · 潞江坝',
    altitude: '1,400 – 1,700m',
    process: '日晒',
    roast: '中烘',
    score: 84,
    price: 98,
    weight: '200g',
    image: espresso,
    accent: '#9d5635',
    notes: ['红糖', '柑橘', '黑巧'],
    flavor: [
      { label: '花香', value: 38 },
      { label: '酸质', value: 52 },
      { label: '甜感', value: 78 },
      { label: '醇厚', value: 80 },
    ],
    story:
      '潞江坝的日照很长，咖啡 cherry 在枝头慢慢积累糖分。日晒处理带来更饱满的果肉感，也让它和牛奶相处得格外好。这是山野的第一支“日常豆”。',
    brew: { ratio: '1 : 15', temp: '93°C', grind: '中细', time: '2:20' },
    pairing: '桂花燕麦拿铁 / 可颂',
  },
  {
    id: 'nyeri',
    name: '涅里',
    en: 'NYERI',
    country: '肯尼亚',
    region: 'Nyeri · 涅里',
    altitude: '1,650 – 1,850m',
    process: '水洗',
    roast: '浅烘',
    score: 89,
    price: 138,
    weight: '200g',
    image: coffeeTable,
    accent: '#8e3e34',
    notes: ['黑加仑', '乌梅', '番茄'],
    flavor: [
      { label: '花香', value: 58 },
      { label: '酸质', value: 94 },
      { label: '甜感', value: 70 },
      { label: '醇厚', value: 62 },
    ],
    story:
      '肯尼亚咖啡的酸质总是很有存在感。涅里的 SL28 品种在杯中像一颗熟透的黑加仑，明亮、直接，又有一点番茄的鲜。适合在午后需要清醒的时候喝。',
    brew: { ratio: '1 : 16', temp: '92°C', grind: '中细', time: '2:30' },
    pairing: '青梅气泡美式 / 巴斯克',
  },
  {
    id: 'panama',
    name: '翡翠庄园',
    en: 'ESMERALDA',
    country: '巴拿马',
    region: 'Boquete · 翡翠庄园',
    altitude: '1,600 – 1,800m',
    process: '厌氧',
    roast: '浅烘',
    score: 92,
    price: 268,
    weight: '100g',
    image: latteArt,
    accent: '#5d725a',
    notes: ['白花', '佛手柑', '蜂蜜'],
    flavor: [
      { label: '花香', value: 98 },
      { label: '酸质', value: 72 },
      { label: '甜感', value: 88 },
      { label: '醇厚', value: 50 },
    ],
    story:
      '这是一支会被记住很久的豆子。厌氧发酵让白花与蜂蜜的香气更加立体，冷却后甚至有一点荔枝。因为产量很少，我们只在周末的手冲吧台供应。',
    brew: { ratio: '1 : 17', temp: '91°C', grind: '中细', time: '2:40' },
    pairing: '纯饮 / 巴斯克',
  },
]

export const beanMap = Object.fromEntries(beans.map((bean) => [bean.id, bean]))

export function findBean(id) {
  return beanMap[id] ?? null
}

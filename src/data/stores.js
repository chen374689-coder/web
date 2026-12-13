import barista from '@/assets/images/barista.jpg'
import coffeeShop from '@/assets/images/coffee-shop.jpg'
import cafeInterior from '@/assets/images/cafe-interior.jpg'

export const stores = [
  {
    id: 'tianmuli',
    name: '天目里店',
    en: 'TIANMU LI',
    city: '杭州',
    address: '西湖区天目山路 398 号 · 天目里 1F',
    hours: '08:00 – 21:00',
    openHour: 8,
    closeHour: 21,
    phone: '0571-8888 1024',
    image: cafeInterior,
    tags: ['手冲吧台', '宠物友好', '户外座位'],
    note: '在树影和书页之间，喝一杯慢慢变的咖啡。',
    x: 63,
    y: 39,
  },
  {
    id: 'wukang',
    name: '武康路店',
    en: 'WUKANG ROAD',
    city: '上海',
    address: '徐汇区武康路 376 号 · 梧桐树下',
    hours: '09:00 – 20:00',
    openHour: 9,
    closeHour: 20,
    phone: '021-6666 7788',
    image: barista,
    tags: ['自家烘焙', '露台', '黑胶唱片'],
    note: '一间藏在梧桐树下的老房子，适合把下午坐得很长。',
    x: 44,
    y: 56,
  },
  {
    id: 'yulin',
    name: '玉林店',
    en: 'YULIN',
    city: '成都',
    address: '武侯区玉林西路 18 号 · 玉林菜市场旁',
    hours: '10:00 – 22:00',
    openHour: 10,
    closeHour: 22,
    phone: '028-8888 3366',
    image: coffeeShop,
    tags: ['特调实验室', '夜间营业', '街角座位'],
    note: '菜市场收摊之后，我们开始做一点不太一样的咖啡。',
    x: 28,
    y: 34,
  },
]

export const storeMap = Object.fromEntries(stores.map((store) => [store.id, store]))

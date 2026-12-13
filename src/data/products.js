import coldBrew from '@/assets/images/cold-brew.jpg'
import lemonade from '@/assets/images/coffee-cups.jpg'
import flatWhite from '@/assets/images/flat-white.jpg'
import latteCup from '@/assets/images/latte-cup.jpg'
import coffeeTable from '@/assets/images/coffee-table.jpg'
import espresso from '@/assets/images/espresso.jpg'
import matcha from '@/assets/images/matcha.jpg'
import cake from '@/assets/images/cake.jpg'
import croissant from '@/assets/images/croissant.jpg'
import latteArt from '@/assets/images/latte-art.jpg'

export const categories = [
  { id: 'all', label: '全部', en: 'ALL' },
  { id: 'black', label: '黑咖', en: 'BLACK' },
  { id: 'milk', label: '奶咖', en: 'MILK' },
  { id: 'special', label: '特调', en: 'SPECIAL' },
  { id: 'pour', label: '手冲', en: 'POUR OVER' },
  { id: 'other', label: '非咖啡', en: 'OTHERS' },
  { id: 'bakery', label: '甜点', en: 'BAKERY' },
]

function drinkOptions({ largeDelta = 4, allowHot = true, sugar = true, extras = true } = {}) {
  const groups = [
    {
      key: 'size',
      label: '杯型',
      multiple: false,
      choices: [
        { id: 'standard', label: '标准杯', note: '360ml', delta: 0 },
        { id: 'large', label: '大杯', note: '480ml', delta: largeDelta },
      ],
    },
    {
      key: 'temp',
      label: '温度',
      multiple: false,
      choices: allowHot
        ? [
            { id: 'iced', label: '冰', note: '默认少冰', delta: 0 },
            { id: 'hot', label: '热', note: '65°C', delta: 0 },
          ]
        : [{ id: 'iced', label: '冰', note: '仅冷饮', delta: 0 }],
    },
  ]

  if (sugar) {
    groups.push({
      key: 'sugar',
      label: '甜度',
      multiple: false,
      choices: [
        { id: 'none', label: '不另外加糖', delta: 0 },
        { id: 'light', label: '微甜', delta: 0 },
        { id: 'standard', label: '标准', delta: 0 },
      ],
    })
  }

  if (extras) {
    groups.push({
      key: 'extras',
      label: '加料',
      multiple: true,
      choices: [
        { id: 'shot', label: '加一份浓缩', delta: 6 },
        { id: 'oat', label: '换燕麦奶', delta: 5 },
        { id: 'salt', label: '海盐奶盖', delta: 6 },
      ],
    })
  }

  return groups
}

export const products = [
  {
    id: 'cloud-cold-brew',
    name: '云雾冷萃',
    en: 'CLOUD COLD BREW',
    category: 'black',
    price: 32,
    image: coldBrew,
    alt: '冰块与冷萃咖啡',
    flavor: ['黑巧', '烤榛子', '红糖'],
    description: '云南保山日晒豆，慢萃 16 小时。入口是可可与坚果，尾韵带一点红糖的甜。',
    detail: '我们只用当天现磨的单一产地豆。冷萃液经过两次过滤，口感干净，冰块也由同款咖啡制成，融化后不会稀释风味。',
    roast: '中烘',
    caffeine: '偏高',
    serving: 'drink',
    badge: '招牌',
    options: drinkOptions(),
    available: true,
  },
  {
    id: 'plum-sparkling',
    name: '青梅气泡美式',
    en: 'PLUM SPARKLING',
    category: 'special',
    price: 30,
    image: lemonade,
    alt: '清爽的气泡饮品',
    flavor: ['青梅', '黑加仑', '气泡'],
    description: '肯尼亚冷萃打底，加入手熬青梅糖浆与苏打。酸得明亮，像一场初秋的雨。',
    detail: '青梅来自临安，去核后与黄冰糖低温腌制 21 天。每一杯只加 20ml，足以让咖啡的莓果调性更清晰。',
    roast: '浅烘',
    caffeine: '中等',
    serving: 'drink',
    badge: '季节限定',
    options: drinkOptions({ allowHot: false, sugar: false }),
    available: true,
  },
  {
    id: 'mountain-pepper-latte',
    name: '山胡椒拿铁',
    en: 'MOUNTAIN PEPPER LATTE',
    category: 'milk',
    price: 36,
    image: flatWhite,
    alt: '拉花拿铁',
    flavor: ['佛手柑', '白花', '蜂蜜'],
    description: '埃塞俄比亚日晒浓缩与鲜奶相遇，杯口擦一点山胡椒。清亮的花香之后，是极轻的麻。',
    detail: '山胡椒来自贵州雷山，只用现磨果皮轻擦杯口，不直接入杯，香气像一阵山风。',
    roast: '浅中烘',
    caffeine: '中等',
    serving: 'drink',
    badge: '编辑推荐',
    options: drinkOptions(),
    available: true,
  },
  {
    id: 'osmanthus-oat-latte',
    name: '桂花燕麦拿铁',
    en: 'OSMANTHUS OAT LATTE',
    category: 'milk',
    price: 34,
    image: latteCup,
    alt: '奶咖与桂花',
    flavor: ['桂花', '燕麦', '焦糖'],
    description: '秋天该有的味道。自制桂花蜜、燕麦奶与中深烘浓缩，温柔但不甜腻。',
    detail: '桂花蜜由每年九月的金桂腌制，静置两周后才使用。默认微甜，也可以选择完全不另外加糖。',
    roast: '中深烘',
    caffeine: '中等',
    serving: 'drink',
    options: drinkOptions(),
    available: true,
  },
  {
    id: 'yirgacheffe-pour-over',
    name: '手冲 · 耶加雪菲',
    en: 'YIRGACHEFFE V60',
    category: 'pour',
    price: 42,
    image: coffeeTable,
    alt: '手冲咖啡与咖啡豆',
    flavor: ['茉莉', '柠檬', '红茶'],
    description: '水洗处理，浅烘。像一杯带着花香的柠檬红茶，适合第一次认真喝手冲的人。',
    detail: '15g 粉，225g 水，92°C，三段注水。建议先闻干香，再小口啜吸，感受温度下降后的层次变化。',
    roast: '浅烘',
    caffeine: '中等',
    serving: 'pour',
    badge: '豆单同款',
    options: [
      {
        key: 'size',
        label: '分享方式',
        multiple: false,
        choices: [
          { id: 'single', label: '单人份', note: '225ml', delta: 0 },
          { id: 'share', label: '双人分享', note: '450ml', delta: 16 },
        ],
      },
    ],
    available: true,
  },
  {
    id: 'huila-pour-over',
    name: '手冲 · 慧兰',
    en: 'HUILA V60',
    category: 'pour',
    price: 38,
    image: espresso,
    alt: '咖啡杯与咖啡豆',
    flavor: ['焦糖', '碧根果', '可可'],
    description: '哥伦比亚水洗豆，中浅烘。圆润的坚果与焦糖甜感，是日常里最安心的一杯。',
    detail: '这款豆子也适合做冷萃。店里会随季节微调水温，让甜感始终排在酸质前面。',
    roast: '中浅烘',
    caffeine: '中等',
    serving: 'pour',
    options: [
      {
        key: 'size',
        label: '分享方式',
        multiple: false,
        choices: [
          { id: 'single', label: '单人份', note: '225ml', delta: 0 },
          { id: 'share', label: '双人分享', note: '450ml', delta: 12 },
        ],
      },
    ],
    available: true,
  },
  {
    id: 'chestnut-hojicha',
    name: '栗子焙茶拿铁',
    en: 'CHESTNUT HOJICHA',
    category: 'milk',
    price: 35,
    image: latteArt,
    alt: '桌边的奶咖',
    flavor: ['焙茶', '栗子', '奶油'],
    description: '深焙乌龙与栗子泥，加入少量浓缩。茶香厚实，尾韵有烤栗子的温暖。',
    detail: '栗子泥每天现做，保留细小颗粒。建议热饮，香气更完整。',
    roast: '深烘',
    caffeine: '偏低',
    serving: 'drink',
    options: drinkOptions({ allowHot: true }),
    available: true,
  },
  {
    id: 'matcha-hill',
    name: '抹茶山丘',
    en: 'MATCHA HILL',
    category: 'other',
    price: 32,
    image: matcha,
    alt: '抹茶拿铁',
    flavor: ['宇治抹茶', '海盐', '鲜奶'],
    description: '宇治抹茶现点现刷，顶部一层海盐奶盖。先喝奶盖，再搅拌，会得到两种完全不同的味道。',
    detail: '使用石臼研磨的宇治抹茶粉，茶筅手工点茶。不含咖啡，但同样适合慢慢喝。',
    roast: '—',
    caffeine: '低',
    serving: 'drink',
    options: drinkOptions({ sugar: true }),
    available: true,
  },
  {
    id: 'basque-cheesecake',
    name: '巴斯克芝士',
    en: 'BASQUE CHEESECAKE',
    category: 'bakery',
    price: 28,
    image: cake,
    alt: '莓果芝士蛋糕',
    flavor: ['芝士', '香草', '莓果'],
    description: '高温烤到表面微焦，中心保持半流心。配黑咖或手冲都很好。',
    detail: '每天上午十点出炉，冷藏两小时后风味最佳。含乳制品、鸡蛋与小麦。',
    roast: '—',
    caffeine: '无',
    serving: 'bakery',
    options: [],
    available: true,
  },
  {
    id: 'butter-croissant',
    name: '黄油可颂',
    en: 'BUTTER CROISSANT',
    category: 'bakery',
    price: 22,
    image: croissant,
    alt: '黄油可颂',
    flavor: ['黄油', '麦香', '蜂蜜'],
    description: '每天清晨现烤，27 层黄油酥皮。外层脆，里面柔软，掉渣是它的礼貌。',
    detail: '使用法国发酵黄油，低温长时间发酵。建议出炉两小时内食用。',
    roast: '—',
    caffeine: '无',
    serving: 'bakery',
    options: [],
    available: true,
  },
]

export const productMap = Object.fromEntries(products.map((item) => [item.id, item]))

export function findProduct(id) {
  return productMap[id] ?? null
}

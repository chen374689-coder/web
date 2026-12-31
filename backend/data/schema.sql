-- ============================================================
-- 山野咖啡 SAN WILD COFFEE · SQLite 数据库建表脚本
-- 文件：backend/data/schema.sql
-- 说明：由 JSON 数据存储迁移而来，支持商品目录与订单关系型存储
-- ============================================================

PRAGMA foreign_keys = ON;

-- 1. 商品分类表
CREATE TABLE IF NOT EXISTS categories (
  id         TEXT PRIMARY KEY,
  label      TEXT NOT NULL,
  en         TEXT NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0
);

-- 2. 商品与饮品表
CREATE TABLE IF NOT EXISTS products (
  id           TEXT PRIMARY KEY,
  name         TEXT NOT NULL,
  en           TEXT NOT NULL,
  category_id  TEXT NOT NULL REFERENCES categories(id),
  price        INTEGER NOT NULL,
  image        TEXT NOT NULL,
  alt          TEXT NOT NULL DEFAULT '',
  flavor_json  TEXT NOT NULL DEFAULT '[]',
  description  TEXT NOT NULL DEFAULT '',
  detail       TEXT NOT NULL DEFAULT '',
  roast        TEXT NOT NULL DEFAULT '',
  caffeine     TEXT NOT NULL DEFAULT '',
  serving      TEXT NOT NULL DEFAULT 'drink',
  badge        TEXT NOT NULL DEFAULT '',
  options_json TEXT NOT NULL DEFAULT '[]',
  available    INTEGER NOT NULL DEFAULT 1,
  sort_order   INTEGER NOT NULL DEFAULT 0
);

-- 3. 单一产地咖啡豆表
CREATE TABLE IF NOT EXISTS beans (
  id          TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  en          TEXT NOT NULL,
  country     TEXT NOT NULL,
  region      TEXT NOT NULL,
  altitude    TEXT NOT NULL,
  process     TEXT NOT NULL,
  roast       TEXT NOT NULL,
  score       INTEGER NOT NULL,
  price       INTEGER NOT NULL,
  weight      TEXT NOT NULL,
  image       TEXT NOT NULL,
  accent      TEXT NOT NULL,
  notes_json  TEXT NOT NULL DEFAULT '[]',
  flavor_json TEXT NOT NULL DEFAULT '[]',
  story       TEXT NOT NULL,
  brew_json   TEXT NOT NULL DEFAULT '{}',
  pairing     TEXT NOT NULL DEFAULT '',
  sort_order  INTEGER NOT NULL DEFAULT 0
);

-- 4. 门店表
CREATE TABLE IF NOT EXISTS stores (
  id         TEXT PRIMARY KEY,
  name       TEXT NOT NULL,
  en         TEXT NOT NULL,
  city       TEXT NOT NULL,
  address    TEXT NOT NULL,
  hours      TEXT NOT NULL,
  open_hour  INTEGER NOT NULL,
  close_hour INTEGER NOT NULL,
  phone      TEXT NOT NULL,
  image      TEXT NOT NULL,
  tags_json  TEXT NOT NULL DEFAULT '[]',
  note       TEXT NOT NULL DEFAULT '',
  x          REAL NOT NULL,
  y          REAL NOT NULL,
  sort_order INTEGER NOT NULL DEFAULT 0
);

-- 5. 订单主表
CREATE TABLE IF NOT EXISTS orders (
  order_no            TEXT PRIMARY KEY,
  status              TEXT NOT NULL DEFAULT 'preparing',
  status_text         TEXT NOT NULL DEFAULT '制作中',
  count               INTEGER NOT NULL,
  subtotal            INTEGER NOT NULL,
  discount            INTEGER NOT NULL DEFAULT 0,
  total               INTEGER NOT NULL,
  coupon              TEXT NOT NULL DEFAULT '',
  store_id            TEXT NOT NULL REFERENCES stores(id),
  store_snapshot_json TEXT NOT NULL,
  pickup_time         TEXT NOT NULL,
  customer_name       TEXT NOT NULL,
  customer_phone      TEXT NOT NULL,
  note                TEXT NOT NULL DEFAULT '',
  payment             TEXT NOT NULL DEFAULT '到店支付',
  order_date          TEXT NOT NULL,
  created_at          TEXT NOT NULL
);

-- 6. 订单明细表（与 orders 一对多关联）
CREATE TABLE IF NOT EXISTS order_items (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  order_no       TEXT NOT NULL REFERENCES orders(order_no) ON DELETE CASCADE,
  item_signature TEXT NOT NULL,
  product_id     TEXT NOT NULL,
  name           TEXT NOT NULL,
  en             TEXT NOT NULL,
  image          TEXT NOT NULL,
  base_price     INTEGER NOT NULL,
  unit_price     INTEGER NOT NULL,
  qty            INTEGER NOT NULL,
  options_json   TEXT NOT NULL DEFAULT '[]'
);

-- 7. 门店预约表
CREATE TABLE IF NOT EXISTS bookings (
  booking_no     TEXT PRIMARY KEY,
  store_id       TEXT NOT NULL REFERENCES stores(id),
  store_name     TEXT NOT NULL,
  booking_date   TEXT NOT NULL,
  booking_time   TEXT NOT NULL,
  guests         INTEGER NOT NULL DEFAULT 2,
  customer_name  TEXT NOT NULL,
  customer_phone TEXT NOT NULL,
  note           TEXT NOT NULL DEFAULT '',
  status         TEXT NOT NULL DEFAULT 'confirmed',
  created_at     TEXT NOT NULL
);

-- 8. 用户行为漏斗埋点表（ODS 层）
CREATE TABLE IF NOT EXISTS user_events (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id  TEXT NOT NULL,
  event_type  TEXT NOT NULL,
  page        TEXT NOT NULL DEFAULT '',
  product_id  TEXT NOT NULL DEFAULT '',
  store_id    TEXT NOT NULL DEFAULT '',
  meta_json   TEXT NOT NULL DEFAULT '{}',
  created_at  TEXT NOT NULL
);

-- 9. Apriori 商品关联规则表（ADS 层）
CREATE TABLE IF NOT EXISTS analytics_association_rules (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  antecedent_id   TEXT NOT NULL,
  antecedent_name TEXT NOT NULL,
  consequent_id   TEXT NOT NULL,
  consequent_name TEXT NOT NULL,
  co_count        INTEGER NOT NULL,
  support         REAL NOT NULL,
  confidence      REAL NOT NULL,
  lift            REAL NOT NULL,
  updated_at      TEXT NOT NULL
);

-- 10. RFM 客户价值分群表（ADS 层）
CREATE TABLE IF NOT EXISTS analytics_rfm_segments (
  segment_key      TEXT PRIMARY KEY,
  segment_label    TEXT NOT NULL,
  description      TEXT NOT NULL,
  customer_count   INTEGER NOT NULL,
  customer_share   REAL NOT NULL,
  total_revenue    INTEGER NOT NULL,
  avg_monetary     REAL NOT NULL,
  avg_frequency    REAL NOT NULL,
  avg_recency_days REAL NOT NULL,
  suggested_action TEXT NOT NULL,
  updated_at       TEXT NOT NULL
);

-- 11. 离线数仓 ETL 元信息表
CREATE TABLE IF NOT EXISTS analytics_meta (
  key        TEXT PRIMARY KEY,
  value_json TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

-- 常用查询索引
CREATE INDEX IF NOT EXISTS idx_products_category        ON products(category_id, sort_order);
CREATE INDEX IF NOT EXISTS idx_orders_created_at        ON orders(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_orders_phone             ON orders(customer_phone);
CREATE INDEX IF NOT EXISTS idx_order_items_no           ON order_items(order_no);
CREATE INDEX IF NOT EXISTS idx_orders_store_created     ON orders(store_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_order_items_product      ON order_items(product_id);
CREATE INDEX IF NOT EXISTS idx_bookings_store_created   ON bookings(store_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_bookings_phone           ON bookings(customer_phone);
CREATE INDEX IF NOT EXISTS idx_user_events_type_created ON user_events(event_type, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_user_events_session      ON user_events(session_id, event_type);
CREATE INDEX IF NOT EXISTS idx_user_events_store_time   ON user_events(store_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_assoc_rules_antecedent   ON analytics_association_rules(antecedent_id, lift DESC);

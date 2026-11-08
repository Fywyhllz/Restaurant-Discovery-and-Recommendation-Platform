-- ============================================================
-- 5003 Restaurant Discovery & Recommendation Platform
-- 最终数据库 Schema（PostgreSQL）—— 全 11 张表
-- 数据文件：5003数据/output/*.csv（见各表注释）
--
-- 本次修正：
--   ① 数据库类型：PostgreSQL（本脚本）
--   ② 类型修正：字符串主键统一声明为 VARCHAR（rest_id/review_id/user_id），
--      不再出现“声明 INT 却存字符串”的错位；所有 FK 类型与父表主键一致。
--      主键沿用原始 ID（StoreId/reviewerId/uuid），与 docx 的 INT 主键有差异，
--      已在报告说明，见 er_diagram.md。
--   ③ 日期统一：created_at 为标准 TIMESTAMP 'YYYY-MM-DD HH:MM:SS'
--      （源 CSV 已是该格式，直接导入即可，无需再改）。
--   favorite / menu_item 源数据无对应字段 → 建为空表（保持与 docx 结构一致，不编造数据）。
-- ============================================================

-- ---------- 建库（本地开发一次执行即可） ----------
-- CREATE DATABASE restaurant5003 ENCODING 'UTF8';

-- ---------- 1. cuisine（菜系） ----------
-- 来源：output/cuisine.csv（FoodType 归并为 8 大类）
CREATE TABLE cuisine (
    cuisine_id   SMALLINT     PRIMARY KEY,
    cuisine_name VARCHAR(100) NOT NULL UNIQUE
);

-- ---------- 2. restaurant（餐厅·父表） ----------
-- 来源：output/restaurant.csv
--   rating 导入时先读取源数据，导入完成后统一按 review 均分重算；无评论为 NULL
--   description 由 rest_name+address+district+cuisine 汇总生成
CREATE TABLE restaurant (
    rest_id     VARCHAR(8)   PRIMARY KEY,          -- 原始 StoreId
    rest_name   VARCHAR(120) NOT NULL,             -- CompleteStoreName
    address     VARCHAR(255),                      -- Location（含逗号，导入用 CSV 格式）
    district    VARCHAR(50),                       -- 由地址关键词提取
    price_range VARCHAR(50),                       -- 源数据无，留空
    rating      NUMERIC(3,2),                      -- 平均评分 1.0~5.0，可空
    description TEXT
);

-- ---------- 3. serves（餐厅-菜系，docx 的 RestaurantCuisine） ----------
-- 来源：output/serves.csv（当前 1 餐厅 1 菜系；schema 仍按 N:M 设计）
CREATE TABLE serves (
    rest_id    VARCHAR(8) NOT NULL REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    cuisine_id SMALLINT   NOT NULL REFERENCES cuisine(cuisine_id)   ON DELETE CASCADE,
    PRIMARY KEY (rest_id, cuisine_id)
);

-- ---------- 4. users（用户，docx 的 User 表） ----------
-- 来源：output/user.csv
--   注意：docx 表名“User”在 PostgreSQL 是保留字，故用 users。
--   user_name/email/pin_number 为合成值（源数据只有 reviewerId）。
CREATE TABLE users (
    user_id     VARCHAR(20)  PRIMARY KEY,          -- 原始 reviewerId
    user_name   VARCHAR(100) NOT NULL,             -- 'user_'+reviewerId
    email       VARCHAR(200) NOT NULL UNIQUE,      -- reviewerId+'@example.com'
    pin_number  VARCHAR(255),                       -- 4 位随机数字
    created_at  TIMESTAMP                          -- 该用户首条评论时间
);

-- ---------- 5. review（评论） ----------
-- 来源：output/review.csv
CREATE TABLE review (
    review_id  VARCHAR(40) PRIMARY KEY,            -- 原始 uuid
    user_id    VARCHAR(20) NOT NULL REFERENCES users(user_id)      ON DELETE CASCADE,
    rest_id    VARCHAR(8)  NOT NULL REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    rating     SMALLINT    NOT NULL CHECK (rating BETWEEN 1 AND 5), -- overall
    comment    TEXT,                                -- 评论文本
    created_at TIMESTAMP,
    spend_per_person NUMERIC(10,2) CHECK (spend_per_person > 0 AND spend_per_person <= 100000),
    recommended_dishes VARCHAR(500)
);

-- ---------- 6. user_preference（用户偏好，docx 的 UserPreference） ----------
-- 来源：output/user_preference.csv
--   preference_score = 该用户对该菜系的真实平均评分（1~5）
--   review_count 为补充证据列（非 docx 必需，可删）
CREATE TABLE user_preference (
    user_id          VARCHAR(20) NOT NULL REFERENCES users(user_id)      ON DELETE CASCADE,
    cuisine_id       SMALLINT    NOT NULL REFERENCES cuisine(cuisine_id) ON DELETE CASCADE,
    preference_score NUMERIC(3,2),
    review_count     INTEGER,
    PRIMARY KEY (user_id, cuisine_id)
);

-- ---------- 7~9. ISA 子表（部分特化；属性列源数据无，全部为 NULL） ----------
-- 来源：output/fine_dining.csv / cafe.csv / fast_food.csv
CREATE TABLE fine_dining (
    rest_id         VARCHAR(8)   PRIMARY KEY REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    dining_view     VARCHAR(100),
    has_appointment BOOLEAN
);

CREATE TABLE cafe (
    rest_id      VARCHAR(8) PRIMARY KEY REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    has_wifi     BOOLEAN,
    pet_friendly BOOLEAN
);

CREATE TABLE fast_food (
    rest_id      VARCHAR(8) PRIMARY KEY REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    prep_time    SMALLINT,
    self_service BOOLEAN
);

-- ---------- 10. favorite（收藏；源数据无收藏字段 → 空表，保持与 docx 结构一致） ----------
CREATE TABLE favorite (
    user_id    VARCHAR(20) NOT NULL REFERENCES users(user_id)      ON DELETE CASCADE,
    rest_id    VARCHAR(8)  NOT NULL REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    created_at TIMESTAMP,
    PRIMARY KEY (user_id, rest_id)
);

-- ---------- 11. menu_item（docx 的 MenuItem；源数据无菜单字段 → 空表） ----------
CREATE TABLE menu_item (
    item_id   SERIAL       PRIMARY KEY,
    rest_id   VARCHAR(8)   NOT NULL REFERENCES restaurant(rest_id) ON DELETE CASCADE,
    item_name VARCHAR(150) NOT NULL,
    category  VARCHAR(100),
    price     DECIMAL(10,2)
);

-- ---------- 常用索引（FK 列） ----------
CREATE INDEX idx_serves_cuisine   ON serves(cuisine_id);
CREATE INDEX idx_review_user      ON review(user_id);
CREATE INDEX idx_review_rest      ON review(rest_id);
CREATE INDEX idx_pref_cuisine     ON user_preference(cuisine_id);

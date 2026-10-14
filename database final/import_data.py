# -*- coding: utf-8 -*-
"""
5003 项目 —— PostgreSQL 数据导入脚本
用法：
  1) 先建库并建表：psql -U postgres -f schema_postgresql.sql
     （或把 schema_postgresql.sql 里 CREATE DATABASE 那行打开，再用 psql 执行）
  2) pip install psycopg2-binary
  3) python import_data.py
依赖：psycopg2（COPY 走流式，快，且正确解析地址/评论里的逗号）
"""
import os
import psycopg2
from psycopg2 import sql

# ---------- 本地统一配置（第 2 项交付：连接信息） ----------
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'restaurant5003',
    'user': 'postgres',
    'password': '761014',
}

DATA_DIR = r'C:\Users\胡欣悦\Desktop\5003\5003数据\output'

# 导入顺序严格按外键依赖：先父后子
TABLES = [
    ('cuisine',          'cuisine.csv'),
    ('restaurant',       'restaurant.csv'),
    ('users',            'user.csv'),
    ('serves',           'serves.csv'),
    ('review',           'review.csv'),
    ('user_preference',  'user_preference.csv'),
    ('fine_dining',      'fine_dining.csv'),
    ('cafe',             'cafe.csv'),
    ('fast_food',        'fast_food.csv'),
]


def import_table(cur, table, filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        print(f'  [跳过] 找不到 {path}')
        return
    # utf-8-sig 读取可去掉 BOM；COPY ... NULL '' 把空串当作 NULL
    with open(path, 'r', encoding='utf-8-sig', newline='') as fh:
        cur.copy_expert(
            sql.SQL("COPY {} FROM STDIN WITH (FORMAT CSV, HEADER true, NULL '')")
                .format(sql.Identifier(table)),
            fh,
        )
    cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
    print(f'  {table:16s} <- {filename:24s} 行数 {cur.fetchone()[0]:,}')


def main():
    conn = psycopg2.connect(**DB_CONFIG)
    conn.autocommit = False
    cur = conn.cursor()
    try:
        for table, filename in TABLES:
            import_table(cur, table, filename)
        conn.commit()
        print('\n全部导入完成')
    except Exception as e:
        conn.rollback()
        print('\n导入失败，已回滚')
        print(type(e).__name__, e)
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    main()

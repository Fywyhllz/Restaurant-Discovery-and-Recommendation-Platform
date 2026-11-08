# -*- coding: utf-8 -*-
"""导入最终 CSV；先在目标空库执行 schema_postgresql.sql。
从项目根目录运行 python database/import_data.py；连接使用 PG* 或 DATABASE_URL。
不要重复导入已有数据的表。任何失败整体回滚。
"""
import os
import csv
import psycopg2
from psycopg2 import sql

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app.db_config import connect_database

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'data',
    'output'
)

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
        raise FileNotFoundError(path)
    # utf-8-sig 读取可去掉 BOM；COPY ... NULL '' 把空串当作 NULL
    with open(path, 'r', encoding='utf-8-sig', newline='') as fh:
        columns = next(csv.reader(fh))
        fh.seek(0)
        cur.copy_expert(
            sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER true, NULL '')")
                .format(sql.Identifier(table), sql.SQL(',').join(map(sql.Identifier, columns))),
            fh,
        )
    cur.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table)))
    print(f'  {table:16s} <- {filename:24s} 行数 {cur.fetchone()[0]:,}')


def main():
    conn = connect_database()
    conn.autocommit = False
    cur = conn.cursor()
    try:
        for table, filename in TABLES:
            import_table(cur, table, filename)
        cur.execute((Path(__file__).resolve().parent / 'migrations/002_restaurant_ratings.sql').read_text())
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

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Optional
import uuid
import re

from fastapi import HTTPException
from psycopg2.extras import RealDictCursor

from ..db_config import connect_database
from .interface import DatabaseInterface


class PostgreSQLRepository(DatabaseInterface):
    """Final Group 2 schema adapter. Each operation owns its transaction/connection."""

    @contextmanager
    def _cursor(self):
        conn = connect_database()
        try:
            with conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    yield cur
        finally:
            conn.close()

    def _fetchall(self, query, params=()):
        with self._cursor() as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]

    def _fetchone(self, query, params=()):
        rows = self._fetchall(query, params)
        return rows[0] if rows else None

    def init_schema(self):
        # Managed explicitly by database/schema_postgresql.sql, never on app startup.
        pass

    def seed_if_empty(self):
        pass

    def close(self):
        pass

    def list_cuisines(self):
        return self._fetchall('SELECT * FROM cuisine ORDER BY cuisine_name')

    def list_districts(self):
        return [r['district'] for r in self._fetchall(
            "SELECT DISTINCT district FROM restaurant WHERE COALESCE(district, '') <> '' ORDER BY district")]

    # Aggregate each relationship separately to avoid multiplying review/favorite rows.
    BASE = """
        SELECT r.rest_id AS restaurant_id, r.rest_name AS restaurant_name,
               r.address, r.district, r.price_range AS price_level,
               rv.avg_rating, r.description,
               COALESCE(rv.review_count, 0) AS review_count,
               rv.avg_spend_per_person,
               COALESCE(rv.spend_report_count, 0) AS spend_report_count,
               COALESCE(f.favorite_count, 0) AS favorite_count,
               COALESCE(cs.cuisines, ARRAY[]::varchar[]) AS cuisines,
               COALESCE(cs.cuisine_ids, ARRAY[]::smallint[]) AS cuisine_ids,
               CASE WHEN fd.rest_id IS NOT NULL THEN 'fine_dining'
                    WHEN ca.rest_id IS NOT NULL THEN 'cafe'
                    WHEN ff.rest_id IS NOT NULL THEN 'fast_food'
                    ELSE 'general' END AS restaurant_type
        FROM restaurant r
        LEFT JOIN (SELECT rest_id, COUNT(*) AS review_count,
                          ROUND(AVG(rating),2) AS avg_rating,
                          ROUND(AVG(spend_per_person),2) AS avg_spend_per_person,
                          COUNT(spend_per_person) AS spend_report_count
                   FROM review GROUP BY rest_id) rv USING (rest_id)
        LEFT JOIN (SELECT rest_id, COUNT(*) AS favorite_count FROM favorite GROUP BY rest_id) f USING (rest_id)
        LEFT JOIN (SELECT s.rest_id, ARRAY_AGG(c.cuisine_name ORDER BY c.cuisine_id) AS cuisines,
                          ARRAY_AGG(c.cuisine_id ORDER BY c.cuisine_id) AS cuisine_ids
                   FROM serves s JOIN cuisine c USING (cuisine_id) GROUP BY s.rest_id) cs USING (rest_id)
        LEFT JOIN fine_dining fd USING (rest_id)
        LEFT JOIN cafe ca USING (rest_id)
        LEFT JOIN fast_food ff USING (rest_id)
    """

    # Fixed prior (3.5 stars, 20 reviews) reduces small-sample rating bias.
    # Log heat reaches 1 at 100 review/favorite actions and then stays capped.
    RANKING = """
        , ranked AS (
            SELECT candidates.*,
                CASE WHEN review_count > 0 THEN
                    (review_count * avg_rating + 20.0 * 3.5) / (review_count + 20.0) / 5.0
                    ELSE 0 END AS quality,
                LEAST(1.0, LN(1.0 + review_count + favorite_count) / LN(101.0)) AS popularity
            FROM candidates
        ), balanced AS (
            SELECT ranked.*, 0.8 * quality + 0.2 * popularity AS ranking_score
            FROM ranked
        )
    """

    @staticmethod
    def _normalize(rows):
        for row in rows:
            if re.search(r'[\u3400-\u9fff]', row.get('description') or ''):
                cuisines = ', '.join(row.get('cuisines') or [])
                district = row.get('district')
                row['description'] = (
                    f"A restaurant{' in ' + district if district else ''}"
                    f"{' serving ' + cuisines + ' cuisine' if cuisines else ''}."
                )
            if row.get('avg_rating') is not None:
                row['avg_rating'] = float(row['avg_rating'])
        return rows

    def search_restaurants(self, keyword='', cuisine_id=None, district='', price_level='',
                           restaurant_type='', limit=50, offset=0, sort='balanced', include_total=False):
        where, params = [], []
        if keyword:
            where.append('(r.rest_name ILIKE %s OR r.address ILIKE %s OR r.description ILIKE %s)')
            params.extend([f'%{keyword}%'] * 3)
        if cuisine_id is not None:
            where.append('EXISTS (SELECT 1 FROM serves s WHERE s.rest_id=r.rest_id AND s.cuisine_id=%s)')
            params.append(cuisine_id)
        if district:
            where.append('r.district=%s')
            params.append(district)
        if price_level:
            where.append('r.price_range=%s')
            params.append(price_level)
        tables = {'cafe': 'ca', 'fine_dining': 'fd', 'fast_food': 'ff'}
        if restaurant_type in tables:
            where.append(f'{tables[restaurant_type]}.rest_id IS NOT NULL')
        elif restaurant_type == 'general':
            where.append('ca.rest_id IS NULL AND fd.rest_id IS NULL AND ff.rest_id IS NULL')
        candidates = self.BASE + (' WHERE ' + ' AND '.join(where) if where else '')
        query = 'WITH candidates AS (' + candidates + ')' + self.RANKING
        primary = {
            'balanced': 'ranking_score DESC',
            'rating': 'avg_rating DESC NULLS LAST, ranking_score DESC',
            'reviews': 'review_count DESC, ranking_score DESC',
            'favorites': 'favorite_count DESC, ranking_score DESC',
        }
        if sort not in primary:
            raise HTTPException(422, 'Invalid sort option.')
        query += ' SELECT * FROM balanced ORDER BY ' + primary[sort]
        query += ', restaurant_id LIMIT %s OFFSET %s'
        if include_total:
            # Count before LIMIT, including empty pages beyond the last result.
            query = 'WITH candidates AS (' + candidates + ')' + self.RANKING + '''
                SELECT (SELECT COUNT(*) FROM balanced) AS total,
                       COALESCE((SELECT JSON_AGG(page) FROM (
                           SELECT * FROM balanced ORDER BY ''' + primary[sort] + ''', restaurant_id
                           LIMIT %s OFFSET %s
                       ) page), '[]'::json) AS items'''
            result = self._fetchone(query, tuple(params + [limit, offset]))
            result['items'] = self._normalize(result['items'])
            return result
        return self._normalize(self._fetchall(query, tuple(params + [limit, offset])))

    def get_restaurant_detail(self, restaurant_id, user_id=None):
        rows = self._normalize(self._fetchall(self.BASE + ' WHERE r.rest_id=%s', (restaurant_id,)))
        if not rows:
            return None
        row = rows[0]
        row['reviews'] = self.list_reviews(restaurant_id)
        row['menu'] = self.get_menu_items(restaurant_id)
        row['is_favorite'] = bool(user_id and self.is_favorite(user_id, restaurant_id))
        table = row['restaurant_type']
        row['type_details'] = self._fetchone(f'SELECT * FROM {table} WHERE rest_id=%s', (restaurant_id,)) if table != 'general' else {}
        return row

    def get_menu_items(self, restaurant_id):
        return self._fetchall('SELECT * FROM menu_item WHERE rest_id=%s ORDER BY item_id', (restaurant_id,))

    def list_reviews(self, restaurant_id):
        return self._fetchall('''SELECT rv.*, u.user_name AS username FROM review rv
            JOIN users u USING (user_id) WHERE rv.rest_id=%s
            ORDER BY rv.created_at DESC NULLS LAST, rv.review_id LIMIT 100''', (restaurant_id,))

    def create_user(self, username, email, pin_number):
        from psycopg2.errors import UniqueViolation
        try:
            return self._fetchone('''INSERT INTO users VALUES (%s,%s,%s,%s,NOW())
                RETURNING user_id,user_name AS username,email,created_at''',
                (uuid.uuid4().hex[:20], username, email, pin_number))
        except UniqueViolation as exc:
            raise HTTPException(400, 'This email is already registered.') from exc

    def get_user_by_email(self, email):
        return self._fetchone('SELECT user_id,user_name AS username,email,pin_number,created_at FROM users WHERE email=%s', (email,))

    def get_user_by_id(self, user_id):
        return self._fetchone('SELECT user_id,user_name AS username,email,created_at FROM users WHERE user_id=%s', (user_id,))

    def user_has_history(self, user_id):
        return self._fetchone('''SELECT EXISTS (SELECT 1 FROM user_preference WHERE user_id=%s)
            OR EXISTS (SELECT 1 FROM favorite WHERE user_id=%s)
            OR EXISTS (SELECT 1 FROM review WHERE user_id=%s) AS has_history''', (user_id,) * 3)['has_history']

    def create_review(self, user_id, restaurant_id, rating, comment, spend_per_person=None, recommended_dishes=""):
        with self._cursor() as cur:
            # Serialize rating refreshes for the same restaurant.
            cur.execute('SELECT rest_id FROM restaurant WHERE rest_id=%s FOR UPDATE', (restaurant_id,))
            cur.execute('''INSERT INTO review
                (review_id,user_id,rest_id,rating,comment,created_at,spend_per_person,recommended_dishes)
                VALUES (%s,%s,%s,%s,%s,NOW(),%s,%s) RETURNING *''',
                (str(uuid.uuid4()), user_id, restaurant_id, rating, comment,
                 spend_per_person, recommended_dishes.strip() or None))
            row = dict(cur.fetchone())
            cur.execute('''UPDATE restaurant SET rating=(SELECT ROUND(AVG(rating),2) FROM review
                           WHERE rest_id=%s) WHERE rest_id=%s''', (restaurant_id, restaurant_id))
            delta = {5: 0.3, 4: 0.1, 3: 0.0, 2: -0.1, 1: -0.3}[rating]
            self._bump(cur, user_id, restaurant_id, delta, review=True)
        return row

    def list_favorites(self, user_id):
        return self._normalize(self._fetchall(self.BASE + ''' WHERE EXISTS
            (SELECT 1 FROM favorite fx WHERE fx.rest_id=r.rest_id AND fx.user_id=%s)
            ORDER BY r.rest_id''', (user_id,)))

    def add_favorite(self, user_id, restaurant_id):
        with self._cursor() as cur:
            cur.execute('''INSERT INTO favorite VALUES (%s,%s,NOW())
                ON CONFLICT DO NOTHING RETURNING *''', (user_id, restaurant_id))
            if cur.fetchone():
                self._bump(cur, user_id, restaurant_id, 0.2)
        return {'restaurant_id': restaurant_id, 'is_favorite': True}

    def remove_favorite(self, user_id, restaurant_id):
        with self._cursor() as cur:
            cur.execute('DELETE FROM favorite WHERE user_id=%s AND rest_id=%s', (user_id, restaurant_id))
            return cur.rowcount > 0

    def is_favorite(self, user_id, restaurant_id):
        return self._fetchone('SELECT EXISTS(SELECT 1 FROM favorite WHERE user_id=%s AND rest_id=%s) AS found',
                              (user_id, restaurant_id))['found']

    def get_preferences(self, user_id):
        return self._fetchall('''SELECT up.*, c.cuisine_name FROM user_preference up JOIN cuisine c USING (cuisine_id)
            WHERE up.user_id=%s ORDER BY up.preference_score DESC, up.cuisine_id''', (user_id,))

    def set_preferences(self, user_id, cuisine_ids):
        cuisine_ids = sorted(set(cuisine_ids))
        with self._cursor() as cur:
            cur.execute('SELECT user_id FROM users WHERE user_id=%s FOR UPDATE', (user_id,))
            cur.execute('SELECT cuisine_id FROM cuisine WHERE cuisine_id=ANY(%s)', (cuisine_ids,))
            if len(cur.fetchall()) != len(cuisine_ids):
                raise HTTPException(400, 'One or more selected cuisines do not exist.')
            # User explicitly replaces preferences; review evidence counts remain intact.
            cur.execute('DELETE FROM user_preference WHERE user_id=%s AND NOT(cuisine_id=ANY(%s))', (user_id, cuisine_ids))
            for cid in cuisine_ids:
                cur.execute('''INSERT INTO user_preference VALUES (%s,%s,5.0,0)
                    ON CONFLICT (user_id,cuisine_id) DO UPDATE SET preference_score=5.0''', (user_id, cid))
        return self.get_preferences(user_id)

    @staticmethod
    def _bump(cur, user_id, restaurant_id, delta, review=False):
        cur.execute('''INSERT INTO user_preference (user_id,cuisine_id,preference_score,review_count)
            SELECT %s,cuisine_id,GREATEST(0.0,LEAST(5.0,1.0+%s)),%s FROM serves WHERE rest_id=%s
            ON CONFLICT (user_id,cuisine_id) DO UPDATE SET
              preference_score=GREATEST(0.0,LEAST(5.0,COALESCE(user_preference.preference_score,0)+%s)),
              review_count=COALESCE(user_preference.review_count,0)+%s''',
            (user_id, delta, int(review), restaurant_id, delta, int(review)))

    def bump_preference_from_behavior(self, user_id, restaurant_id, delta=0.2):
        with self._cursor() as cur:
            self._bump(cur, user_id, restaurant_id, delta)

    def get_recommendations(self, user_id=None, limit=12):
        # Score all restaurants in SQL before LIMIT; scores normalized to [0,1].
        rows = self._fetchall('WITH candidates AS (' + self.BASE + ')' + self.RANKING + ''', scored AS (
            SELECT balanced.*, COALESCE((SELECT MAX(up.preference_score)/5.0
                FROM user_preference up WHERE up.user_id=%s
                AND up.cuisine_id=ANY(balanced.cuisine_ids)),0) AS affinity
            FROM balanced)
            SELECT *, 0.5*affinity+0.5*ranking_score AS recommendation_score
            FROM scored ORDER BY recommendation_score DESC, restaurant_id LIMIT %s''', (user_id, limit))
        for row in rows:
            row['recommend_reason'] = 'Based on your cuisine preferences' if row['affinity'] > 0 else 'Based on ratings and popularity'
        return self._normalize(rows)

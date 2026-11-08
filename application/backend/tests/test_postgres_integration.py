"""Run against a disposable PostgreSQL schema; never changes application tables.
From project root: backend/.venv/bin/python backend/tests/test_postgres_integration.py
"""
import csv
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'backend'))
from app.db_config import connect_database
from app.database import postgres_repo
from app.auth import hash_password, verify_password
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder


def main():
    schema = 'integration_' + uuid.uuid4().hex
    original_connect = connect_database
    admin = original_connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f'CREATE SCHEMA {schema}')

    def isolated_connect():
        conn = original_connect()
        with conn.cursor() as cur:
            cur.execute(f'SET search_path TO {schema}')
        conn.commit()
        return conn

    postgres_repo.connect_database = isolated_connect
    try:
        conn = isolated_connect()
        with conn:
            with conn.cursor() as cur:
                cur.execute((ROOT / 'database/schema_postgresql.sql').read_text())
                for table, filename in [('cuisine','cuisine'),('restaurant','restaurant'),('users','user'),
                                        ('serves','serves'),('review','review'),('user_preference','user_preference'),
                                        ('fine_dining','fine_dining'),('cafe','cafe'),('fast_food','fast_food')]:
                    with (ROOT / f'data/output/{filename}.csv').open(encoding='utf-8-sig') as f:
                        columns = next(csv.reader(f))
                        f.seek(0)
                        from psycopg2 import sql
                        cur.copy_expert(sql.SQL("COPY {} ({}) FROM STDIN WITH (FORMAT CSV, HEADER true, NULL '')").format(
                            sql.Identifier(table), sql.SQL(',').join(map(sql.Identifier, columns))), f)
        conn.close()
        db = postgres_repo.PostgreSQLRepository()
        assert len(db.list_cuisines()) == 8
        assert db.list_districts()
        restaurants = db.search_restaurants(limit=5)
        assert len(restaurants) == 5
        assert all(k in restaurants[0] for k in ['restaurant_type','review_count','favorite_count','cuisines'])
        for kind in ['cafe','fast_food','fine_dining','general']:
            assert all(r['restaurant_type']==kind for r in db.search_restaurants(restaurant_type=kind))
        rid = restaurants[0]['restaurant_id']
        # Displayed ratings must use reviews even before a new review is posted.
        with db._cursor() as cur:
            cur.execute('SELECT ROUND(AVG(rating),2) AS rating FROM review WHERE rest_id=%s', (rid,))
            imported_average = cur.fetchone()['rating']
            cur.execute('UPDATE restaurant SET rating=0 WHERE rest_id=%s', (rid,))
            cur.execute("INSERT INTO restaurant (rest_id,rest_name,rating) VALUES ('testnone','No reviews',5)")
        assert db.get_restaurant_detail(rid)['avg_rating'] == float(imported_average)
        assert db.get_restaurant_detail('testnone')['avg_rating'] is None
        assert db.search_restaurants(keyword='No reviews')[0]['avg_rating'] is None
        assert next(r for r in db.get_recommendations(None,100000)
                    if r['restaurant_id']==rid)['avg_rating'] == float(imported_average)
        with db._cursor() as cur:
            cur.execute((ROOT / 'database/migrations/002_restaurant_ratings.sql').read_text())
            cur.execute('SELECT rating FROM restaurant WHERE rest_id=%s', (rid,))
            assert cur.fetchone()['rating'] == imported_average
            cur.execute("SELECT rating FROM restaurant WHERE rest_id='testnone'")
            assert cur.fetchone()['rating'] is None
        assert db.get_restaurant_detail(rid)['avg_spend_per_person'] is None
        assert db.get_restaurant_detail(rid)['spend_report_count'] == 0
        user = db.create_user('集成测试','integration@example.com',hash_password('test123'))
        uid = user['user_id']
        assert 'pin_number' not in user and 'pin_number' not in db.get_user_by_id(uid)
        assert verify_password('test123',db.get_user_by_email(user['email'])['pin_number'])
        assert not db.user_has_history(uid)
        assert db.get_restaurant_detail(rid,uid)['menu'] == []
        assert not db.is_favorite(uid,rid)
        db.add_favorite(uid,rid)
        before = db.get_preferences(uid)
        db.add_favorite(uid,rid)
        assert before == db.get_preferences(uid), 'Duplicate favorite must not boost preferences'
        assert db.is_favorite(uid,rid) and len(db.list_favorites(uid)) == 1
        assert db.user_has_history(uid)
        assert db.get_restaurant_detail(rid,uid)['is_favorite']
        assert db.remove_favorite(uid,rid) and not db.remove_favorite(uid,rid)
        review = db.create_review(uid,rid,4,'真实数据库联调')
        assert review['comment']=='真实数据库联调'
        assert any(r['review_id']==review['review_id'] for r in db.list_reviews(rid))
        prefs = db.set_preferences(uid,[1,1,2])
        assert len(prefs)==2 and all(float(p['preference_score'])==5 for p in prefs)
        try:
            db.set_preferences(uid,[999])
            raise AssertionError('Invalid cuisine accepted')
        except HTTPException:
            pass
        assert db.get_preferences(uid)==prefs, 'Failed operation must roll back'
        recs = db.get_recommendations(uid,12)
        assert len(recs)==12 and all(float(r['affinity'])>0 for r in recs)
        assert len(db.get_recommendations(None,12))==12
        # Exercise route handlers and FastAPI JSON conversion (numeric/date values).
        from app.database.factory import get_database
        from app.routers import restaurants as routes, auth as auth_routes
        from app.schemas import LoginRequest, PreferenceRequest, ReviewRequest
        get_database.cache_clear()
        token_result = auth_routes.login(LoginRequest(email=user['email'],password='test123'))
        assert 'pin_number' not in token_result['user']
        from app.auth import get_current_user
        from fastapi.security import HTTPAuthorizationCredentials
        assert get_current_user(HTTPAuthorizationCredentials(scheme='Bearer',credentials=token_result['access_token']))['user_id']==uid
        assert len(jsonable_encoder(routes.recommendations(limit=3,user=user)))==3
        assert jsonable_encoder(routes.restaurant_detail(rid,user=user))['restaurant_id']==rid
        assert routes.set_preferences(PreferenceRequest(cuisine_ids=[1]),user=user)
        assert routes.create_review(rid,ReviewRequest(rating=5,comment='API测试'),user=user)
        assert routes.add_favorite(rid,user=user)['is_favorite']
        assert routes.remove_favorite(rid,user=user)['ok']
        get_database.cache_clear()
        # Missing spend must be excluded, not treated as zero.
        assert db.get_restaurant_detail(rid)['avg_spend_per_person'] is None
        db.create_review(uid,rid,5,'Great meal',spend_per_person=100,recommended_dishes='烧鹅')
        db.create_review(uid,rid,4,'Good meal',spend_per_person=200)
        db.create_review(uid,rid,3,'No spend provided')
        detail = db.get_restaurant_detail(rid)
        assert float(detail['avg_spend_per_person']) == 150
        assert detail['spend_report_count'] == 2
        assert any(r['recommended_dishes']=='烧鹅' for r in detail['reviews'])
        assert any(float(r['avg_spend_per_person'])==150 for r in db.search_restaurants(keyword=restaurants[0]['restaurant_name']))
        from pydantic import ValidationError
        for invalid in [0,-1,100001,'NaN','Infinity','1.001']:
            try:
                ReviewRequest(rating=5,spend_per_person=invalid)
                raise AssertionError(f'Invalid spending accepted: {invalid}')
            except ValidationError:
                pass
        assert ReviewRequest(rating=5).spend_per_person is None
        assert db.set_preferences(uid,[])==[]
        # Rating-dependent preference changes, including new cuisines and bounds.
        from decimal import Decimal
        cuisine_ids = db.get_restaurant_detail(rid)['cuisine_ids']
        assert cuisine_ids
        for rating, delta in [(5, '0.3'), (4, '0.1'), (3, '0'), (2, '-0.1'), (1, '-0.3')]:
            db.set_preferences(uid, [])
            db.create_review(uid, rid, rating, 'Preference adjustment')
            prefs = db.get_preferences(uid)
            assert {p['cuisine_id'] for p in prefs} == set(cuisine_ids)
            assert all(p['preference_score'] == Decimal('1') + Decimal(delta)
                       and p['review_count'] == 1 for p in prefs)
            db.create_review(uid, rid, rating, 'Existing preference')
            assert all(p['preference_score'] == Decimal('1') + 2 * Decimal(delta)
                       and p['review_count'] == 2 for p in db.get_preferences(uid))
        for _ in range(5):
            db.create_review(uid, rid, 1, 'Lower bound')
        assert all(p['preference_score'] == 0 for p in db.get_preferences(uid))
        db.set_preferences(uid, cuisine_ids)
        db.create_review(uid, rid, 5, 'Upper bound')
        assert all(p['preference_score'] == 5 for p in db.get_preferences(uid))
        with db._cursor() as cur:
            cur.execute('SELECT ROUND(AVG(rating),2) AS rating FROM review WHERE rest_id=%s', (rid,))
            expected_rating = cur.fetchone()['rating']
        assert db.get_restaurant_detail(rid)['avg_rating'] == float(expected_rating)
        # A preference failure must also roll back the review and restaurant rating.
        before_prefs = db.get_preferences(uid)
        before_detail = db.get_restaurant_detail(rid)
        original_bump = db._bump
        def fail_bump(*args, **kwargs):
            original_bump(*args, **kwargs)
            raise RuntimeError('Simulated preference failure')
        db._bump = fail_bump
        try:
            try:
                db.create_review(uid, rid, 1, 'Must roll back')
                raise AssertionError('Expected transaction failure')
            except RuntimeError:
                pass
        finally:
            db._bump = original_bump
        assert db.get_preferences(uid) == before_prefs
        after_detail = db.get_restaurant_detail(rid)
        assert after_detail['review_count'] == before_detail['review_count']
        assert after_detail['avg_rating'] == before_detail['avg_rating']
        # Balanced ranking rewards substantial positive evidence, not just volume.
        with db._cursor() as cur:
            for test_id, ratings in [('rankone', [5]), ('rankmany', [4, 5] * 50),
                                     ('rankbad', [2] * 100)]:
                cur.execute('INSERT INTO restaurant (rest_id,rest_name) VALUES (%s,%s)',
                            (test_id, 'Ranking fixture ' + test_id))
                for rating in ratings:
                    cur.execute('INSERT INTO review (review_id,user_id,rest_id,rating) VALUES (%s,%s,%s,%s)',
                                (str(uuid.uuid4()), uid, test_id, rating))
        ranked = db.search_restaurants(keyword='Ranking fixture')
        assert [r['restaurant_id'] for r in ranked] == ['rankmany', 'rankone', 'rankbad']
        assert [r['restaurant_id'] for r in db.search_restaurants(keyword='Ranking fixture',limit=1,offset=1)] == ['rankone']
        recommendations = db.get_recommendations(None, 100000)
        fixture_order = [r['restaurant_id'] for r in recommendations if r['restaurant_id'].startswith('rank')]
        assert fixture_order == ['rankmany', 'rankone', 'rankbad']
        assert ranked[0]['avg_rating'] == 4.5 and ranked[1]['avg_rating'] == 5
        for sort, metric in [('rating', 'avg_rating'), ('reviews', 'review_count'),
                             ('favorites', 'favorite_count')]:
            results = db.search_restaurants(keyword='Ranking fixture', sort=sort)
            expected = sorted(results, key=lambda r: (-r[metric], -r['ranking_score'], r['restaurant_id']))
            assert results == expected, f'{sort}: primary metric then balanced score'
            assert db.search_restaurants(keyword='Ranking fixture',sort=sort,limit=1,offset=1) == results[1:2]
        assert db.search_restaurants(keyword='Ranking fixture',sort='rating')[0]['restaurant_id'] == 'rankone'
        with db._cursor() as cur:
            cur.execute('INSERT INTO favorite (user_id,rest_id) VALUES (%s,%s)', (uid, 'rankbad'))
        assert db.search_restaurants(keyword='Ranking fixture',sort='favorites')[0]['restaurant_id'] == 'rankbad'
        page = db.search_restaurants(keyword='Ranking fixture',sort='favorites',limit=1,include_total=True)
        assert page['total'] == 3 and len(page['items']) == 1
        assert page['items'][0]['restaurant_id'] == 'rankbad'
        assert db.search_restaurants(keyword='Ranking fixture',offset=10,include_total=True) == {'total':3,'items':[]}
        assert db.search_restaurants(keyword='No matching restaurant xyz',include_total=True) == {'total':0,'items':[]}
        all_results = db.search_restaurants(limit=1,include_total=True)
        with db._cursor() as cur:
            cur.execute('SELECT COUNT(*) AS total FROM restaurant')
            assert all_results['total'] == cur.fetchone()['total']
        try:
            db.search_restaurants(sort='invalid')
            raise AssertionError('Invalid sort accepted')
        except HTTPException as exc:
            assert exc.status_code == 422
        print('PASS: final CSV import, search/types, registration, favorites/idempotency, reviews, preferences/rollback, recommendations')
    finally:
        postgres_repo.connect_database = original_connect
        with admin.cursor() as cur:
            cur.execute(f'DROP SCHEMA {schema} CASCADE')
        admin.close()


if __name__ == '__main__':
    main()

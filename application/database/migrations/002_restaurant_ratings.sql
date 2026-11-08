-- Use all stored reviews; restaurants without reviews have no rating.
-- Lock against concurrent review writes while refreshing the stored summary.
LOCK TABLE restaurant, review IN SHARE ROW EXCLUSIVE MODE;
UPDATE restaurant r
SET rating = (SELECT ROUND(AVG(rv.rating), 2) FROM review rv WHERE rv.rest_id = r.rest_id);

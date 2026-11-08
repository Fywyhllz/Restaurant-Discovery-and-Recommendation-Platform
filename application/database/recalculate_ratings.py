"""Refresh restaurant ratings from all reviews, preserving review data."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))
from app.db_config import connect_database


def main():
    conn = connect_database()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute((ROOT / 'database/migrations/002_restaurant_ratings.sql').read_text())
                print(f'Recalculated ratings for {cur.rowcount} restaurants.')
    finally:
        conn.close()


if __name__ == '__main__':
    main()

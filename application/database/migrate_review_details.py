"""Apply the optional review-details migration to an existing database."""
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
                cur.execute((ROOT / 'database/migrations/001_review_details.sql').read_text())
        print('Review spending and recommended-dishes columns are ready.')
    finally:
        conn.close()


if __name__ == '__main__':
    main()

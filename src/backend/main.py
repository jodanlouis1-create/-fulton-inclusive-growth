import os
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

DB = Path(__file__).resolve().parents[2] / 'data' / 'fulton.db'
app = FastAPI(title='Fulton Inclusive Growth API')


class Review(BaseModel):
    report_id: int
    pillar: str = Field(min_length=1, max_length=100)
    metric: str = Field(min_length=1, max_length=200)
    status: Literal['reviewed', 'needs_context']
    reason: Literal['missing_value', 'limited_geography', 'benchmark',
                    'none']


def connect():
    path = Path(os.getenv('FULTON_DB', str(DB)))
    if not path.is_file():
        raise HTTPException(503, 'Run python src/import_data.py first')
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db


def prepare(db):
    db.execute('''CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY, report_id INTEGER NOT NULL,
        pillar TEXT NOT NULL, metric TEXT NOT NULL,
        status TEXT NOT NULL, reason TEXT NOT NULL,
        UNIQUE(report_id, pillar, metric),
        FOREIGN KEY(report_id, pillar, metric)
        REFERENCES indicators(report_id, pillar, metric))''')
    db.execute('''CREATE INDEX IF NOT EXISTS idx_indicators_pillar
                  ON indicators(pillar, report_id)''')


def require_key(x_api_key: str = Header(default='')):
    key = os.getenv('FULTON_API_KEY', '')
    if not key or not secrets.compare_digest(key, x_api_key):
        raise HTTPException(403, 'Valid API key required')


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/reports')
def reports():
    with closing(connect()) as db:
        return [dict(row) for row in db.execute('SELECT * FROM reports')]


@app.get('/indicators')
def indicators(pillar: str | None = None):
    sql = '''SELECT i.*, r.tract_id, r.year, r.benchmark
             FROM indicators i JOIN reports r ON i.report_id = r.id'''
    params = ()
    if pillar is not None:
        sql += ' WHERE i.pillar = ?'
        params = (pillar,)
    sql += ' ORDER BY i.pillar, i.metric'
    with closing(connect()) as db:
        return [dict(row) for row in db.execute(sql, params)]


@app.get('/reviews')
def reviews():
    with closing(connect()) as db, db:
        prepare(db)
        return [dict(row) for row in db.execute('SELECT * FROM reviews')]


def find_review(db, review_id):
    row = db.execute('SELECT * FROM reviews WHERE id = ?',
                     (review_id,)).fetchone()
    if row is None:
        raise HTTPException(404, 'Review not found')
    return dict(row)


@app.get('/reviews/{review_id}')
def read_review(review_id: int):
    with closing(connect()) as db, db:
        prepare(db)
        return find_review(db, review_id)


def values(review):
    return (review.report_id, review.pillar, review.metric,
            review.status, review.reason)


@app.post('/reviews', status_code=201, dependencies=[Depends(require_key)])
def create_review(review: Review):
    with closing(connect()) as db, db:
        prepare(db)
        try:
            cursor = db.execute('''INSERT INTO reviews
                (report_id, pillar, metric, status, reason)
                VALUES (?, ?, ?, ?, ?)''', values(review))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'Unknown or duplicate indicator') from exc
        return find_review(db, cursor.lastrowid)


@app.put('/reviews/{review_id}', dependencies=[Depends(require_key)])
def update_review(review_id: int, review: Review):
    with closing(connect()) as db, db:
        prepare(db)
        find_review(db, review_id)
        try:
            db.execute('''UPDATE reviews SET report_id=?, pillar=?, metric=?,
                status=?, reason=? WHERE id=?''', values(review) + (review_id,))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'Unknown or duplicate indicator') from exc
        return find_review(db, review_id)


@app.delete('/reviews/{review_id}', dependencies=[Depends(require_key)])
def delete_review(review_id: int):
    with closing(connect()) as db, db:
        prepare(db)
        find_review(db, review_id)
        db.execute('DELETE FROM reviews WHERE id=?', (review_id,))
        return {'deleted': review_id}


@app.get('/cloud/source', dependencies=[Depends(require_key)])
def cloud_source():
    bucket = os.getenv('FULTON_GCS_BUCKET')
    if not bucket:
        raise HTTPException(503, 'Cloud bucket not configured')
    from google.cloud import storage
    try:
        blob = storage.Client().bucket(bucket).blob('tract_metrics.csv')
        if not blob.exists():
            raise HTTPException(404, 'Source file not found in bucket')
        return {'url': blob.generate_signed_url(
            version='v4', expiration=300, method='GET')}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, 'Cloud signing unavailable') from exc

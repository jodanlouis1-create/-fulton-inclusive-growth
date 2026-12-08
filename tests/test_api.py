import sqlite3
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from src.backend.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db = tmp_path / 'test.db'
    with closing(sqlite3.connect(db)) as con, con:
        con.executescript('''
            CREATE TABLE reports (id INTEGER PRIMARY KEY, tract_id TEXT,
                year INTEGER, benchmark TEXT, source_file TEXT);
            CREATE TABLE indicators (report_id INTEGER, pillar TEXT,
                metric TEXT, category TEXT, unit TEXT, tract_value REAL,
                benchmark_value REAL, score REAL,
                PRIMARY KEY(report_id,pillar,metric));
            INSERT INTO reports VALUES(1,'123',2025,'Urban-Rural','test.csv');
            INSERT INTO indicators VALUES(1,'Place','Test','A','%',2,3,4);
        ''')
    monkeypatch.setenv('FULTON_DB', str(db))
    monkeypatch.setenv('FULTON_API_KEY', 'test-key')
    monkeypatch.delenv('FULTON_GCS_BUCKET', raising=False)
    return TestClient(app)


HEADERS = {'x-api-key': 'test-key'}
PAYLOAD = {'report_id': 1, 'pillar': 'Place', 'metric': 'Test',
           'status': 'reviewed', 'reason': 'limited_geography'}


def test_reads(client):
    assert client.get('/health').json() == {'status': 'ok'}
    assert len(client.get('/reports').json()) == 1
    assert len(client.get('/indicators').json()) == 1
    assert len(client.get('/indicators?pillar=Place').json()) == 1
    assert client.get('/indicators?pillar=Other').json() == []
    assert client.get('/reviews').json() == []


def test_crud(client):
    response = client.post('/reviews', json=PAYLOAD, headers=HEADERS)
    assert response.status_code == 201
    url = '/reviews/' + str(response.json()['id'])
    assert client.get(url).json()['status'] == 'reviewed'
    assert len(client.get('/reviews').json()) == 1
    new = dict(PAYLOAD, status='needs_context')
    assert client.put(url, json=new, headers=HEADERS).json()['status'] == (
        'needs_context')
    assert client.delete(url, headers=HEADERS).status_code == 200
    assert client.get(url).status_code == 404
    assert client.put(url, json=new, headers=HEADERS).status_code == 404
    assert client.delete(url, headers=HEADERS).status_code == 404


def test_errors(client):
    assert client.post('/reviews', json=PAYLOAD).status_code == 403
    assert client.post('/reviews', json={}, headers=HEADERS).status_code == 422
    bad = dict(PAYLOAD, metric='Missing')
    assert client.post('/reviews', json=bad, headers=HEADERS).status_code == 409
    result = client.post('/reviews', json=PAYLOAD, headers=HEADERS)
    assert result.status_code == 201
    assert client.post('/reviews', json=PAYLOAD, headers=HEADERS).status_code == 409
    url = '/reviews/' + str(result.json()['id'])
    assert client.put(url, json=bad, headers=HEADERS).status_code == 409
    assert client.get('/cloud/source', headers=HEADERS).status_code == 503


def test_missing_db(client, monkeypatch):
    monkeypatch.setenv('FULTON_DB', '/missing/file.db')
    assert client.get('/reports').status_code == 503

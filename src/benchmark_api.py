"""Measure local FastAPI response times using TestClient and the saved CSV."""
import csv
import os
import sqlite3
import statistics
import tempfile
from contextlib import closing
from pathlib import Path
from time import perf_counter

from fastapi.testclient import TestClient

from src.backend.main import app
from src.import_data import import_data


def main():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'benchmark.db'
        import_data(path)
        os.environ['FULTON_DB'] = str(path)
        results = []
        with TestClient(app) as client:
            for stage in ('before_index', 'after_index'):
                if stage == 'after_index':
                    assert client.get('/reviews').status_code == 200
                with closing(sqlite3.connect(path)) as db:
                    print(stage, db.execute(
                        'EXPLAIN QUERY PLAN SELECT * FROM indicators '
                        'WHERE pillar = ?', ('Economy',)).fetchall())
                for endpoint in ('/health', '/reports', '/indicators',
                                 '/indicators?pillar=Economy'):
                    for _ in range(5):
                        assert client.get(endpoint).status_code == 200
                    times = []
                    for _ in range(100):
                        start = perf_counter()
                        response = client.get(endpoint)
                        times.append((perf_counter() - start) * 1000)
                        assert response.status_code == 200
                    results.append([stage, endpoint, 100,
                                    round(statistics.mean(times), 3),
                                    round(statistics.median(times), 3),
                                    round(sorted(times)[94], 3)])
        with open('docs/performance_results.csv', 'w', newline='') as out:
            writer = csv.writer(out)
            writer.writerow(['stage', 'endpoint', 'requests', 'mean_ms',
                             'median_ms', 'p95_ms'])
            writer.writerows(results)


if __name__ == '__main__':
    main()

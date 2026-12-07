import csv
import sqlite3
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
CSV_FILE = DATA / "tract_metrics.csv"
DB_FILE = DATA / "fulton.db"


def number(value):
    value = value.strip()
    return float(value) if value else None


def import_data():
    with CSV_FILE.open(encoding="utf-8-sig", newline="") as infile:
        rows = list(csv.DictReader(infile))

    if len(rows) != 18:
        raise ValueError(f"Expected 18 indicators, found {len(rows)}.")

    report_key = ("13121008203", "2025", "Urban-Rural")
    for row in rows:
        if (row["tract_id"], row["year"], row["benchmark"]) != report_key:
            raise ValueError(f"Wrong tract, year, or benchmark for {row['metric']}.")

    keys = {(row["pillar"], row["metric"]) for row in rows}
    if len(keys) != len(rows):
        raise ValueError("The CSV contains a duplicate indicator.")

    db = sqlite3.connect(DB_FILE)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY,
                tract_id TEXT NOT NULL,
                year INTEGER NOT NULL,
                benchmark TEXT NOT NULL,
                source_file TEXT NOT NULL,
                UNIQUE (tract_id, year, benchmark)
            );

            CREATE TABLE IF NOT EXISTS pillars (
                report_id INTEGER REFERENCES reports(id),
                pillar TEXT NOT NULL,
                inclusion REAL,
                growth REAL,
                score REAL,
                PRIMARY KEY (report_id, pillar)
            );

            CREATE TABLE IF NOT EXISTS indicators (
                report_id INTEGER NOT NULL,
                pillar TEXT NOT NULL,
                metric TEXT NOT NULL,
                category TEXT NOT NULL,
                unit TEXT NOT NULL,
                tract_value REAL,
                benchmark_value REAL,
                score REAL,
                PRIMARY KEY (report_id, pillar, metric),
                FOREIGN KEY (report_id, pillar)
                    REFERENCES pillars(report_id, pillar)
            );
        """)

        with db:
            db.execute("""
                INSERT INTO reports (tract_id, year, benchmark, source_file)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (tract_id, year, benchmark)
                DO UPDATE SET source_file = excluded.source_file
            """, (*report_key, CSV_FILE.name))

            report_id = db.execute("""
                SELECT id FROM reports
                WHERE tract_id = ? AND year = ? AND benchmark = ?
            """, report_key).fetchone()[0]

            db.execute("DELETE FROM indicators WHERE report_id = ?", (report_id,))

            for row in rows:
                db.execute("""
                    INSERT INTO pillars (report_id, pillar) VALUES (?, ?)
                    ON CONFLICT (report_id, pillar) DO NOTHING
                """, (report_id, row["pillar"]))

                db.execute("""
                    INSERT INTO indicators
                    (report_id, pillar, metric, category, unit,
                     tract_value, benchmark_value, score)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (report_id, row["pillar"], row["metric"], row["category"],
                      row["unit"], number(row["tract_value"]),
                      number(row["benchmark_value"]), number(row["score"])))
    finally:
        db.close()

    print(f"Imported {len(rows)} indicators into {DB_FILE.name}.")


if __name__ == "__main__":
    import_data()

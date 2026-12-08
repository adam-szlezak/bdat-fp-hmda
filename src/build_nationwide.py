
import os
import shutil
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql

load_dotenv()

# Use the same connection settings as your existing project.
# Update these names only if your .env uses different keys.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "mortgage_usa"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD"),
}

STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "DC"
]

YEARS = [2023, 2024, 2025]
MIN_FREE_GB = 4


def check_disk_space():
    for drive in ("C:\\", "D:\\"):
        free_gb = shutil.disk_usage(drive).free / (1024 ** 3)
        print(f"{drive} free: {free_gb:.2f} GB")

        if drive.startswith("C") and free_gb < MIN_FREE_GB:
            raise RuntimeError("C: drive space is too low. Stopping.")


def main():
    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS staging.hmda_load_log (
                    source_table TEXT PRIMARY KEY,
                    year INTEGER NOT NULL,
                    loaded_rows BIGINT NOT NULL,
                    loaded_at TIMESTAMPTZ DEFAULT NOW()
                )
            """)
        conn.commit()

        for year in YEARS:
            for state in STATES:
                source = f"hmda_{state.lower()}_{year}"

                check_disk_space()

                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM staging.hmda_load_log "
                        "WHERE source_table = %s",
                        (source,)
                    )

                    if cur.fetchone():
                        print(f"Skipping {source}: already loaded")
                        continue

                    print(f"Loading {source}...")

                    # Insert all source columns, plus source_state.
                    cur.execute(
                        sql.SQL("""
                            INSERT INTO staging.hmda_nationwide
                            SELECT *, %s
                            FROM {}
                        """).format(sql.Identifier("raw", source)),
                        (state,)
                    )

                    inserted = cur.rowcount

                    cur.execute("""
                        INSERT INTO staging.hmda_load_log
                            (source_table, year, loaded_rows)
                        VALUES (%s, %s, %s)
                    """, (source, year, inserted))

                conn.commit()
                print(f"Completed {source}: {inserted:,} records")

    print("Nationwide consolidation complete.")


if __name__ == "__main__":
    main()

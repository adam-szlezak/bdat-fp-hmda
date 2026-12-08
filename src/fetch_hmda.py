
"""Direct HMDA API to PostgreSQL importer.

Run from the project root:
    python -m src.import_hmda_api --state WY --year 2025

Does not modify the existing hmda_clean table.
"""

import argparse
import csv
import io
import os

import psycopg
import requests
from dotenv import load_dotenv
from psycopg import sql

load_dotenv()

API_URL = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"


def import_hmda(state: str, year: int) -> None:
    state = state.upper()

    if len(state) != 2 or not state.isalpha():
        raise ValueError("Enter a two-letter state code.")

    if not 2020 <= year <= 2025:
        raise ValueError("Year must be between 2020 and 2025.")

    params = {
        "states": state,
        "years": str(year),
        "actions_taken": "1,2,3,4,5,6,7,8",
    }

    db_config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "5432"),
        "dbname": os.getenv("DB_NAME", "mortgage_usa"),
        "user": os.getenv("DB_USER", "postgres"),
        "password": os.environ["DB_PASSWORD"],
    }

    table_name = f"hmda_{state.lower()}_{year}"

    print(f"Requesting HMDA data: {state}, {year}")

    with requests.get(
        API_URL,
        params=params,
        stream=True,
        timeout=(30, 600),
    ) as response:
        response.raise_for_status()
        response.raw.decode_content = True

        # Read only the CSV header into memory.
        header_line = response.raw.readline()
        header = next(
            csv.reader(
                io.StringIO(header_line.decode("utf-8-sig"))
            )
        )

        if (
            not header
            or "lei" not in header
            or "action_taken" not in header
            or len(header) != len(set(header))
        ):
            raise ValueError(
                "Unexpected API response or CSV columns."
            )

        print(f"Detected {len(header)} columns.")

        with psycopg.connect(**db_config) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE SCHEMA IF NOT EXISTS raw"
                )

                columns_sql = sql.SQL(", ").join(
                    sql.SQL("{} TEXT").format(
                        sql.Identifier(column)
                    )
                    for column in header
                )

                cur.execute(
                    sql.SQL(
                        "CREATE TABLE IF NOT EXISTS raw.{} ({})"
                    ).format(
                        sql.Identifier(table_name),
                        columns_sql,
                    )
                )

                cur.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = 'raw'
                      AND table_name = %s
                    ORDER BY ordinal_position
                    """,
                    (table_name,),
                )

                existing_columns = [
                    row[0] for row in cur.fetchall()
                ]

                if existing_columns != header:
                    raise ValueError(
                        "Existing table columns differ from API."
                    )

                # Safe rerun: replace this state/year only.
                cur.execute(
                    sql.SQL("TRUNCATE TABLE raw.{}").format(
                        sql.Identifier(table_name)
                    )
                )

                copy_query = sql.SQL(
                    "COPY raw.{} ({}) FROM STDIN "
                    "WITH (FORMAT CSV)"
                ).format(
                    sql.Identifier(table_name),
                    sql.SQL(", ").join(
                        sql.Identifier(column)
                        for column in header
                    ),
                )

                print("Streaming into PostgreSQL...")

                with cur.copy(copy_query) as copy:
                    while True:
                        chunk = response.raw.read(1024 * 1024)
                        if not chunk:
                            break
                        copy.write(chunk)

                cur.execute(
                    sql.SQL(
                        "SELECT COUNT(*) FROM raw.{}"
                    ).format(sql.Identifier(table_name))
                )
                count = cur.fetchone()[0]

    print(f"SUCCESS: {count:,} records imported.")
    print(f"Table: raw.{table_name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", default="WI")
    parser.add_argument("--start-year", type=int, default=2020)
    parser.add_argument("--end-year", type=int, default=2025)
    args = parser.parse_args()

    for year in range(args.start_year, args.end_year + 1):
        print(f"Importing {args.state} HMDA data for {year}...")
        import_hmda(args.state, year)


  #  import_hmda(args.state, args.year)

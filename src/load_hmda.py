"""Load a downloaded HMDA CSV into PostgreSQL.

Usage:
    python -m src.load_hmda data/raw/hmda_2023.csv

Reads the file in chunks (the full files are large), cleans each chunk with
src/clean.py, and appends it to the hmda_clean table created by db/schema.sql.
"""

import sys

import pandas as pd

from src.clean import clean, rename_columns
from src.db import get_engine

CHUNK_ROWS = 100_000

# Must match the columns in db/schema.sql (minus the derived ones, added by clean()).
KEEP_COLUMNS = [
    "activity_year", "lei", "state_code", "county_code", "loan_type",
    "loan_purpose", "action_taken", "income", "loan_to_value_ratio",
    "debt_to_income_ratio", "denial_reason_1", "denial_reason_2",
    "denial_reason_3", "denial_reason_4",
    "is_denied", "income_bracket", "dti_band",
]


def load_file(path: str) -> int:
    engine = get_engine()
    total = 0
    for chunk in pd.read_csv(path, chunksize=CHUNK_ROWS, dtype=str, low_memory=False):
        chunk = rename_columns(chunk)
        chunk["action_taken"] = pd.to_numeric(chunk["action_taken"], errors="coerce")
        # TODO: apply the team's scope filters here (years, loan types, etc.)
        chunk = clean(chunk)
        chunk[KEEP_COLUMNS].to_sql(
            "hmda_clean", engine, if_exists="append", index=False, method="multi"
        )
        total += len(chunk)
        print(f"loaded {total:,} rows", flush=True)
    return total


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m src.load_hmda <path-to-csv>")
    load_file(sys.argv[1])

"""Data access layer. The Streamlit app calls these functions, not SQL directly.

Each function returns a small, already-grouped DataFrame so the app never has
to load millions of rows.
"""

import pandas as pd
from sqlalchemy import text

from src.db import get_engine

# Only these columns may be used for grouping (prevents SQL injection).
GROUP_COLUMNS = {
    "activity_year", "state_code", "loan_type", "loan_purpose",
    "income_bracket", "dti_band", "lei",
}


def denial_rate_by(group_col: str, year: int | None = None) -> pd.DataFrame:
    """Applications, denials and denial rate per value of group_col."""
    if group_col not in GROUP_COLUMNS:
        raise ValueError(f"Cannot group by {group_col!r}")

    sql = f"""
        SELECT {group_col} AS grp,
               COUNT(*) AS applications,
               SUM(CASE WHEN is_denied THEN 1 ELSE 0 END) AS denials
        FROM hmda_clean
        WHERE action_taken IN (1, 2, 3)
          AND (:year IS NULL OR activity_year = :year)
        GROUP BY {group_col}
        ORDER BY {group_col}
    """
    with get_engine().connect() as conn:
        df = pd.read_sql(text(sql), conn, params={"year": year})
    df["denial_rate"] = df["denials"] / df["applications"]
    return df

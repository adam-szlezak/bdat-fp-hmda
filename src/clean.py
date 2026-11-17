"""Cleaning functions for HMDA data.

These are plain functions that take a DataFrame and return a DataFrame, with no
database or file access. That makes them easy to test with a small fake DataFrame.
"""

import numpy as np
import pandas as pd

# HMDA action_taken codes: 1 originated, 2 approved but not accepted, 3 denied.
# OPEN TEAM DECISION: which outcomes count as a "decision" for the denial rate,
# and whether denied pre-approvals (code 7) count. Change it here, in one place.
DENIED_CODES = {3}
DECIDED_CODES = {1, 2, 3}

# Placeholder income brackets (income is reported in thousands of dollars).
INCOME_BINS = [0, 50, 100, 150, 200, np.inf]
INCOME_LABELS = ["<50k", "50-99k", "100-149k", "150-199k", "200k+"]

# HMDA reports DTI as ranges for some values and exact numbers for others.
DTI_RANGE_MAP = {
    "<20%": "<20%",
    "20%-<30%": "20-<30%",
    "30%-<36%": "30-<36%",
    "50%-60%": "50-60%",
    ">60%": ">60%",
}
DTI_MISSING = "Missing/Exempt"


def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Turn 'denial_reason-1' into 'denial_reason_1' so SQL accepts the names."""
    return df.rename(columns=lambda c: c.replace("-", "_"))


def add_denied_flag(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["is_denied"] = df["action_taken"].isin(DENIED_CODES)
    return df


def keep_decided(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only applications that reached a decision (see DECIDED_CODES)."""
    return df[df["action_taken"].isin(DECIDED_CODES)].copy()


def add_income_bracket(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    income = pd.to_numeric(df["income"], errors="coerce")
    df["income_bracket"] = pd.cut(
        income, bins=INCOME_BINS, labels=INCOME_LABELS, right=False
    ).astype("object")
    return df


def dti_band(value) -> str:
    """Map one reported DTI value to a band."""
    if pd.isna(value):
        return DTI_MISSING
    text = str(value).strip()
    if text.lower() == "exempt":
        return DTI_MISSING
    if text in DTI_RANGE_MAP:
        return DTI_RANGE_MAP[text]
    try:
        number = float(text)
    except ValueError:
        return DTI_MISSING
    if number < 20:
        return "<20%"
    if number < 30:
        return "20-<30%"
    if number < 36:
        return "30-<36%"
    if number < 50:
        return "36-<50%"
    if number <= 60:
        return "50-60%"
    return ">60%"


def add_dti_band(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["dti_band"] = df["debt_to_income_ratio"].map(dti_band)
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Run every cleaning step. This is what load_hmda.py calls."""
    df = rename_columns(df)
    df = add_denied_flag(df)
    df = add_income_bracket(df)
    df = add_dti_band(df)
    return df

import pandas as pd

from src import clean


def fake_df():
    return pd.DataFrame(
        {
            "action_taken": [1, 3, 3, 4],
            "income": ["40", "100", None, "250"],
            "debt_to_income_ratio": ["<20%", "42", "Exempt", "50%-60%"],
            "denial_reason-1": ["10", "1", "5", "10"],
        }
    )


def test_denied_flag():
    out = clean.add_denied_flag(fake_df())
    assert out["is_denied"].tolist() == [False, True, True, False]


def test_keep_decided_drops_withdrawn():
    out = clean.keep_decided(fake_df())
    assert out["action_taken"].tolist() == [1, 3, 3]


def test_income_brackets():
    out = clean.add_income_bracket(fake_df())
    assert out["income_bracket"].tolist()[:2] == ["<50k", "100-149k"]
    assert pd.isna(out["income_bracket"].iloc[2])
    assert out["income_bracket"].iloc[3] == "200k+"


def test_dti_band_ranges_numbers_and_missing():
    assert clean.dti_band("<20%") == "<20%"
    assert clean.dti_band("42") == "36-<50%"
    assert clean.dti_band("Exempt") == clean.DTI_MISSING
    assert clean.dti_band(None) == clean.DTI_MISSING
    assert clean.dti_band("50%-60%") == "50-60%"


def test_rename_columns():
    out = clean.rename_columns(fake_df())
    assert "denial_reason_1" in out.columns


def test_full_clean_adds_derived_columns():
    out = clean.clean(fake_df())
    assert {"is_denied", "income_bracket", "dti_band"} <= set(out.columns)

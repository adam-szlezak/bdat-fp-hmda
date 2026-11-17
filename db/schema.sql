-- Cleaned HMDA table. Run once on an empty database:
--   psql -U postgres -d hmda -f db/schema.sql
--
-- The column list is a starting point. Confirm it against the team's data
-- dictionary (Notion, "step 0") before loading real data.

CREATE TABLE IF NOT EXISTS hmda_clean (
    activity_year          INTEGER,
    lei                    TEXT,
    state_code             TEXT,
    county_code            TEXT,
    loan_type              INTEGER,
    loan_purpose           INTEGER,
    action_taken           INTEGER,
    income                 NUMERIC,   -- thousands of dollars, as reported
    loan_to_value_ratio    NUMERIC,
    debt_to_income_ratio   TEXT,      -- reported as ranges and numbers, kept as text
    denial_reason_1        INTEGER,
    denial_reason_2        INTEGER,
    denial_reason_3        INTEGER,
    denial_reason_4        INTEGER,

    -- Derived in src/clean.py
    is_denied              BOOLEAN,
    income_bracket         TEXT,
    dti_band               TEXT
);

CREATE INDEX IF NOT EXISTS idx_hmda_year  ON hmda_clean (activity_year);
CREATE INDEX IF NOT EXISTS idx_hmda_state ON hmda_clean (state_code);

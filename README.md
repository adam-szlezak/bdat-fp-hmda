# HMDA Final Project: Mortgage Denial Analysis in the 2020s

One project for three courses: Data Analytics Programming (Python and Streamlit app),
Data Systems Architecture (GitHub Actions and Docker pipeline), and Business
Intelligence (Power BI dashboard). Planning lives in Notion.

## Folder map

| Folder or file | Purpose |
|---|---|
| `db/schema.sql` | Creates the `hmda_clean` table |
| `src/db.py` | Shared database connection (reads `.env`) |
| `src/clean.py` | Cleaning functions, tested in `tests/` |
| `src/load_hmda.py` | Loads a downloaded CSV into PostgreSQL |
| `src/queries.py` | Functions the app calls to get grouped results |
| `app/streamlit_app.py` | The Streamlit app |
| `notebooks/` | Exploratory analysis and statistics |
| `data/raw/` | Full HMDA CSVs (git-ignored, never commit these) |
| `data/sample/` | A small sample CSV that is committed |
| `docs/` | Data dictionary, design doc, screenshots |
| `.github/workflows/ci.yml` | Runs tests on every push |

## Setup

1. Create a virtual environment and install dependencies:
   ```
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Install PostgreSQL, create a database called `hmda`, then copy `.env.example` to `.env` and fill in your values.
3. Create the table: `psql -U postgres -d hmda -f db/schema.sql`
4. Put a downloaded HMDA CSV in `data/raw/` and load it: `python -m src.load_hmda data/raw/<file>.csv`
5. Run the app: `streamlit run app/streamlit_app.py`
6. Run the tests: `pytest`

## Working together

- Never commit `.env` or anything in `data/raw/`.
- Work on a branch and open a pull request, so CI runs before changes reach `main`.
- Metric definitions (denial rate, brackets) live in `src/clean.py`. Change them there only, so the app and Power BI agree.
- Placeholder choices (income brackets, which outcomes count as decided) are marked in the code and should be confirmed in the team's Notion Decisions database.

## Still to decide

Dataset and years, denial definition, how to handle missing DTI and LTV, and how far the Docker and AWS part goes. See the Decisions database in Notion.

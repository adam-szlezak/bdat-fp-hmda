# Mortgage USA
### Nationwide Mortgage Denial Analysis and Predictive Modeling

**Big Data Analytics | Georgian College | Final Project 2026**

---

## 1. Project Overview

Mortgage USA is an end-to-end data analytics project designed to investigate mortgage application outcomes across the United States using publicly available Home Mortgage Disclosure Act (HMDA) data.

The project integrates large-scale data ingestion, relational database management, statistical analysis, machine learning, business intelligence and interactive web application development.

We collected nationwide HMDA data for 2023, 2024 and 2025, representing approximately 36.66 million records. Detailed statistical analysis and predictive modeling focus on the 2025 dataset.

### Academic Integration

This project integrates three courses from the Big Data Analytics program:

| Course | Project Component |
|---|---|
| Data Analytics Programming | Python, statistical analysis, machine learning and Streamlit |
| Data Systems Architecture | PostgreSQL, data ingestion, GitHub, CI/CD and Docker |
| Business Intelligence | Power BI, DAX, data visualization and executive reporting |

Project planning, task allocation and team decisions are maintained in Notion.

---

## 2. Project Objectives

- Build a scalable data architecture for nationwide mortgage application records.
- Identify the most frequently reported reasons for mortgage denial.
- Analyze mortgage denial patterns across states, counties and financial characteristics.
- Examine historical differences across demographic groups.
- Evaluate statistical associations between application characteristics and denial outcomes.
- Develop and compare machine learning classification models.
- Evaluate model discrimination, calibration and subgroup performance.
- Present analytical findings through an interactive Streamlit application and Power BI dashboard.

---

## 3. Dataset Description

**Source:** Home Mortgage Disclosure Act (HMDA), FFIEC and Consumer Financial Protection Bureau (CFPB).

**Official dataset links:**

- https://ffiec.cfpb.gov/data-publication/
- https://ffiec.cfpb.gov/data-browser/

| Attribute | Description |
|---|---|
| Geographical coverage | United States nationwide |
| Years collected | 2023, 2024 and 2025 |
| Total collected records | Approximately 36.66 million |
| Detailed analysis year | 2025 |
| 2025 records | 13,347,083 |
| Original variables | 100 |
| Exploratory statistical sample | 64,447 records |
| Predictive modeling sample | 200,000 eligible records |
| Database | PostgreSQL |

The dataset includes mortgage application outcomes, applicant income, loan amount, debt-to-income ratio, loan-to-value ratio, loan purpose, loan type, geographical identifiers, demographic characteristics and reported denial reasons.

Raw nationwide datasets are excluded from GitHub due to their size. They can be obtained through the official HMDA data publication website.

---

## 4. Analytical Definitions

The analytical population includes the following HMDA action codes:

| Action Code | Description | Binary Target |
|---|---|---|
| 1 | Loan originated | 0 |
| 2 | Application approved but not accepted | 0 |
| 3 | Application denied | 1 |

Other action codes are excluded from the defined denial-rate denominator.

**Denial Rate = Denied Applications / Eligible Applications × 100**

The non-denied category includes originated loans and applications approved but not accepted.

---

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing, statistical analysis and modeling |
| PostgreSQL | Large-scale relational data storage |
| SQL | Data extraction, aggregation and validation |
| Pandas | Data manipulation |
| NumPy | Numerical computations |
| SciPy | Statistical analysis |
| Scikit-learn | Machine learning and model evaluation |
| XGBoost | Gradient boosting classification |
| LightGBM | Gradient boosting classification |
| Matplotlib | Statistical visualization |
| Seaborn | Exploratory visualization |
| Plotly | Interactive charts |
| Streamlit | Interactive web application |
| Power BI | Business intelligence and reporting |
| Git and GitHub | Version control and collaboration |
| GitHub Actions | Continuous integration and automated testing |
| Docker | Containerization |
| Jupyter Notebook | Reproducible analytical workflows |
| Notion | Project planning and documentation |

---

## 6. System Architecture

The project follows a layered data architecture.

```text
Official HMDA Data Source
          |
          v
Python Data Ingestion
          |
          v
PostgreSQL Raw Schema
          |
          v
Nationwide Staging Tables
          |
          v
Data Cleaning and Validation
          |
          +-----------------------------+
          |                             |
          v                             v
Statistical Analysis            Predictive Modeling
          |                             |
          v                             v
Analytical SQL Tables           Model Evaluation
          |                             |
          v                             v
Power BI Dashboard              Saved Model Artifacts
          |                             |
          +-----------+-----------------+
                      |
                      v
              CSV / JSON Exports
                      |
                      v
              Streamlit Application
```

The Streamlit application reads precomputed analytical and model evaluation files. It does not retrain models or process the full nationwide dataset whenever a user opens the application.

---

## 7. Repository Structure

```text
bdat-fp-hmda/
|
|-- app/
|   |-- mortgage_usa_app.py
|   |-- streamlit_app.py
|
|-- db/
|   |-- schema.sql
|
|-- src/
|   |-- db.py
|   |-- clean.py
|   |-- fetch_hmda.py
|   |-- load_hmda.py
|   |-- build_nationwide.py
|   |-- queries.py
|
|-- notebooks/
|   |-- 01_MortgageIQ_2025_Statistical_Analysis.ipynb
|   |-- 02_MortgageIQ_Predictive_Modeling.ipynb
|
|-- data/
|   |-- raw/
|   |-- sample/
|   |-- processed/
|
|-- models/
|   |-- hmda_2025/
|
|-- results/
|   |-- modeling_2025_final/
|
|-- docs/
|   |-- Project documentation
|   |-- Statistical analysis report
|   |-- Presentation slides
|   |-- Data dictionary
|
|-- tests/
|
|-- .github/
|   |-- workflows/
|       |-- ci.yml
|
|-- Dockerfile
|-- requirements.txt
|-- .env.example
|-- .gitignore
|-- README.md
```

The repository structure includes original project components and the final analytical application. Large datasets, trained models and generated analytical artifacts may require separate distribution if excluded from GitHub.

---

## 8. Database Architecture

The project uses a PostgreSQL database named `mortgage_usa`.

| Schema | Purpose |
|---|---|
| raw | Original imported HMDA records |
| staging | Consolidated nationwide data |
| mart | Aggregated analytical tables for reporting |

Nationwide records are organized by reporting year using PostgreSQL partitioning.

The original raw records are preserved to maintain data integrity and reproducibility.

The statistical analysis generated 29 analytical tables for reporting and visualization.

---

## 9. Data Cleaning and Preprocessing

The analytical workflow includes:

- Standardization of column names.
- Conversion of appropriate text fields into numerical values.
- Identification of missing and unavailable values.
- Interpretation of special HMDA reporting codes.
- Creation of a binary mortgage denial target.
- Creation of income, loan amount and loan-to-value groups.
- Consolidation of multiple denial reason fields.
- Validation of source and aggregate record counts.
- Batch processing to reduce memory consumption.
- Identification and exclusion of outcome-dependent information from predictive modeling.

Missing values are handled according to individual variable definitions rather than removing all incomplete records.

---

## 10. Statistical Analysis

The exploratory analysis examines all 100 original variables, including 21 quantitative variables.

| Statistical Method | Purpose |
|---|---|
| Descriptive Statistics | Summarize distributions and application outcomes |
| Pearson Correlation | Examine linear relationships |
| Spearman Correlation | Examine monotonic relationships |
| Point-Biserial Correlation | Measure associations between quantitative variables and binary denial |
| Cramér's V | Measure categorical association strength |
| Mutual Information | Identify general statistical dependencies |
| Cross-Tabulation | Compare application outcomes across groups |
| Co-occurrence Analysis | Examine combinations of reported denial reasons |

Exploratory association analysis uses a reproducible block-based sample. Nationwide descriptive statistics are calculated from the full 2025 analytical population.

Statistical associations are interpreted as historical relationships rather than causal effects.

---

## 11. Key Statistical Findings

### National Mortgage Application Outcomes — 2025

| Metric | Result |
|---|---:|
| Total HMDA records | 13,347,083 |
| Eligible applications | 9,295,986 |
| Denied applications | 2,081,146 |
| Non-denied applications | 7,214,840 |
| National denial rate | 22.39% |

### Leading Reported Denial Reasons

| Denial Reason | Applications | Percentage of Denials |
|---|---:|---:|
| Debt-to-income ratio | 764,233 | 36.72% |
| Credit history | 621,450 | 29.86% |
| Collateral | 361,609 | 17.38% |
| Other | 289,249 | 13.90% |
| Credit application incomplete | 268,939 | 12.92% |
| Insufficient cash | 134,415 | 6.46% |
| Unverifiable information | 128,734 | 6.19% |
| Employment history | 40,971 | 1.97% |
| Mortgage insurance denied | 829 | 0.04% |

An application can contain multiple reported denial reasons. Therefore, the percentages are not mutually exclusive and may sum to more than 100%.

Debt-to-income ratio, credit history and collateral were the three most frequently reported denial reasons.

---

## 12. Predictive Modeling

Mortgage denial prediction is formulated as a supervised binary classification problem.

The modeling workflow uses a sample of 200,000 eligible application records.

### Models Evaluated

- Logistic Regression
- Random Forest
- XGBoost
- XGBoost with class weighting
- LightGBM
- LightGBM with class weighting

A majority-class baseline is included for comparison.

### Validation Results

| Model | ROC-AUC | Accuracy | Precision | Recall | F1-Score |
|---|---:|---:|---:|---:|---:|
| LightGBM | 0.8587 | 86.78% | 83.02% | 51.31% | 0.6342 |
| LightGBM Weighted | 0.8585 | 81.48% | 56.91% | 70.44% | 0.6295 |
| XGBoost | 0.8557 | 86.44% | 83.37% | 49.07% | 0.6178 |
| XGBoost Weighted | 0.8554 | 81.47% | 56.90% | 70.20% | 0.6285 |
| Random Forest | 0.8498 | 85.21% | 86.26% | 40.20% | 0.5485 |
| Logistic Regression | 0.8167 | 84.10% | 77.02% | 41.05% | 0.5356 |
| Baseline | 0.5000 | 77.66% | 0.00% | 0.00% | 0.0000 |

### Selected Model

LightGBM was selected based on comparative validation performance.

| Evaluation Metric | Result |
|---|---:|
| ROC-AUC | 0.8587 |
| Accuracy | 86.78% |
| Average Precision | 0.7421 |
| Precision | 83.02% |
| Recall | 51.31% |
| F1-Score | 0.6342 |

### Threshold Optimization

The classification threshold was adjusted using validation data to improve denial detection.

| Metric | Default Threshold: 0.50 | Optimized Threshold: 0.35 |
|---|---:|---:|
| Accuracy | 86.78% | 85.98% |
| Precision | 83.02% | 72.51% |
| Recall | 51.31% | 59.96% |
| F1-Score | 0.6342 | 0.6564 |

Threshold optimization improved recall and F1-score while accepting a reduction in precision and accuracy.

### Model Evaluation

The modeling workflow includes:

- ROC-AUC curves.
- Precision-recall curves.
- Average precision.
- Confusion matrices.
- Classification threshold analysis.
- Permutation feature importance.
- Probability calibration.
- Brier score.
- Subgroup performance evaluation.

Model selection and threshold optimization are based on validation results. Reused test-set results are supplementary and do not constitute a fresh independent holdout evaluation.

---

## 13. Streamlit Web Application

Mortgage USA provides an interactive interface for exploring nationwide mortgage application outcomes and model evaluation results.

### Application Pages

| Page | Functionality |
|---|---|
| Overview | National KPIs and application outcomes |
| Geography | State and county denial patterns |
| Denial Reasons | Reported reasons and co-occurrence analysis |
| Financial Analysis | Income, DTI, LTV and loan characteristics |
| Demographics | Historical denial patterns by race, ethnicity, sex and age |
| Machine Learning | Model comparison and evaluation curves |
| Model Insights | Feature importance, calibration and subgroup metrics |
| Methodology | Data sources, analytical definitions and limitations |
| Hypothetical Scenario | Historical group-level scenario exploration |

The hypothetical scenario feature uses historical aggregated denial rates. It is not a live individual-level machine learning prediction or mortgage eligibility assessment.

---

## 14. Power BI Dashboard

The Power BI component provides an executive-level view of mortgage lending outcomes using aggregated PostgreSQL analytical tables.

The dashboard design covers:

- National KPI cards.
- Application outcomes by reported sex.
- Denial rates across racial groups.
- Reported denial reasons.
- State-level lending performance.
- Income and denial-rate relationships.
- Conditional formatting against national benchmarks.

The Power BI component complements the Streamlit application by focusing on executive reporting and business intelligence.

---

## 15. Installation and Setup

### Prerequisites

- Python
- Git
- PostgreSQL, for database and analytical workflows
- Power BI Desktop, for business intelligence reporting
- Docker, for containerized workflows where configured

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd bdat-fp-hmda
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For macOS or Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Obtain Analytical Files

Ensure the following directories contain the generated analytical and model evaluation artifacts:

```text
data/processed/
results/modeling_2025_final/
```

Saved trained models are available separately in:

```text
models/hmda_2025/
```

These files may need to be obtained from the project submission package if they are not committed to GitHub.

### Step 5: Launch the Streamlit Application

```bash
python -m streamlit run app/mortgage_usa_app.py
```

Open the following address in a web browser:

http://localhost:8501

The application can display previously generated analytical results without an active PostgreSQL connection, provided the required CSV and JSON files are available.

---

## 16. Database Setup and Data Reproduction

This section is required for reproducing the data ingestion and analytical workflows, rather than simply demonstrating the application.

Create a PostgreSQL database named `mortgage_usa`.

Copy `.env.example` to `.env` and configure the database connection.

```env
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=mortgage_usa
```

Never commit the actual `.env` file.

The original schema initialization script is available at:

```text
db/schema.sql
```

The nationwide ingestion workflow uses the Python scripts in `src/`.

Example HMDA download command:

```bash
python -m src.fetch_hmda --state WI --start-year 2023 --end-year 2025
```

This example downloads data for Wisconsin. Nationwide reproduction requires processing all geographical sources included in the project.

The statistical and predictive modeling notebooks are located in the `notebooks/` directory.

Execute the statistical analysis notebook before the predictive modeling notebook when regenerating analytical results.

Full nationwide reproduction requires sufficient database storage, memory and processing time.

---

## 17. Testing and Continuous Integration

The repository includes a testing directory and GitHub Actions workflow for supporting automated validation.

Run the available tests locally:

```bash
python -m pytest
```

GitHub Actions configuration:

```text
.github/workflows/ci.yml
```

Docker configuration supports the project's containerization component where implemented.

Team members should review automated test results and resolve failures before merging changes into the main branch.

---

## 18. Team Collaboration

The project uses GitHub for collaborative development and version control.

Team members should:

- Create separate development branches.
- Commit meaningful and documented changes.
- Open pull requests before merging into the main branch.
- Review changes to shared analytical definitions.
- Maintain consistent documentation.
- Avoid committing credentials and large raw datasets.
- Coordinate tasks and decisions through Notion.

---

## 19. Project Limitations

- Detailed statistical analysis and modeling are limited to 2025.
- Block-based sampling may not perfectly represent the nationwide population.
- Public HMDA data does not provide numerical applicant credit scores.
- Reported denial reasons and other outcome-dependent variables can introduce data leakage.
- Statistical associations do not establish causation.
- Demographic differences alone do not establish discrimination.
- Subgroup performance evaluation does not establish model fairness.
- Final model generalization requires further independent and temporal validation.
- Aggregated analytical files do not support every possible combination of filters.
- The application is intended for academic research and historical analysis, not real-world mortgage approval or lending decisions.

---

## 20. Project Deliverables

| Deliverable | Location |
|---|---|
| Project overview and dataset description | README and project report |
| Dataset access | Official HMDA website |
| Sample dataset | `data/sample/` |
| Data ingestion and processing code | `src/` |
| Database scripts | `db/` |
| Statistical analysis | `notebooks/` |
| Predictive modeling | `notebooks/` |
| Streamlit application | `app/` |
| Analytical exports | `data/processed/` |
| Model evaluation results | `results/modeling_2025_final/` |
| Trained model artifacts | `models/hmda_2025/` |
| Power BI dashboard | Project submission package |
| Presentation slides | `docs/` or project submission package |
| Project report | `docs/` or project submission package |
| Automated tests | `tests/` |
| Continuous integration | `.github/workflows/` |

Large files that cannot be stored in GitHub should be provided through the approved academic submission method.

---

## 21. Contributors

**Parita Dave**

Statistical analysis, predictive modeling, data processing, database integration and interactive analytical application development.

**[Partner Name]**

Data systems architecture, collaborative development, testing, automation and business intelligence contributions, subject to final team confirmation.

---

## 22. Acknowledgements

- Georgian College — Big Data Analytics Program
- Consumer Financial Protection Bureau (CFPB)
- Federal Financial Institutions Examination Council (FFIEC)
- Open-source Python, PostgreSQL and Streamlit communities

---

## Disclaimer

Mortgage USA was developed for academic purposes. The analytical results and predictive models describe historical mortgage application outcomes and should not be used to determine individual mortgage eligibility, creditworthiness or lending decisions.

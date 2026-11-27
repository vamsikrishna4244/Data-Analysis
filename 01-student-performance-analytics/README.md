# Project 01: Student Performance Analytics System

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-FF4B4B.svg?style=for-the-badge&logo=streamlit)](https://vamsikrishna-student-performance.streamlit.app)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.1%2B-150458.svg?logo=pandas)](https://pandas.pydata.org/)
[![Pytest](https://img.shields.io/badge/Tested%20with-Pytest-0A9EDC.svg?logo=pytest)](https://pytest.org/)
[![Test Coverage](https://img.shields.io/badge/Coverage-97%25-brightgreen.svg)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🚀 **Live Interactive Demo**: Try the deployed academic analytics dashboard live at **[https://vamsikrishna-student-performance.streamlit.app](https://vamsikrishna-student-performance.streamlit.app)**

> A modular, production-grade exploratory data analysis (EDA) and academic performance analytics system built with Python, Pandas, NumPy, Matplotlib, and Seaborn.

---

## 1. Project Overview & Architectural Scope

In real-world data science and AI engineering, data rarely arrives pre-cleaned and standardized. The **Student Performance Analytics System** demonstrates an end-to-end data analytics workflow:
1. Ingesting raw administrative academic logs containing realistic data anomalies (formatting inconsistencies, duplicate records, out-of-bounds metrics, and missing values).
2. Applying an automated, auditable data cleaning and schema validation pipeline.
3. Conducting rigorous descriptive, comparative, and correlation analytics (calculating student averages, pass rates, subject rankings, and attendance regressions).
4. Persisting publication-grade analytical visualizations (Matplotlib / Seaborn).
5. Producing an executive analytical report with actionable insights for academic decision-makers.

> [!NOTE]
> This project focuses purely on classical tabular data manipulation, statistical EDA, and visualization. It introduces zero machine learning models or competitive programming algorithms.

---

## 2. Directory Architecture

```
01-student-performance-analytics/
├── data/
│   ├── raw_student_records.csv       # Synthetic raw records with controlled dirty data anomalies
│   └── cleaned_student_records.csv   # Validated, deduplicated, and imputed dataset (500 records)
├── notebooks/
│   └── student_performance_eda.ipynb # Step-by-step interactive Jupyter Notebook
├── reports/
│   └── student_performance_analytical_report.md # Executive business & academic analytical report
├── scripts/
│   └── make_notebook.py              # Reproducible notebook generator
├── src/
│   ├── __init__.py                   # Package exports
│   ├── attendance_correlation.py     # Pearson/Spearman correlation & tier analysis
│   ├── cli.py                        # Unified command-line interface
│   ├── data_cleaning.py              # Deduplication, categorical cleanup, bounds & imputation
│   ├── data_loader.py                # Schema validation & dataset structural inspection
│   ├── generate_dataset.py           # Controlled synthetic dataset generator
│   ├── performance_analytics.py      # Subject & student averages, letter grades, pass rates
│   └── visualizer.py                 # Matplotlib & Seaborn publication chart generator
├── tests/
│   ├── __init__.py
│   ├── test_attendance_correlation.py
│   ├── test_cli.py
│   ├── test_data_cleaning.py
│   ├── test_data_loader.py
│   ├── test_performance_analytics.py
│   └── test_visualizer.py
├── visualizations/                   # 300 DPI publication PNG charts
│   ├── attendance_vs_marks.png
│   ├── pass_fail_distribution.png
│   ├── performance_distribution.png
│   ├── subject_averages.png
│   └── top_performing_students.png
├── README.md
└── requirements.txt
```

---

## 3. Dataset Schema & Data Hygiene Audit

The dataset consists of academic tracking logs for secondary school students across four core disciplines (Mathematics, Science, English, and History).

| Attribute | Data Type | Description | Cleaning & Transformation Strategy |
| :--- | :--- | :--- | :--- |
| `student_id` | String | Unique student identifier | Deduplicated by primary key; duplicates pruned |
| `first_name` | String | Student given name | Whitespace stripped, Title-cased |
| `last_name` | String | Student surname | Whitespace stripped, Title-cased |
| `gender` | Categorical | Gender identity (`Female`, `Male`, `Other`) | Normalized from dirty casings (`"f"`, `"MALE "`, etc.) |
| `grade_level` | Categorical | Academic class (`Grade 10`, `Grade 11`, `Grade 12`) | Regex parsed from variations (`"10"`, `"Gr 11"`) |
| `math_score` | Float | Mathematics exam percentage $[0, 100]$ | Clamped to bounds, missing values imputed via median |
| `science_score` | Float | Science exam percentage $[0, 100]$ | Clamped to bounds, missing values imputed via median |
| `english_score` | Float | English exam percentage $[0, 100]$ | Validated numeric percentage |
| `history_score` | Float | History exam percentage $[0, 100]$ | Validated numeric percentage |
| `attendance_rate` | Float | Academic year attendance rate $[0, 100]$ | Converted from dirty strings (`"92%"`), clamped to bounds |
| `study_hours_weekly`| Float | Self-study hours per week | Non-negative validation |
| `extra_curricular` | Boolean/String| Extracurricular activity status (`Yes`, `No`) | Standardized from boolean variants |

---

## 4. Key Analytical Insights

1. **Attendance Strongly Predicts Performance**:
   - **Pearson $r = +0.765$**, **Spearman $\rho = +0.839$**, **$R^2 = 0.586$**.
   - Students in the **Critical Risk Tier (< 75% attendance)** averaged **65.3%**, while students with **$\ge 95\%$ attendance** averaged **92.1%** (a 26.8 point spread).
2. **Subject Dispersion**:
   - Quantitative subjects (Mathematics: $\sigma = 13.07\%$; Science: $\sigma = 12.68\%$) exhibited greater performance variance than humanities (English: $\sigma = 10.52\%$).
3. **High Overall Achievement**:
   - The cohort attained an overall average score of **78.34%** with a **99.8% pass rate** ($\ge 50\%$) and a **59.6% distinction rate** ($\ge 75\%$).

---

## 5. Visual Artifact Gallery

| Chart Title | File Reference | Primary Analytical Value |
| :--- | :--- | :--- |
| **Subject-Wise Averages** | `visualizations/subject_averages.png` | Compares mean score and standard deviation error bars across disciplines against the 50% pass mark. |
| **Performance Distribution** | `visualizations/performance_distribution.png` | Histogram and Kernel Density Estimation (KDE) demonstrating cohort score distribution and central tendencies. |
| **Pass vs. Fail Breakdown** | `visualizations/pass_fail_distribution.png` | Stacked proportional bar chart showing pass vs fail percentages by subject and cohort-wide. |
| **Attendance vs. Marks** | `visualizations/attendance_vs_marks.png` | Scatter plot and fitted linear regression line illustrating the positive correlation ($r = +0.765$). |
| **Top Performing Students** | `visualizations/top_performing_students.png` | Horizontal bar ranking of the top 10 academic achievers across the cohort. |

---

## 6. Installation & CLI Execution

### Dependencies
Install the required packages within Python 3.11+:
```bash
pip install -r requirements.txt
```

### CLI Commands

Execute the unified CLI runner:

```bash
# Run end-to-end demo (inspect -> clean -> analyze -> visualize -> report summary)
python -m src.cli demo

# Inspect raw dataset hygiene
python -m src.cli inspect --data data/raw_student_records.csv

# Run automated cleaning pipeline
python -m src.cli clean --raw data/raw_student_records.csv --out data/cleaned_student_records.csv

# Compute statistical and correlation metrics
python -m src.cli analyze --data data/cleaned_student_records.csv

# Generate publication-grade figures
python -m src.cli visualize --data data/cleaned_student_records.csv --out-dir visualizations
```

---

## 7. Testing & Quality Assurance

The test suite validates data loading, error handling, cleaning edge cases, statistical calculations, regression analysis, visualizer outputs, and CLI subcommands:

```bash
pytest --cov=src --cov-report=term-missing
```

### Coverage Summary

```
Name                            Stmts   Miss  Cover   Missing
-------------------------------------------------------------
src\__init__.py                     6      0   100%
src\attendance_correlation.py      82      5    94%   163-165, 184-185
src\cli.py                        107      6    94%   16, 107-109, 156, 168
src\data_cleaning.py              137      3    98%   166-167, 209
src\data_loader.py                 56      2    96%   103, 145
src\generate_dataset.py            75      3    96%   169-171
src\performance_analytics.py      103      2    98%   126, 302
src\visualizer.py                 148      1    99%   281
-------------------------------------------------------------
TOTAL                             714     22    97%
============================= 33 passed in 18.05s =============================
```


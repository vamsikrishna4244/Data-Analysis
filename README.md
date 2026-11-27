# Data Analysis & Exploratory Data Analysis (EDA) Portfolio

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-FF4B4B.svg?style=for-the-badge&logo=streamlit)](https://vamsikrishna-student-performance.streamlit.app)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.1%2B-150458.svg?logo=pandas)](https://pandas.pydata.org/)
[![Plotly](https://img.shields.io/badge/Plotly-5.15%2B-3F4F75.svg?logo=plotly)](https://plotly.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> 🚀 **Live Interactive App**: Try the project live in your browser: **[https://vamsikrishna-student-performance.streamlit.app](https://vamsikrishna-student-performance.streamlit.app)**

A curated repository of production-grade Data Analysis and Exploratory Data Analysis (EDA) projects demonstrating rigorous schema validation, automated data cleaning, statistical hypothesis exploration, business intelligence, and interactive web deployments.

---

## Repository Projects

| Project | Domain & Task | Techniques & Analytics | Key Metrics | Live Demo |
| :--- | :--- | :--- | :--- | :---: |
| [**01. Student Performance Analytics System**](./01-student-performance-analytics/) | Academic Analytics (Exploratory Data Analysis) | Missing Imputation, Attendance Correlation, Grade Tiers | $N = 500$, $r = 0.725$, $97\%$ Coverage | [🚀 Launch App](https://vamsikrishna-student-performance.streamlit.app) |

---

## Project Overviews

### Project 01: Student Performance Analytics System
The **Student Performance Analytics System** demonstrates an end-to-end data analytics pipeline applied to educational records.
- **Automated Data Hygiene**: Ingestion schema validation, deduplication, out-of-bounds score rectification, and missing-value imputation.
- **Academic Performance Analytics**: Evaluates student and subject score averages, letter grades (A-F), and pass/fail distributions.
- **Attendance-Performance Correlation**: Analyzes the statistical relationship between attendance and final academic performance using Pearson and Spearman coefficients.
- **Interactive Web App**: A production-grade Streamlit analytical dashboard featuring real-time grade filters, attendance sliders, interactive Plotly charts, and student report cards.
- **Robust Quality**: 22/22 unit tests passing with 97% code coverage.

---

## Quickstart Guide

### 1. Clone the Repository
```bash
git clone https://github.com/vamsikrishna4244/Data-Analysis.git
cd Data-Analysis
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 3. Run Student Performance Analytics Project
```bash
cd 01-student-performance-analytics
pip install -r requirements.txt

# Run automated unit tests with code coverage
pytest --cov=src --cov-report=term-missing

# Launch interactive Streamlit application
streamlit run streamlit_app.py
```

---

## Deploying on Streamlit Community Cloud

Each project in this repository can be deployed as a standalone application on [Streamlit Community Cloud](https://share.streamlit.io):

1. Sign in to **Streamlit Community Cloud** with GitHub.
2. Click **"New app"**.
3. Configure repository settings:
   - **Repository:** `vamsikrishna4244/Data-Analysis`
   - **Branch:** `main`
   - **Main file path:** `01-student-performance-analytics/streamlit_app.py` *(or `app.py`)*
   - **App URL (optional):** `vamsikrishna-student-performance`
4. Click **Deploy!**

---

## License

This repository is distributed under the [MIT License](LICENSE).

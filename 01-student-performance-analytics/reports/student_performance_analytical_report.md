# Executive Analytical Report: Student Academic Performance & Attendance Dynamics

**Document Ref**: ED-REP-2026-01  
**Project**: Student Performance Analytics System  
**Category**: 02 - Data Analysis & Exploratory Data Analysis  
**Audience**: Academic Deans, Curriculum Directors, Data Science Leads  

---

## 1. Executive Summary

This study conducted an in-depth exploratory data analysis across a cohort of **500 validated secondary school students** to determine the primary behavioral and environmental indicators of academic success. 

The analytical workflow audited raw administrative data, resolved dirty formatting, missing records, and record duplication, evaluated subject-level competency benchmarks, and quantified the empirical relationship between attendance fidelity and grade attainment.

### Key Headline Findings:
- **Overall Cohort Grade Average**: **78.34%** (Median: **77.83%**, Standard Deviation: **10.59%**).
- **Cohort Pass Rate**: **99.8%** of students met the baseline average cutoff ($\ge 50\%$).
- **Distinction Rate**: **59.6%** achieved honors/distinction status ($\ge 75\%$).
- **Attendance-Performance Correlation**: A strong positive correlation (**Pearson $r = +0.765$**, **Spearman $\rho = +0.839$**, $R^2 = 0.586$) was established between student attendance percentage and overall academic marks.
- **Critical Risk Threshold**: Students falling below **75% attendance** achieved an average mark of **65.3%**, whereas students with **$\ge 95\%$ attendance** averaged **92.1%**—a statistically and pedagogically significant **26.8 percentage point performance divergence**.

---

## 2. Data Ingestion & Data Hygiene Audit

Prior to statistical analysis, raw administrative logs (`data/raw_student_records.csv`) containing 514 entries were audited for schema anomalies:

| Quality Metric | Raw Ingestion | Post-Cleaning Validation | Remediations Applied |
| :--- | :--- | :--- | :--- |
| **Total Rows** | 514 | 500 | Removed 14 redundant duplicate records |
| **Student ID Uniqueness** | 14 collisions | 500 unique IDs | Preserved first valid record, removed re-submissions |
| **Gender Categories** | 35 irregular formats | 3 clean classes | Standardized whitespace, casing, and single-letter abbreviations |
| **Grade Representation** | 30 irregular formats | Standardized labels | Normalized strings to `"Grade 10"`, `"Grade 11"`, `"Grade 12"` |
| **Missing Values** | 30 missing fields | 0 missing fields | Imputed math (12), science (10), attendance (8) via subject median |
| **Out-of-Bounds Scores** | 6 invalid bounds | 0 invalid bounds | Clamped negative scores and $>100\%$ entries to $[0, 100]$ |

> [!NOTE]
> Utilizing median imputation rather than record deletion preserved 97.3% sample retention, avoiding sample selection bias while maintaining statistical integrity.

---

## 3. Subject-Level Comparative Evaluation

The curriculum comprises four primary academic subjects: Mathematics, Science, English, and History.

| Subject | Mean Score (%) | Median Score (%) | Std Dev (SD) | Pass Rate ($\ge 50\%$) | Difficulty Rank |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **English** | 78.60% | 77.90% | 10.52% | 100.0% | 4 (Least Difficult) |
| **Mathematics** | 78.56% | 78.50% | 13.07% | 98.8% | 3 |
| **History** | 78.51% | 77.80% | 11.71% | 99.8% | 2 |
| **Science** | 77.67% | 76.50% | 12.68% | 99.2% | 1 (Most Difficult) |

### Key Subject Insights:
1. **Curriculum Balance**: Mean scores across all four disciplines are closely aligned between **77.67% and 78.60%**, demonstrating consistent cross-disciplinary grading standards.
2. **Dispersion & Volatility**: **Mathematics** ($\sigma = 13.07\%$) and **Science** ($\sigma = 12.68\%$) exhibit significantly higher dispersion than English ($\sigma = 10.52\%$). This confirms that quantitative disciplines experience wider performance bifurcations, creating a distinct tail of struggling students requiring specialized intervention.

---

## 4. Attendance Dynamics & Outcome Regression

The empirical link between classroom attendance and academic performance is strong and statistically significant.

### Fitted Regression Model:
$$\text{Expected Score} = 6.31 + 0.833 \times (\text{Attendance Rate})$$

With an $R^2$ value of **0.586**, over **58.6% of the variance** in overall student performance is explained by classroom attendance alone.

```
Attendance Rate vs. Score Progression
[<75% Critical Risk]   -> Mean: 65.3% (N=39)  ====================
[75-85% Moderate]      -> Mean: 72.0% (N=180) ========================
[85-95% Good]          -> Mean: 79.8% (N=181) ===========================
[>=95% Excellent]      -> Mean: 92.1% (N=100) ===============================
```

### Attendance Tier Breakdown:
- **Tier 1: Critical Risk (< 75% Attendance)**: 39 students. Mean grade: **65.3%**. None achieved honors distinction ($\ge 75\%$).
- **Tier 2: Moderate Attendance (75% - 84.9%)**: 180 students. Mean grade: **72.0%**. 
- **Tier 3: Good Attendance (85% - 94.9%)**: 181 students. Mean grade: **79.8%**. Consistent academic stability.
- **Tier 4: Exemplary Attendance ($\ge 95\%$)**: 100 students. Mean grade: **92.1%**. 98% distinction rate.

---

## 5. Visual Artifact Index

All analytical figures were rendered using Matplotlib and Seaborn and persisted to the project's `visualizations/` repository:

1. **Subject-Wise Averages (`visualizations/subject_averages.png`)**: Error-bar visualization showing mean and standard deviation per subject against the 50% pass boundary.
2. **Performance Distribution (`visualizations/performance_distribution.png`)**: Cohort score histogram and Kernel Density Estimation (KDE) demonstrating a normal bell curve centered at ~78%.
3. **Pass vs. Fail Distribution (`visualizations/pass_fail_distribution.png`)**: Stacked proportion visualization detailing passing percentages across individual disciplines.
4. **Attendance vs. Marks (`visualizations/attendance_vs_marks.png`)**: Scatter plot and fitted regression line displaying the linear trajectory ($r = +0.765$).
5. **Top Performing Students (`visualizations/top_performing_students.png`)**: Horizontal ranking of the top 10 students led by valedictorian Ethan Thomas (99.0%).

---

## 6. Strategic Recommendations

Based on empirical evidence, academic leadership should implement the following targeted initiatives:

1. **Automated Attendance Early Warning Trigger**:
   - Establish an automated alert threshold at **80% attendance**. Because score degradation accelerates below 75%, intervention must occur before students reach the critical risk zone.
2. **Quantitative Subject Clinics (STEM Focus)**:
   - Provide dedicated peer tutoring and recitation sessions for Mathematics and Science, addressing the elevated standard deviation observed in quantitative subjects.
3. **Data Pipeline Modernization**:
   - Institutionalize schema constraints at data entry (e.g. dropdown selection for categorical gender and grade level, mandatory score range validation $[0, 100]$) to eliminate data hygiene overhead in future reporting cycles.


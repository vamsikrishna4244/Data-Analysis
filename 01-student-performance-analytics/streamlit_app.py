"""
Streamlit Web Application: Student Academic Performance Analytics.

Interactive exploratory data analysis, attendance correlation, subject benchmarking,
and academic outcome reporting dashboard.
"""

from __future__ import annotations
from pathlib import Path
import sys

# Ensure project root in sys.path
root_dir = Path(__file__).resolve().parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from src.data_loader import load_student_dataset
from src.data_cleaning import clean_student_records
from src.performance_analytics import (
    calculate_student_averages,
    calculate_subject_averages,
    get_top_performing_students,
    calculate_pass_percentages,
)
from src.attendance_correlation import analyze_attendance_performance_relationship


@st.cache_data
def get_cleaned_data() -> pd.DataFrame:
    """Load and clean dataset with caching."""
    data_path = root_dir / "data" / "cleaned_student_records.csv"
    if not data_path.exists():
        raw_path = root_dir / "data" / "raw_student_records.csv"
        raw_df = load_student_dataset(raw_path)
        cleaned_df, _ = clean_student_records(raw_df)
    else:
        cleaned_df = pd.read_csv(data_path)
    return cleaned_df


def main() -> None:
    """Main Streamlit dashboard application."""
    st.set_page_config(
        page_title="Student Performance Analytics | EDA",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Header Banner
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 1.5rem 2rem; border-radius: 12px; color: white; margin-bottom: 1.5rem;">
            <h1 style="margin: 0; font-size: 2rem;">🎓 Student Academic Performance Analytics</h1>
            <p style="margin: 0.3rem 0 0 0; opacity: 0.9;">
                Exploratory Data Analysis • Attendance Correlation • Subject Benchmarking • Pass/Fail Rates
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    raw_df = get_cleaned_data()

    # Sidebar Filter Controls
    st.sidebar.markdown("### 🎛️ Filter Controls")
    
    # Grade filter
    grades = sorted(raw_df["grade_level"].unique().tolist())
    selected_grades = st.sidebar.multiselect("Grade Levels", options=grades, default=grades)
    
    # Gender filter
    genders = sorted(raw_df["gender"].unique().tolist())
    selected_genders = st.sidebar.multiselect("Gender", options=genders, default=genders)

    # Pass mark threshold
    pass_threshold = st.sidebar.slider("Passing Score Threshold", min_value=40.0, max_value=75.0, value=50.0, step=1.0)

    # Apply filters
    filtered_df = raw_df[
        raw_df["grade_level"].isin(selected_grades) &
        raw_df["gender"].isin(selected_genders)
    ].copy()

    if filtered_df.empty:
        st.warning("No student records match the selected filters. Please expand your filter selections.")
        return

    # Calculate student averages & performance
    student_df = calculate_student_averages(filtered_df, pass_threshold=pass_threshold)
    pass_rates = calculate_pass_percentages(student_df, pass_threshold=pass_threshold)
    corr_results = analyze_attendance_performance_relationship(student_df)

    # Top KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Enrolled Students",
            value=f"{len(student_df):,}",
            help="Total number of active students under current filters.",
        )
    with col2:
        mean_score = student_df["average_score"].mean()
        st.metric(
            label="Mean Overall Score",
            value=f"{mean_score:.1f}%",
            delta=f"Std: {student_df['average_score'].std():.1f}",
            help="Mean academic score across all evaluated subjects.",
        )
    with col3:
        overall_pass_pct = pass_rates.get("overall_pass_rate", pass_rates.get("overall_average", 0.0))
        st.metric(
            label="Overall Pass Rate",
            value=f"{overall_pass_pct:.1f}%",
            delta=f"Threshold: {pass_threshold:.0f} pts",
            help=f"Percentage of students with overall average >= {pass_threshold}%.",
        )
    with col4:
        r_val = corr_results.pearson_correlation_overall
        st.metric(
            label="Attendance Correlation",
            value=f"r = {r_val:+.3f}",
            help="Pearson correlation between student attendance rate and overall academic score.",
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Tabbed Views
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Subject Benchmarks & Distributions",
        "🎯 Attendance Impact & Correlation",
        "🏆 Top Academic Performers",
        "📋 Data Inspector & Export",
    ])

    # Tab 1: Subject Benchmarks & Distributions
    with tab1:
        st.subheader("Subject-Wise Performance & Score Distributions")
        
        subj_stats = calculate_subject_averages(student_df)
        subj_df = subj_stats.reset_index().rename(columns={"subject": "Subject", "mean": "Mean Score"})
        subj_df["Subject Clean"] = subj_df["Subject"].str.replace("_score", "").str.title()

        col_b1, col_b2 = st.columns([1, 1])
        with col_b1:
            fig_bar = px.bar(
                subj_df,
                x="Subject Clean",
                y="Mean Score",
                color="Mean Score",
                color_continuous_scale="Blues",
                title="Subject-Wise Mean Scores",
                text_auto=".1f",
            )
            fig_bar.update_layout(template="plotly_white", xaxis_title="Subject", yaxis_title="Mean Score (%)")
            st.plotly_chart(fig_bar, use_container_width=True)

        with col_b2:
            fig_hist = px.histogram(
                student_df,
                x="average_score",
                nbins=25,
                color="grade_level",
                marginal="box",
                title="Overall Performance Score Distribution by Grade",
            )
            fig_hist.update_layout(template="plotly_white", xaxis_title="Overall Average Score (%)")
            st.plotly_chart(fig_hist, use_container_width=True)

    # Tab 2: Attendance Impact
    with tab2:
        st.subheader("Attendance Rate vs. Academic Achievement")
        st.markdown(
            f"Statistically significant positive relationship (**Pearson r = {r_val:+.3f}**, "
            f"**R² = {corr_results.r_squared:.3f}**)."
        )

        fig_scatter = px.scatter(
            student_df,
            x="attendance_rate",
            y="average_score",
            color="grade_level",
            size="average_score",
            title="Attendance Percentage vs. Overall Academic Score (OLS Trendline)",
            labels={"attendance_rate": "Attendance Rate (%)", "average_score": "Overall Score (%)"},
            hover_data=["student_id", "first_name", "last_name"],
        )
        if len(student_df) >= 2:
            x_min = float(student_df["attendance_rate"].min())
            x_max = float(student_df["attendance_rate"].max())
            x_line = [x_min, x_max]
            y_line = [
                corr_results.regression_intercept + corr_results.regression_slope * x_min,
                corr_results.regression_intercept + corr_results.regression_slope * x_max,
            ]
            fig_scatter.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines",
                    name=f"OLS Trendline (R² = {corr_results.r_squared:.2f})",
                    line=dict(color="#e74c3c", width=2.5, dash="dash"),
                )
            )
        fig_scatter.update_layout(template="plotly_white")
        st.plotly_chart(fig_scatter, use_container_width=True)

        # Subject-wise attendance correlation breakdown
        corr_rows = []
        for s_col, r_score in corr_results.subject_correlations.items():
            sub_name = s_col.replace("_score", "").title()
            corr_rows.append({
                "Subject": sub_name,
                "Pearson Correlation (r)": round(r_score, 3),
            })
        st.table(pd.DataFrame(corr_rows))

    # Tab 3: Top Performers
    with tab3:
        st.subheader("Academic Honor Roll: Top Performing Students")
        top_n = st.slider("Number of Top Performers to Display", min_value=5, max_value=50, value=15)
        top_students = get_top_performing_students(student_df, n=top_n)
        
        display_top = top_students[["student_id", "first_name", "last_name", "grade_level", "attendance_rate", "average_score", "grade"]].copy()
        display_top["attendance_rate"] = display_top["attendance_rate"].apply(lambda x: f"{x:.1f}%")
        display_top["average_score"] = display_top["average_score"].apply(lambda x: f"{x:.2f}%")
        display_top.columns = ["Student ID", "First Name", "Last Name", "Grade", "Attendance", "Overall Score", "Letter Grade"]
        st.dataframe(display_top, use_container_width=True, hide_index=True)

    # Tab 4: Data Inspector
    with tab4:
        st.subheader("Cleaned Dataset Inspection & Export")
        search_query = st.text_input("Search by Student ID or Name:", "")
        if search_query:
            mask = (
                student_df["student_id"].str.contains(search_query, case=False, na=False) |
                student_df["first_name"].str.contains(search_query, case=False, na=False) |
                student_df["last_name"].str.contains(search_query, case=False, na=False)
            )
            inspect_df = student_df[mask]
        else:
            inspect_df = student_df

        st.dataframe(inspect_df, use_container_width=True)
        csv_bytes = inspect_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv_bytes,
            file_name="student_performance_filtered.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()

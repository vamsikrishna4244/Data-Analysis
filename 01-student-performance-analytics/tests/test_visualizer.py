"""Unit tests for visualizer module."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import pytest
from src.performance_analytics import (
    calculate_student_averages,
    calculate_subject_averages,
    calculate_pass_percentages,
    get_top_performing_students,
)
from src.visualizer import StudentPerformanceVisualizer


@pytest.fixture
def clean_sample_data() -> pd.DataFrame:
    """Fixture providing clean student dataframe."""
    return pd.DataFrame({
        "student_id": [f"STU-{i}" for i in range(1, 15)],
        "first_name": [f"First{i}" for i in range(1, 15)],
        "last_name": [f"Last{i}" for i in range(1, 15)],
        "math_score": [50 + i * 3 for i in range(14)],
        "science_score": [48 + i * 3.2 for i in range(14)],
        "english_score": [55 + i * 2.8 for i in range(14)],
        "history_score": [52 + i * 3.1 for i in range(14)],
        "attendance_rate": [60 + i * 2.8 for i in range(14)],
    })


def test_plot_subject_averages(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test generating and saving subject averages bar plot."""
    viz = StudentPerformanceVisualizer()
    subject_stats = calculate_subject_averages(clean_sample_data)
    save_file = tmp_path / "subject_averages.png"

    fig = viz.plot_subject_averages(subject_stats, save_path=save_file)
    assert isinstance(fig, plt.Figure)
    assert save_file.exists()
    plt.close(fig)


def test_plot_performance_distribution(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test generating and saving student performance distribution plot."""
    viz = StudentPerformanceVisualizer()
    df_with_avg = calculate_student_averages(clean_sample_data)
    save_file = tmp_path / "perf_dist.png"

    fig = viz.plot_performance_distribution(df_with_avg, save_path=save_file)
    assert isinstance(fig, plt.Figure)
    assert save_file.exists()
    plt.close(fig)


def test_plot_pass_fail_distribution(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test pass vs fail proportion chart."""
    viz = StudentPerformanceVisualizer()
    pass_rates = calculate_pass_percentages(clean_sample_data)
    save_file = tmp_path / "pass_fail.png"

    fig = viz.plot_pass_fail_distribution(pass_rates, save_path=save_file)
    assert isinstance(fig, plt.Figure)
    assert save_file.exists()
    plt.close(fig)


def test_plot_attendance_vs_marks(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test attendance vs marks regression scatter plot."""
    viz = StudentPerformanceVisualizer()
    df_with_avg = calculate_student_averages(clean_sample_data)
    save_file = tmp_path / "att_vs_marks.png"

    fig = viz.plot_attendance_vs_marks(df_with_avg, save_path=save_file)
    assert isinstance(fig, plt.Figure)
    assert save_file.exists()
    plt.close(fig)


def test_plot_top_students(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test horizontal bar chart of top students."""
    viz = StudentPerformanceVisualizer()
    df_with_avg = calculate_student_averages(clean_sample_data)
    top_10 = get_top_performing_students(df_with_avg, n=10)
    save_file = tmp_path / "top_students.png"

    fig = viz.plot_top_students(top_10, save_path=save_file)
    assert isinstance(fig, plt.Figure)
    assert save_file.exists()
    plt.close(fig)


def test_generate_all_visualizations(clean_sample_data: pd.DataFrame, tmp_path: Path) -> None:
    """Test bulk generation of all 5 figures."""
    viz = StudentPerformanceVisualizer()
    saved = viz.generate_all_visualizations(clean_sample_data, output_dir=tmp_path)

    assert len(saved) == 5
    for key, path in saved.items():
        assert Path(path).exists()


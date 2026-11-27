"""
Academic Performance Visualization Suite.

Generates publication-quality charts for academic distributions,
subject comparisons, pass-fail rates, attendance regressions, and top performers.
"""

from __future__ import annotations
from pathlib import Path
from typing import Any
import matplotlib
matplotlib.use("Agg")  # Enforce headless rendering
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


class StudentPerformanceVisualizer:
    """Generates and persists publication-grade analytical charts for academic performance."""

    def __init__(self, style: str = "whitegrid") -> None:
        """Initialize visualizer with Seaborn style and high-resolution defaults."""
        sns.set_theme(style=style, font="sans-serif")
        plt.rcParams.update({
            "figure.autolayout": True,
            "axes.titlesize": 14,
            "axes.labelsize": 12,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
        })

    def plot_subject_averages(
        self,
        subject_stats: pd.DataFrame,
        save_path: str | Path | None = None,
    ) -> plt.Figure:
        """Generate a bar chart showing subject-wise average marks with std error bars.

        Parameters
        ----------
        subject_stats : pd.DataFrame
            DataFrame indexed by subject with 'mean' and 'std' columns.
        save_path : str | Path | None
            File path to save the chart PNG.

        Returns
        -------
        plt.Figure
            The matplotlib figure object.
        """
        fig, ax = plt.subplots(figsize=(8, 5), dpi=300)

        clean_labels = [s.replace("_score", "").replace("_", " ").title() for s in subject_stats.index]
        means = subject_stats["mean"].to_numpy()
        stds = subject_stats["std"].to_numpy()
        colors = sns.color_palette("mako", len(means))

        bars = ax.bar(clean_labels, means, yerr=stds, capsize=5, color=colors, edgecolor="black", alpha=0.85)

        for bar, mean in zip(bars, means):
            yval = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                yval / 2.0,
                f"{mean:.1f}",
                ha="center",
                va="center",
                color="white",
                fontweight="bold",
                fontsize=11,
            )

        ax.set_ylim(0, 105)
        ax.set_ylabel("Average Score (%)")
        ax.set_title("Subject-Wise Academic Performance (Mean ± 1 SD)")
        ax.axhline(50, color="crimson", linestyle="--", linewidth=1.2, label="Pass Cutoff (50%)")
        ax.legend(loc="upper right")

        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(p, dpi=300, bbox_inches="tight")

        return fig

    def plot_performance_distribution(
        self,
        df: pd.DataFrame,
        score_column: str = "average_score",
        save_path: str | Path | None = None,
    ) -> plt.Figure:
        """Plot the student performance distribution with histogram, KDE, and quartiles.

        Parameters
        ----------
        df : pd.DataFrame
            Student records DataFrame.
        score_column : str
            Name of overall score column.
        save_path : str | Path | None
            File path to save the chart PNG.

        Returns
        -------
        plt.Figure
            The matplotlib figure object.
        """
        fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

        scores = df[score_column].dropna()
        mean_val = float(scores.mean())
        median_val = float(scores.median())

        sns.histplot(scores, kde=True, color="#2b5c8f", bins=20, ax=ax, edgecolor="white", alpha=0.6)

        ax.axvline(mean_val, color="#d95f02", linestyle="--", linewidth=2.0, label=f"Mean: {mean_val:.1f}")
        ax.axvline(median_val, color="#1b9e77", linestyle="-.", linewidth=2.0, label=f"Median: {median_val:.1f}")
        ax.axvline(50, color="crimson", linestyle=":", linewidth=1.5, label="Pass Cutoff (50)")

        ax.set_xlabel("Overall Academic Average (%)")
        ax.set_ylabel("Student Count")
        ax.set_title("Student Academic Performance Distribution")
        ax.legend(loc="upper left")

        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(p, dpi=300, bbox_inches="tight")

        return fig

    def plot_pass_fail_distribution(
        self,
        pass_rates: dict[str, float],
        save_path: str | Path | None = None,
    ) -> plt.Figure:
        """Plot pass vs fail distribution across individual subjects and overall.

        Parameters
        ----------
        pass_rates : dict[str, float]
            Dictionary containing pass rates from calculate_pass_percentages.
        save_path : str | Path | None
            File path to save the chart PNG.

        Returns
        -------
        plt.Figure
            The matplotlib figure object.
        """
        fig, ax = plt.subplots(figsize=(8, 5), dpi=300)

        # Filter out overall composites, focus on subjects
        keys = [k for k in pass_rates if k.endswith("_pass_rate")]
        display_labels = [k.replace("_score_pass_rate", "").replace("_pass_rate", "").title() for k in keys]
        pass_vals = [pass_rates[k] for k in keys]
        fail_vals = [round(100.0 - v, 2) for v in pass_vals]

        x = np.arange(len(display_labels))
        width = 0.55

        ax.bar(x, pass_vals, width, label="Passed (%)", color="#2a9d8f", edgecolor="black")
        ax.bar(x, fail_vals, width, bottom=pass_vals, label="Failed (%)", color="#e76f51", edgecolor="black")

        for idx, (p_val, f_val) in enumerate(zip(pass_vals, fail_vals)):
            if p_val > 10:
                ax.text(idx, p_val / 2.0, f"{p_val:.1f}%", ha="center", va="center", color="white", fontweight="bold")
            if f_val > 5:
                ax.text(idx, p_val + (f_val / 2.0), f"{f_val:.1f}%", ha="center", va="center", color="white", fontweight="bold")

        ax.set_ylabel("Proportion (%)")
        ax.set_title("Subject & Overall Pass vs. Fail Proportions")
        ax.set_xticks(x)
        ax.set_xticklabels(display_labels)
        ax.set_ylim(0, 100)
        ax.legend(loc="lower right")

        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(p, dpi=300, bbox_inches="tight")

        return fig

    def plot_attendance_vs_marks(
        self,
        df: pd.DataFrame,
        attendance_col: str = "attendance_rate",
        score_col: str = "average_score",
        save_path: str | Path | None = None,
    ) -> plt.Figure:
        """Plot scatter plot with regression trendline of attendance rate vs academic score.

        Parameters
        ----------
        df : pd.DataFrame
            Student records DataFrame.
        attendance_col : str
            Attendance rate column.
        score_col : str
            Score column.
        save_path : str | Path | None
            File path to save the chart PNG.

        Returns
        -------
        plt.Figure
            The matplotlib figure object.
        """
        fig, ax = plt.subplots(figsize=(8, 6), dpi=300)

        valid = df.dropna(subset=[attendance_col, score_col])
        x = valid[attendance_col].to_numpy(dtype=float)
        y = valid[score_col].to_numpy(dtype=float)

        # Pearson correlation
        r_val = float(np.corrcoef(x, y)[0, 1])

        sns.regplot(
            data=valid,
            x=attendance_col,
            y=score_col,
            ax=ax,
            scatter_kws={"alpha": 0.55, "color": "#2c3e50", "s": 35},
            line_kws={"color": "#e74c3c", "linewidth": 2.2, "label": f"Linear Fit (r = {r_val:+.2f})"},
        )

        ax.set_xlabel("Attendance Rate (%)")
        ax.set_ylabel("Overall Average Score (%)")
        ax.set_title("Attendance Rate vs. Academic Performance")
        ax.set_xlim(50, 102)
        ax.set_ylim(15, 105)
        ax.axhline(50, color="gray", linestyle="--", alpha=0.7, label="Passing Threshold")
        ax.axvline(75, color="orange", linestyle=":", alpha=0.9, label="75% Attendance Benchmark")
        ax.legend(loc="upper left")

        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(p, dpi=300, bbox_inches="tight")

        return fig

    def plot_top_students(
        self,
        top_students: pd.DataFrame,
        name_col: str = "student_id",
        score_col: str = "average_score",
        save_path: str | Path | None = None,
    ) -> plt.Figure:
        """Plot horizontal bar chart of top performing students.

        Parameters
        ----------
        top_students : pd.DataFrame
            Top student records.
        name_col : str
            Column for student identifier or name.
        score_col : str
            Column for score.
        save_path : str | Path | None
            File path to save the chart PNG.

        Returns
        -------
        plt.Figure
            The matplotlib figure object.
        """
        fig, ax = plt.subplots(figsize=(9, 5), dpi=300)

        reversed_df = top_students.iloc[::-1].copy()

        # Construct display name
        if "first_name" in reversed_df.columns and "last_name" in reversed_df.columns:
            labels = [
                f"{row.get('first_name', '')} {row.get('last_name', '')} ({row.get('student_id', '')})"
                for _, row in reversed_df.iterrows()
            ]
        else:
            labels = reversed_df[name_col].astype(str).tolist()

        scores = reversed_df[score_col].to_numpy(dtype=float)
        palette = sns.color_palette("viridis", len(scores))

        bars = ax.barh(labels, scores, color=palette, edgecolor="black", alpha=0.85)

        for bar, score in zip(bars, scores):
            ax.text(
                bar.get_width() - 4.0,
                bar.get_y() + bar.get_height() / 2.0,
                f"{score:.1f}%",
                ha="right",
                va="center",
                color="white",
                fontweight="bold",
                fontsize=9.5,
            )

        ax.set_xlim(0, 105)
        ax.set_xlabel("Overall Average Score (%)")
        ax.set_title(f"Top {len(top_students)} Performing Students")

        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(p, dpi=300, bbox_inches="tight")

        return fig

    def generate_all_visualizations(
        self,
        df: pd.DataFrame,
        output_dir: str | Path,
        subject_columns: list[str] | None = None,
    ) -> dict[str, Path]:
        """Generate and save all 5 required analytical charts to output directory.

        Parameters
        ----------
        df : pd.DataFrame
            Cleaned and processed student records DataFrame.
        output_dir : str | Path
            Directory to save PNG files.
        subject_columns : list[str] | None
            Subject column names.

        Returns
        -------
        dict[str, Path]
            Mapping of chart identifiers to generated file paths.
        """
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        from .performance_analytics import (
            calculate_student_averages,
            calculate_subject_averages,
            calculate_pass_percentages,
            get_top_performing_students,
        )

        processed = df
        if "average_score" not in processed.columns:
            processed = calculate_student_averages(processed, subject_columns=subject_columns)

        subject_stats = calculate_subject_averages(processed, subject_columns=subject_columns)
        pass_rates = calculate_pass_percentages(processed, subject_columns=subject_columns)
        top_10 = get_top_performing_students(processed, n=10)

        saved_files: dict[str, Path] = {}

        # 1. Subject averages
        p1 = out_path / "subject_averages.png"
        f1 = self.plot_subject_averages(subject_stats, save_path=p1)
        plt.close(f1)
        saved_files["subject_averages"] = p1

        # 2. Performance distribution
        p2 = out_path / "performance_distribution.png"
        f2 = self.plot_performance_distribution(processed, save_path=p2)
        plt.close(f2)
        saved_files["performance_distribution"] = p2

        # 3. Pass/fail distribution
        p3 = out_path / "pass_fail_distribution.png"
        f3 = self.plot_pass_fail_distribution(pass_rates, save_path=p3)
        plt.close(f3)
        saved_files["pass_fail_distribution"] = p3

        # 4. Attendance vs marks
        p4 = out_path / "attendance_vs_marks.png"
        f4 = self.plot_attendance_vs_marks(processed, save_path=p4)
        plt.close(f4)
        saved_files["attendance_vs_marks"] = p4

        # 5. Top performers
        p5 = out_path / "top_performing_students.png"
        f5 = self.plot_top_students(top_10, save_path=p5)
        plt.close(f5)
        saved_files["top_performing_students"] = p5

        return saved_files


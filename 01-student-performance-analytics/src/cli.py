"""
Command-Line Interface (CLI) for Student Performance Analytics.

Provides commands to inspect raw records, run the automated cleaning pipeline,
compute statistical summaries, generate publication charts, and produce analytical reports.
"""

from __future__ import annotations
import argparse
from pathlib import Path
import sys

# Ensure project root is in sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from src.data_loader import load_student_dataset, inspect_dataset
from src.data_cleaning import clean_student_records
from src.performance_analytics import (
    calculate_student_averages,
    calculate_subject_averages,
    calculate_pass_percentages,
    compare_subject_performance,
    generate_academic_summary,
    get_top_performing_students,
)
from src.attendance_correlation import analyze_attendance_performance_relationship
from src.visualizer import StudentPerformanceVisualizer


def run_inspect(raw_path: Path) -> None:
    """Inspect dataset schema and data quality."""
    print(f"\n[INSPECT] Loading raw dataset from: {raw_path}")
    df = load_student_dataset(raw_path)
    summary = inspect_dataset(df)
    print(summary.format_report())


def run_clean(raw_path: Path, clean_path: Path) -> None:
    """Run data cleaning and normalization pipeline."""
    print(f"\n[CLEAN] Ingesting and cleaning raw dataset: {raw_path}")
    raw_df = load_student_dataset(raw_path)
    clean_df, audit = clean_student_records(raw_df, output_path=clean_path)
    print(audit.format_report())
    print(f"\n[SUCCESS] Cleaned dataset written to: {clean_path} ({len(clean_df)} records)")


def run_analyze(data_path: Path) -> None:
    """Run performance analytics and attendance correlations."""
    print(f"\n[ANALYZE] Evaluating academic metrics from: {data_path}")
    df = load_student_dataset(data_path)
    if "average_score" not in df.columns:
        df = calculate_student_averages(df)

    summary = generate_academic_summary(df)
    print("\n===========================================================")
    print("                COHORT PERFORMANCE SUMMARY                 ")
    print("===========================================================")
    print(f"Total Evaluated Students:    {summary.total_students:,}")
    print(f"Overall Cohort Mean:         {summary.overall_mean_score:.2f}%")
    print(f"Overall Cohort Median:       {summary.overall_median_score:.2f}%")
    print(f"Pass Rate (>= 50% avg):      {summary.overall_pass_percentage:.1f}%")
    print(f"Distinction Rate (>= 75%):   {summary.distinction_percentage:.1f}%")
    print(f"Valedictorian / Top Performer: {summary.highest_average_student} ({summary.highest_average_score:.1f}%)")
    print(f"Lowest Cohort Average:       {summary.lowest_average_score:.1f}%")
    print("-----------------------------------------------------------")
    print("Subject Rankings (by Mean Score):")
    for subj, mean_score in summary.subject_rankings_by_mean:
        clean_name = subj.replace("_score", "").title()
        print(f"  - {clean_name:<16}: {mean_score:>5.2f}%")
    print("===========================================================")

    # Subject comparison table
    comp_df = compare_subject_performance(df)
    print("\n[SUBJECT COMPARATIVE METRICS]")
    print(comp_df[["mean", "std", "median", "pass_rate_pct", "difficulty_rank"]].to_string())

    # Attendance relationship
    att_res = analyze_attendance_performance_relationship(df)
    print()
    print(att_res.format_report())


def run_visualize(data_path: Path, output_dir: Path) -> None:
    """Generate all 5 analytical charts."""
    print(f"\n[VISUALIZE] Generating charts from: {data_path} -> {output_dir}")
    df = load_student_dataset(data_path)
    visualizer = StudentPerformanceVisualizer()
    saved = visualizer.generate_all_visualizations(df, output_dir=output_dir)
    print("\nGenerated Charts:")
    for key, path in saved.items():
        print(f"  - {key:<26}: {path.name}")
    print(f"\n[SUCCESS] All 5 figures generated at {output_dir}")


def run_demo() -> None:
    """Execute end-to-end pipeline."""
    base_dir = Path(__file__).resolve().parent.parent
    raw_path = base_dir / "data" / "raw_student_records.csv"
    clean_path = base_dir / "data" / "cleaned_student_records.csv"
    viz_dir = base_dir / "visualizations"
    report_path = base_dir / "reports" / "student_performance_analytical_report.md"

    # Ensure raw data exists, else generate
    if not raw_path.exists():
        from src.generate_dataset import generate_synthetic_student_data
        print("[DEMO] Generating raw synthetic dataset...")
        generate_synthetic_student_data(output_path=raw_path)

    run_inspect(raw_path)
    run_clean(raw_path, clean_path)
    run_analyze(clean_path)
    run_visualize(clean_path, viz_dir)

    print("\n===========================================================")
    print("  STUDENT PERFORMANCE ANALYTICS PIPELINE COMPLETE  ")
    print("===========================================================")
    print(f"Clean Data:    {clean_path}")
    print(f"Charts Dir:    {viz_dir}")
    print(f"Report:        {report_path}")


def main() -> None:
    """CLI argument parsing and dispatch."""
    parser = argparse.ArgumentParser(
        description="Student Performance Analytics CLI",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # demo
    subparsers.add_parser("demo", help="Run end-to-end analytics workflow")

    # inspect
    p_inspect = subparsers.add_parser("inspect", help="Inspect raw dataset hygiene")
    p_inspect.add_argument("--data", type=str, default="data/raw_student_records.csv", help="Dataset path")

    # clean
    p_clean = subparsers.add_parser("clean", help="Clean and normalize student dataset")
    p_clean.add_argument("--raw", type=str, default="data/raw_student_records.csv", help="Input raw CSV")
    p_clean.add_argument("--out", type=str, default="data/cleaned_student_records.csv", help="Output clean CSV")

    # analyze
    p_analyze = subparsers.add_parser("analyze", help="Compute performance & correlation analytics")
    p_analyze.add_argument("--data", type=str, default="data/cleaned_student_records.csv", help="Dataset path")

    # visualize
    p_viz = subparsers.add_parser("visualize", help="Generate all publication charts")
    p_viz.add_argument("--data", type=str, default="data/cleaned_student_records.csv", help="Dataset path")
    p_viz.add_argument("--out-dir", type=str, default="visualizations", help="Output directory")

    args = parser.parse_args()

    if args.command == "demo" or args.command is None:
        run_demo()
    elif args.command == "inspect":
        run_inspect(Path(args.data))
    elif args.command == "clean":
        run_clean(Path(args.raw), Path(args.out))
    elif args.command == "analyze":
        run_analyze(Path(args.data))
    elif args.command == "visualize":
        run_visualize(Path(args.data), Path(args.out_dir))


if __name__ == "__main__":
    main()


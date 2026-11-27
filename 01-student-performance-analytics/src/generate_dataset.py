"""
Synthetic Academic Dataset Generator.

Generates a realistic student performance dataset with controlled data anomalies
(duplicates, missing values, irregular casing, out-of-bounds numeric records)
to enable rigorous data cleaning and exploratory data analysis.
"""

from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd


def generate_synthetic_student_data(
    num_records: int = 500,
    seed: int = 42,
    output_path: Path | str | None = None,
) -> pd.DataFrame:
    """Generate a realistic raw student dataset with intentional dirty anomalies.

    Parameters
    ----------
    num_records : int
        Number of valid base records to generate (default 500).
    seed : int
        RNG seed for deterministic output (default 42).
    output_path : Path | str | None
        Optional filesystem path where CSV should be written.

    Returns
    -------
    pd.DataFrame
        Raw DataFrame containing synthetic records with anomalies.
    """
    rng = np.random.default_rng(seed)

    first_names = [
        "Aarav", "Aditi", "Alexander", "Amara", "Carlos", "Chloe", "Daniel",
        "David", "Elena", "Emma", "Ethan", "Fatima", "Grace", "Hannah", "Hassan",
        "Isaac", "Isabella", "Jack", "James", "Kavya", "Leo", "Liam", "Lucas",
        "Maya", "Mei", "Mia", "Noah", "Olivia", "Priya", "Rahul", "Rohan",
        "Sophia", "Tariq", "William", "Zara"
    ]
    last_names = [
        "Anderson", "Chen", "Davis", "Garcia", "Iyer", "Johnson", "Kapoor",
        "Kim", "Miller", "Nakamura", "Patel", "Rodriguez", "Sato", "Sharma",
        "Smith", "Taylor", "Thomas", "Wang", "Williams", "Zhang"
    ]

    student_ids = [f"STU-{1000 + i}" for i in range(num_records)]
    chosen_first = rng.choice(first_names, size=num_records)
    chosen_last = rng.choice(last_names, size=num_records)

    # Base genders: Female, Male, Non-Binary
    gender_base = rng.choice(["Female", "Male", "Other"], size=num_records, p=[0.49, 0.48, 0.03])
    # Base grade levels: Grade 10, Grade 11, Grade 12
    grade_base = rng.choice(["Grade 10", "Grade 11", "Grade 12"], size=num_records, p=[0.34, 0.33, 0.33])

    # Latent factors influencing scores
    study_hours = rng.gamma(shape=3.0, scale=3.5, size=num_records)  # mean ~10.5 hrs/wk
    study_hours = np.clip(study_hours, 1.0, 35.0)

    # Attendance rate base: 60% to 100%, influenced by study hours
    attendance_noise = rng.normal(0, 5, size=num_records)
    attendance_base = 72.0 + (study_hours * 1.5) + attendance_noise
    attendance_base = np.clip(attendance_base, 55.0, 100.0)

    # Scores: Math, Science, English, History
    # Math: correlation with study hours & attendance
    math_scores = 35.0 + (study_hours * 1.8) + (attendance_base * 0.3) + rng.normal(0, 8, size=num_records)
    # Science: similar, slightly correlated with math
    science_scores = 32.0 + (study_hours * 1.6) + (attendance_base * 0.35) + rng.normal(0, 7, size=num_records)
    # English: slightly less dependent on study hours, higher baseline
    english_scores = 45.0 + (study_hours * 1.2) + (attendance_base * 0.25) + rng.normal(0, 7, size=num_records)
    # History: moderate baseline
    history_scores = 42.0 + (study_hours * 1.3) + (attendance_base * 0.28) + rng.normal(0, 8, size=num_records)

    math_scores = np.clip(math_scores, 20.0, 99.0)
    science_scores = np.clip(science_scores, 22.0, 99.0)
    english_scores = np.clip(english_scores, 25.0, 99.0)
    history_scores = np.clip(history_scores, 24.0, 99.0)

    extra_curr_base = rng.choice(["Yes", "No"], size=num_records, p=[0.55, 0.45])

    df = pd.DataFrame({
        "student_id": student_ids,
        "first_name": chosen_first,
        "last_name": chosen_last,
        "gender": gender_base,
        "grade_level": grade_base,
        "math_score": np.round(math_scores, 1),
        "science_score": np.round(science_scores, 1),
        "english_score": np.round(english_scores, 1),
        "history_score": np.round(history_scores, 1),
        "attendance_rate": np.round(attendance_base, 1),
        "study_hours_weekly": np.round(study_hours, 1),
        "extra_curricular": extra_curr_base,
    })

    # --- INJECT CONTROLLED DIRTY DATA ANOMALIES ---

    # 1. Dirty casing and whitespace in gender
    dirty_gender_indices = rng.choice(num_records, size=35, replace=False)
    for idx in dirty_gender_indices:
        val = df.at[idx, "gender"]
        if val == "Female":
            df.at[idx, "gender"] = rng.choice(["female ", "  Female", "FEMALE", "F", "f"])
        elif val == "Male":
            df.at[idx, "gender"] = rng.choice(["male", "MALE ", " M", "m", "Male  "])

    # 2. Inconsistent grade_level representations
    dirty_grade_indices = rng.choice(num_records, size=30, replace=False)
    for idx in dirty_grade_indices:
        val = df.at[idx, "grade_level"]
        num = val.split()[-1]
        df.at[idx, "grade_level"] = rng.choice([num, f"grade {num}", f" GRADE {num} ", f"Gr {num}"])

    # 3. Missing values (NaN) across scores and attendance
    nan_math_idx = rng.choice(num_records, size=12, replace=False)
    df.loc[nan_math_idx, "math_score"] = np.nan

    nan_sci_idx = rng.choice(num_records, size=10, replace=False)
    df.loc[nan_sci_idx, "science_score"] = np.nan

    nan_att_idx = rng.choice(num_records, size=8, replace=False)
    df.loc[nan_att_idx, "attendance_rate"] = np.nan

    # 4. Out-of-bounds numeric anomalies (e.g., negative or > 100)
    oob_indices = rng.choice(num_records, size=6, replace=False)
    df.at[oob_indices[0], "math_score"] = -15.0
    df.at[oob_indices[1], "math_score"] = 125.0
    df.at[oob_indices[2], "science_score"] = -8.0
    df.at[oob_indices[3], "science_score"] = 140.0
    df.at[oob_indices[4], "attendance_rate"] = -5.0
    df.at[oob_indices[5], "attendance_rate"] = 115.0

    # 5. Inconsistent string percentages in attendance (e.g. "88.5%", "92 %")
    df["attendance_rate"] = df["attendance_rate"].astype(object)
    str_att_indices = rng.choice([i for i in range(num_records) if i not in nan_att_idx and i not in oob_indices], size=15, replace=False)
    for idx in str_att_indices:
        df.at[idx, "attendance_rate"] = f"{df.at[idx, 'attendance_rate']}%"

    # 6. Dirty values in extra_curricular
    dirty_ec_indices = rng.choice(num_records, size=25, replace=False)
    for idx in dirty_ec_indices:
        val = df.at[idx, "extra_curricular"]
        if val == "Yes":
            df.at[idx, "extra_curricular"] = rng.choice(["yes", "Y", " YES ", "y"])
        else:
            df.at[idx, "extra_curricular"] = rng.choice(["no", "N", " NO", "n"])

    # 7. Duplicate records (exact row duplicates and duplicated student IDs)
    duplicate_rows = df.iloc[rng.choice(num_records, size=14, replace=False)].copy()
    df = pd.concat([df, duplicate_rows], ignore_index=True)

    # Shuffle DataFrame to mix duplicates naturally
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    if output_path:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_p, index=False)

    return df


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "data" / "raw_student_records.csv"
    data = generate_synthetic_student_data(output_path=target)
    print(f"Generated raw dataset: {data.shape[0]} rows, {data.shape[1]} columns -> {target}")

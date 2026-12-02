
from pathlib import Path
import pandas as pd

# =====================================================
# FILE PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "dataset_sources"
    / "onet_career_skills.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "dataset_sources"
    / "onet_career_requirements_validated.csv"
)

# =====================================================
# EXPECTED CAREERS
# =====================================================

EXPECTED_CAREERS = [
    "AI / ML Engineer",
    "Data Scientist",
    "Data Analyst",
    "Python Developer",
    "Software Developer",
    "Backend Developer",
    "Machine Learning Developer",
    "Business / Data Intelligence Analyst"
]

# =====================================================
# REQUIRED COLUMNS
# =====================================================

REQUIRED_COLUMNS = [
    "Career",
    "O*NET-SOC Code",
    "Title",
    "Element ID",
    "Element Name",
    "Skill_Group",
    "Importance",
    "Level",
    "Mapping_Type"
]

# =====================================================
# LOAD DATASET
# =====================================================

def main():

    print("\nO*NET CAREER REQUIREMENTS VALIDATION")
    print("=" * 50)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    print("Input file loaded successfully.")
    print("Original rows:", len(df))

    # -------------------------------------------------
    # CHECK REQUIRED COLUMNS
    # -------------------------------------------------

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df[REQUIRED_COLUMNS].copy()

    # -------------------------------------------------
    # CLEAN TEXT FIELDS
    # -------------------------------------------------

    text_columns = [
        "Career",
        "O*NET-SOC Code",
        "Title",
        "Element ID",
        "Element Name",
        "Skill_Group",
        "Mapping_Type"
    ]

    for column in text_columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
        )

    # -------------------------------------------------
    # VALIDATE NUMERIC VALUES
    # -------------------------------------------------

    df["Importance"] = pd.to_numeric(
        df["Importance"],
        errors="coerce"
    )

    df["Level"] = pd.to_numeric(
        df["Level"],
        errors="coerce"
    )

    # -------------------------------------------------
    # REMOVE INVALID RECORDS
    # -------------------------------------------------

    df = df.dropna(
        subset=[
            "Career",
            "Element Name",
            "Importance",
            "Level"
        ]
    )

    # -------------------------------------------------
    # CHECK CAREER LABELS
    # -------------------------------------------------

    found_careers = set(df["Career"].unique())

    missing_careers = (
        set(EXPECTED_CAREERS) - found_careers
    )

    unexpected_careers = (
        found_careers - set(EXPECTED_CAREERS)
    )

    if missing_careers:
        print("\nWARNING: Missing careers:")
        for career in sorted(missing_careers):
            print("-", career)

    if unexpected_careers:
        print("\nWARNING: Unexpected career labels:")
        for career in sorted(unexpected_careers):
            print("-", career)

    # -------------------------------------------------
    # CHECK O*NET VALUE RANGES
    # -------------------------------------------------

    invalid_values = df[
        (df["Importance"] < 0)
        | (df["Importance"] > 5)
        | (df["Level"] < 0)
        | (df["Level"] > 7)
    ]

    if not invalid_values.empty:
        print(
            "\nWARNING: Values outside expected "
            "O*NET scale ranges were found."
        )

    # -------------------------------------------------
    # REMOVE EXACT DUPLICATES
    # -------------------------------------------------

    before = len(df)

    df = df.drop_duplicates()

    removed = before - len(df)

    # -------------------------------------------------
    # ADD SOURCE INTERPRETATION
    # -------------------------------------------------

    df["Data_Source"] = "O*NET"

    df["Score_Interpretation"] = (
        "Occupational requirement indicator; "
        "not a student assessment score"
    )

    # -------------------------------------------------
    # SORT RECORDS
    # -------------------------------------------------

    df = df.sort_values(
        by=[
            "Career",
            "Skill_Group",
            "Importance"
        ],
        ascending=[True, True, False]
    )

    # -------------------------------------------------
    # SAVE OUTPUT
    # -------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # -------------------------------------------------
    # VALIDATION REPORT
    # -------------------------------------------------

    print("\nVALIDATION REPORT")
    print("=" * 50)

    print("Final rows:", len(df))
    print("Duplicate rows removed:", removed)

    print("\nCareer-wise skill counts:")

    print(
        df.groupby("Career")["Element Name"]
        .nunique()
        .to_string()
    )

    print("\nMapping types:")

    print(
        df["Mapping_Type"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\nSkill groups:")

    print(
        df["Skill_Group"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\nOutput saved successfully:")
    print(OUTPUT_FILE)

    print("\nO*NET validation completed.")


if __name__ == "__main__":
    main()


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
    / "onet_skill_mapping.csv"
)

# =====================================================
# SKILL MAPPING
# =====================================================

SKILL_MAPPING = {
    "Python": ["Programming"],

    "SQL": [],

    "DSA": ["Complex Problem Solving"],

    "Machine Learning": [],

    "Problem Solving": [
        "Complex Problem Solving",
        "Critical Thinking"
    ]
}

# =====================================================
# LOAD O*NET DATASET
# =====================================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"O*NET dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(INPUT_FILE)

required_columns = [
    "Career",
    "O*NET-SOC Code",
    "Title",
    "Element Name",
    "Skill_Group",
    "Importance",
    "Level",
    "Mapping_Type"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

print("O*NET dataset loaded successfully!")
print("Total dataset records:", len(df))

# =====================================================
# CREATE SKILL MAPPING
# =====================================================

mapped_records = []

for skill_domain, onet_skills in SKILL_MAPPING.items():

    if not onet_skills:
        continue

    selected = df[
        df["Element Name"].isin(onet_skills)
    ].copy()

    for _, row in selected.iterrows():

        mapped_records.append({

            "Career": row["Career"],

            "O*NET-SOC Code": row["O*NET-SOC Code"],

            "Occupation": row["Title"],

            "SkillPath AI Domain": skill_domain,

            "O*NET Skill": row["Element Name"],

            "Skill Group": row["Skill_Group"],

            "Importance": row["Importance"],

            "Level": row["Level"],

            "Mapping Type": row["Mapping_Type"]

        })

mapped_df = pd.DataFrame(mapped_records)

# =====================================================
# SAVE OUTPUT CSV
# =====================================================

mapped_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nO*NET skill mapping created successfully!")

print("Output file:", OUTPUT_FILE)

print("Total mapped records:", len(mapped_df))

# =====================================================
# DISPLAY MAPPING SUMMARY
# =====================================================

print("\nRecords per SkillPath AI domain:")

if not mapped_df.empty:

    print(
        mapped_df.groupby(
            "SkillPath AI Domain"
        ).size()
    )

# =====================================================
# DISPLAY UNMAPPED DOMAINS
# =====================================================

print("\nDomains without O*NET mapping:")

for domain, onet_skills in SKILL_MAPPING.items():

    if not onet_skills:

        print("-", domain)

print("\nProcess completed!")

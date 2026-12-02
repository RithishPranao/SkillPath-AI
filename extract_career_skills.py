
import pandas as pd
from pathlib import Path

# -------------------------------------------------
# FILE PATHS
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

ONET_DIR = BASE_DIR / "dataset_sources" / "onet"

MAPPING_FILE = (
    BASE_DIR / "dataset_sources" / "career_occupation_mapping.csv"
)

# -------------------------------------------------
# LOAD CAREER MAPPING
# -------------------------------------------------

mapping = pd.read_csv(MAPPING_FILE)

print("Career mappings loaded:", len(mapping))

occupation_codes = mapping["ONET_Code"].unique()

# -------------------------------------------------
# FUNCTION TO EXTRACT SKILLS
# -------------------------------------------------

def extract_skills(filename, skill_group):

    file_path = ONET_DIR / filename

    df = pd.read_csv(file_path, encoding="utf-8-sig")

    # Keep only occupations in our mapping
    df = df[df["O*NET-SOC Code"].isin(occupation_codes)].copy()

    # Keep required measurement types
    df = df[
        df["Scale Name"].isin(["Importance", "Level"])
    ]

    # Convert values into numeric format
    df["Data Value"] = pd.to_numeric(
        df["Data Value"], errors="coerce"
    )

    # Pivot Importance and Level into separate columns
    result = df.pivot_table(
        index=[
            "O*NET-SOC Code",
            "Title",
            "Element ID",
            "Element Name"
        ],
        columns="Scale Name",
        values="Data Value",
        aggfunc="first"
    ).reset_index()

    result.columns.name = None

    # Add missing measurement columns if necessary
    for column in ["Importance", "Level"]:
        if column not in result.columns:
            result[column] = pd.NA

    result["Skill_Group"] = skill_group

    return result


# -------------------------------------------------
# EXTRACT ESSENTIAL SKILLS
# -------------------------------------------------

essential = extract_skills(
    "essential_skills.csv",
    "Essential Skills"
)

# -------------------------------------------------
# EXTRACT TRANSFERABLE SKILLS
# -------------------------------------------------

transferable = extract_skills(
    "transferable_skills.csv",
    "Transferable Skills"
)

# -------------------------------------------------
# COMBINE SKILLS
# -------------------------------------------------

skills = pd.concat(
    [essential, transferable],
    ignore_index=True
)

# Connect SkillPath AI career names
skills = skills.merge(
    mapping[
        ["Career", "ONET_Code", "Mapping_Type"]
    ],
    left_on="O*NET-SOC Code",
    right_on="ONET_Code",
    how="left"
)

# Select final columns
skills = skills[
    [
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
]

# -------------------------------------------------
# SAVE CAREER SKILL DATASET
# -------------------------------------------------

skills_path = BASE_DIR / "dataset_sources" / "onet_career_skills.csv"

skills.to_csv(skills_path, index=False)

# -------------------------------------------------
# EXTRACT SOFTWARE SKILLS
# -------------------------------------------------

software_path = ONET_DIR / "software_skills.csv"

software = pd.read_csv(
    software_path,
    encoding="utf-8-sig"
)

software = software[
    software["O*NET-SOC Code"].isin(occupation_codes)
].copy()

software = software.merge(
    mapping[
        ["Career", "ONET_Code", "Mapping_Type"]
    ],
    left_on="O*NET-SOC Code",
    right_on="ONET_Code",
    how="left"
)

software = software[
    [
        "Career",
        "O*NET-SOC Code",
        "Title",
        "Workplace Example",
        "Element Name",
        "Hot Technology",
        "In Demand",
        "Mapping_Type"
    ]
]

software_output = (
    BASE_DIR / "dataset_sources" / "onet_career_software.csv"
)

software.to_csv(software_output, index=False)

# -------------------------------------------------
# DISPLAY RESULTS
# -------------------------------------------------

print("\n========================================")
print("CAREER SKILL EXTRACTION COMPLETED")
print("========================================")

print("\nCareer skill dataset shape:", skills.shape)

print("\nRecords per career:")
print(skills.groupby("Career").size())

print("\nSoftware dataset shape:", software.shape)

print("\nSoftware records per career:")
print(software.groupby("Career").size())

print("\nFiles created:")
print(skills_path)
print(software_output)

print("\nFirst 10 career skill records:")
print(skills.head(10).to_string(index=False))

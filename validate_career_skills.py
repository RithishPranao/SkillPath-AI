
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset_sources"

skills = pd.read_csv(DATA_DIR / "onet_career_skills.csv")
mapping = pd.read_csv(DATA_DIR / "career_occupation_mapping.csv")

print("\n========== CAREER VALIDATION ==========")

print("\n1. Career categories:")
print(skills["Career"].unique())

print("\n2. Unique O*NET occupations:")
print(
    skills[["O*NET-SOC Code", "Title"]]
    .drop_duplicates()
    .to_string(index=False)
)

print("\n3. Career to O*NET mapping:")
print(
    mapping[
        ["Career", "ONET_Code", "Mapping_Type"]
    ].to_string(index=False)
)

print("\n4. Duplicate occupational profiles:")
print(
    skills.groupby("O*NET-SOC Code")["Career"]
    .nunique()
)

print("\n5. Skill records per career:")
print(skills.groupby("Career").size())

print("\n6. Missing values:")
print(skills.isnull().sum())

print("\n7. Duplicate rows:")
print(skills.duplicated().sum())

print("\nValidation completed!")

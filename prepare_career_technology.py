
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = (
    BASE_DIR
    / "dataset_sources"
    / "onet_career_software.csv"
)

OUTPUT_PATH = (
    BASE_DIR
    / "dataset_sources"
    / "career_technology_recommendations.csv"
)

# Load O*NET software dataset
df = pd.read_csv(INPUT_PATH)

# Normalize Y/N values
df["Hot Technology"] = (
    df["Hot Technology"].astype(str).str.strip().str.upper()
)

df["In Demand"] = (
    df["In Demand"].astype(str).str.strip().str.upper()
)

# Keep technologies marked as hot or in demand
recommended_df = df[
    (df["Hot Technology"] == "Y") |
    (df["In Demand"] == "Y")
].copy()

# Remove duplicate technology records for each career
recommended_df = recommended_df.drop_duplicates(
    subset=["Career", "Workplace Example"]
)

# Keep useful columns
recommended_df = recommended_df[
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

# Sort by career and technology name
recommended_df = recommended_df.sort_values(
    by=["Career", "Workplace Example"]
)

# Save output
recommended_df.to_csv(OUTPUT_PATH, index=False)

print("\n========================================")
print("CAREER TECHNOLOGY DATASET CREATED")
print("========================================")

print("\nDataset shape:")
print(recommended_df.shape)

print("\nRecords per career:")
print(recommended_df["Career"].value_counts())

print("\nHot technology records:")
print(
    recommended_df[
        recommended_df["Hot Technology"] == "Y"
    ].shape[0]
)

print("\nIn-demand technology records:")
print(
    recommended_df[
        recommended_df["In Demand"] == "Y"
    ].shape[0]
)

print("\nFirst 20 recommendations:")
print(recommended_df.head(20).to_string(index=False))

print("\nSaved at:")
print(OUTPUT_PATH)

print("\nIMPORTANT:")
print("These technologies are based on O*NET occupational data.")
print("Related occupation mappings are proxies, not exact")
print("job-specific technology requirements.")

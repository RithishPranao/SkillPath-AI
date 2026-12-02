
import pandas as pd
from pathlib import Path

# SkillPath AI career to O*NET occupation mapping
career_mapping = [
    {
        "Career": "AI / ML Engineer",
        "ONET_Code": "15-1221.00",
        "ONET_Occupation": "Computer and Information Research Scientists",
        "Mapping_Type": "Related occupation proxy"
    },
    {
        "Career": "Data Scientist",
        "ONET_Code": "15-2051.00",
        "ONET_Occupation": "Data Scientists",
        "Mapping_Type": "Direct title match"
    },
    {
        "Career": "Data Analyst",
        "ONET_Code": "15-2051.01",
        "ONET_Occupation": "Business Intelligence Analysts",
        "Mapping_Type": "Related occupation proxy"
    },
    {
        "Career": "Python Developer",
        "ONET_Code": "15-1251.00",
        "ONET_Occupation": "Computer Programmers",
        "Mapping_Type": "Related occupation proxy"
    },
    {
        "Career": "Software Developer",
        "ONET_Code": "15-1252.00",
        "ONET_Occupation": "Software Developers",
        "Mapping_Type": "Direct title match"
    },
    {
        "Career": "Backend Developer",
        "ONET_Code": "15-1252.00",
        "ONET_Occupation": "Software Developers",
        "Mapping_Type": "Related occupation proxy"
    },
    {
        "Career": "Machine Learning Developer",
        "ONET_Code": "15-2051.00",
        "ONET_Occupation": "Data Scientists",
        "Mapping_Type": "Related occupation proxy"
    },
    {
        "Career": "Business / Data Intelligence Analyst",
        "ONET_Code": "15-2051.01",
        "ONET_Occupation": "Business Intelligence Analysts",
        "Mapping_Type": "Related occupation proxy"
    }
]

df = pd.DataFrame(career_mapping)

output_path = Path("dataset_sources") / "career_occupation_mapping.csv"

output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print("Career mapping created successfully!")
print("\nSaved at:", output_path)

print("\nCareer mapping:")
print(df.to_string(index=False))

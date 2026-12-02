
from pathlib import Path
import pandas as pd


# =====================================================
# FILE PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "dataset_sources"
    / "onet_career_requirements_validated.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "dataset_sources"
    / "onet_assessment_skill_mapping.csv"
)


# =====================================================
# SKILLPATH ASSESSMENT DOMAINS
# =====================================================

ASSESSMENT_DOMAINS = [
    "Python",
    "SQL",
    "DSA",
    "Machine Learning",
    "Problem Solving"
]


# =====================================================
# O*NET SKILL MAPPING DEFINITIONS
# =====================================================

SKILL_MAPPING = {

    "Python": {
        "onet_skills": [
            "Programming"
        ],
        "relationship": "Broad supporting relationship",
        "directness": "Approximate",
        "rationale": (
            "Programming is related to Python programming, "
            "but O*NET does not specifically measure Python proficiency."
        ),
        "overlap_note": "No direct equivalence established."
    },

    "SQL": {
        "onet_skills": [],
        "relationship": "No direct mapping",
        "directness": "Unmapped",
        "rationale": (
            "The available O*NET occupational skill records do not "
            "provide a direct SQL proficiency measure."
        ),
        "overlap_note": "Do not infer SQL proficiency from other skills."
    },

    "DSA": {
        "onet_skills": [
            "Complex Problem Solving"
        ],
        "relationship": "Broad conceptual relationship",
        "directness": "Approximate",
        "rationale": (
            "Complex Problem Solving is related to analytical "
            "problem-solving activities, but does not directly "
            "measure data structures and algorithms knowledge."
        ),
        "overlap_note": (
            "Complex Problem Solving also relates to the "
            "Problem Solving assessment domain."
        )
    },

    "Machine Learning": {
        "onet_skills": [
            "Programming",
            "Mathematics",
            "Science"
        ],
        "relationship": "Supporting occupational relationships",
        "directness": "Approximate",
        "rationale": (
            "Programming, Mathematics and Science provide broad "
            "supporting occupational context for machine learning. "
            "They do not directly measure machine learning knowledge."
        ),
        "overlap_note": (
            "These are supporting skills, not ML-specific equivalents."
        )
    },

    "Problem Solving": {
        "onet_skills": [
            "Critical Thinking",
            "Complex Problem Solving",
            "Judgment and Decision Making"
        ],
        "relationship": "Broad conceptual relationship",
        "directness": "Approximate",
        "rationale": (
            "These O*NET skills relate to evaluating information, "
            "solving problems and making decisions."
        ),
        "overlap_note": (
            "Complex Problem Solving overlaps with the DSA mapping. "
            "Do not double-count it when calculating a combined score."
        )
    }
}


# =====================================================
# REQUIRED INPUT COLUMNS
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
# BUILD MAPPING DATASET
# =====================================================

def main():

    print("\nSKILLPATH AI - O*NET ASSESSMENT SKILL MAPPING")
    print("=" * 60)

    # -------------------------------------------------
    # CHECK INPUT FILE
    # -------------------------------------------------

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    print("Input file loaded successfully.")
    print("Input records:", len(df))

    # -------------------------------------------------
    # VALIDATE COLUMNS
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
    # VALIDATE CAREERS
    # -------------------------------------------------

    careers = sorted(
        df["Career"].dropna().unique().tolist()
    )

    if not careers:
        raise ValueError(
            "No career records found in the input dataset."
        )

    print("Careers found:", len(careers))

    # -------------------------------------------------
    # BUILD CASE-INSENSITIVE LOOKUP
    # -------------------------------------------------

    df["Element_Name_Normalized"] = (
        df["Element Name"]
        .fillna("")
        .str.strip()
        .str.casefold()
    )

    output_records = []

    # -------------------------------------------------
    # MATCH ASSESSMENT DOMAINS WITH O*NET SKILLS
    # -------------------------------------------------

    for career in careers:

        career_df = df[
            df["Career"] == career
        ].copy()

        for domain in ASSESSMENT_DOMAINS:

            mapping = SKILL_MAPPING[domain]

            matched_skills = mapping["onet_skills"]

            if not matched_skills:

                output_records.append({

                    "Career": career,

                    "Assessment_Domain": domain,

                    "O*NET-SOC Code": "",
                    "O*NET Occupation": "",

                    "O*NET Element ID": "",
                    "O*NET Skill": "",

                    "O*NET Skill Group": "",

                    "Importance": None,
                    "Level": None,

                    "Occupation_Mapping_Type": "",

                    "Relationship_Type": mapping["relationship"],

                    "Mapping_Directness": mapping["directness"],

                    "Mapping_Rationale": mapping["rationale"],

                    "Overlap_Note": mapping["overlap_note"],

                    "Mapping_Status": "No direct O*NET skill mapping",

                    "Use_For_Skill_Gap": "No",

                    "Data_Source": "O*NET"

                })

                continue

            for onet_skill in matched_skills:

                matched_rows = career_df[
                    career_df["Element_Name_Normalized"]
                    == onet_skill.casefold()
                ]

                if matched_rows.empty:

                    output_records.append({

                        "Career": career,

                        "Assessment_Domain": domain,

                        "O*NET-SOC Code": "",
                        "O*NET Occupation": "",

                        "O*NET Element ID": "",
                        "O*NET Skill": onet_skill,

                        "O*NET Skill Group": "",

                        "Importance": None,
                        "Level": None,

                        "Occupation_Mapping_Type": "",

                        "Relationship_Type": mapping["relationship"],

                        "Mapping_Directness": mapping["directness"],

                        "Mapping_Rationale": mapping["rationale"],

                        "Overlap_Note": mapping["overlap_note"],

                        "Mapping_Status": "Skill not found for career",

                        "Use_For_Skill_Gap": "No",

                        "Data_Source": "O*NET"

                    })

                    continue

                for _, row in matched_rows.iterrows():

                    output_records.append({

                        "Career": career,

                        "Assessment_Domain": domain,

                        "O*NET-SOC Code": row["O*NET-SOC Code"],

                        "O*NET Occupation": row["Title"],

                        "O*NET Element ID": row["Element ID"],

                        "O*NET Skill": row["Element Name"],

                        "O*NET Skill Group": row["Skill_Group"],

                        "Importance": row["Importance"],

                        "Level": row["Level"],

                        "Occupation_Mapping_Type": row["Mapping_Type"],

                        "Relationship_Type": mapping["relationship"],

                        "Mapping_Directness": mapping["directness"],

                        "Mapping_Rationale": mapping["rationale"],

                        "Overlap_Note": mapping["overlap_note"],

                        "Mapping_Status": "Matched",

                        "Use_For_Skill_Gap": "No",

                        "Data_Source": "O*NET"

                    })

    # -------------------------------------------------
    # CREATE OUTPUT DATAFRAME
    # -------------------------------------------------

    result = pd.DataFrame(output_records)

    if result.empty:
        raise ValueError(
            "No mapping records were generated."
        )

    # -------------------------------------------------
    # SAVE OUTPUT
    # -------------------------------------------------

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # -------------------------------------------------
    # VALIDATION REPORT
    # -------------------------------------------------

    print("\nMAPPING VALIDATION REPORT")
    print("=" * 60)

    print("Output records:", len(result))

    print("\nAssessment domain counts:")

    print(
        result.groupby("Assessment_Domain")
        .size()
        .to_string()
    )

    print("\nMapping status:")

    print(
        result["Mapping_Status"]
        .value_counts()
        .to_string()
    )

    print("\nMapping directness:")

    print(
        result["Mapping_Directness"]
        .value_counts()
        .to_string()
    )

    print("\nCareer-wise mapping counts:")

    print(
        result.groupby("Career")["Assessment_Domain"]
        .nunique()
        .to_string()
    )

    print("\nSkill gap usage:")

    print(
        result["Use_For_Skill_Gap"]
        .value_counts()
        .to_string()
    )

    print("\nOutput saved successfully:")
    print(OUTPUT_FILE)

    print("\nO*NET assessment mapping completed.")


# =====================================================
# RUN SCRIPT
# =====================================================

if __name__ == "__main__":
    main()

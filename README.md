# SkillPath AI

### AI-Based Skill Assessment and Career Guidance System for Students

SkillPath AI is an AI-powered platform designed to help students assess their technical skills, identify skill gaps, explore suitable career paths, and follow personalized learning plans.

## Features

- **Skill Assessment:** Timed assessments covering Python, SQL, Data Structures and Algorithms, Machine Learning, and Problem Solving.
- **AI-Based Career Matching:** Uses a trained Random Forest machine learning model to recommend suitable career paths.
- **Skill Gap Analysis:** Helps students understand their strengths and areas that need improvement.
- **Personalized Learning Plans:** Provides learning guidance based on skill gaps and career interests.
- **Progress Tracking:** Tracks student assessment history and learning progress.
- **AI Chatbot:** Provides conversational assistance to students.
- **Parent Dashboard:** Supports parent access to relevant student information.

## Technology Stack

- Python
- Streamlit
- MongoDB
- Pandas and NumPy
- Scikit-learn
- Joblib
- Altair
- Matplotlib
- Plotly
- OpenAI API
- Google Gemini API

## Project Structure

```text
SkillPath-AI/
├── app.py
├── assessment.py
├── chatbot.py
├── database.py
├── career_matching.py
├── skill_analysis.py
├── learning_plan.py
├── progress.py
├── train_model.py
├── career_dataset.csv
├── career_model.pkl
├── dataset_sources/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/RithishPranao/SkillPath-AI.git
cd SkillPath-AI
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your own credentials for MongoDB, cookie encryption, OpenAI API, and Gemini API.

Never commit your `.env` file or expose API keys.

### 5. Run the application

```bash
streamlit run app.py
```

## Machine Learning Model

SkillPath AI uses a Random Forest Classifier for career matching.

The model is stored in `career_model.pkl`, and its training dataset is `career_dataset.csv`.

To retrain the model:

```bash
python train_model.py
```

## Data Sources

The `dataset_sources/` directory contains career-related and O*NET-based skill mapping and occupation data used by the project.

## Security

- Store credentials in environment variables.
- Keep `.env` excluded from version control.
- Use a strong, randomly generated cookie encryption password.
- Never publish database credentials or API keys.

## Author

Rithish Pranao

## License

This project is currently maintained as a private academic project.
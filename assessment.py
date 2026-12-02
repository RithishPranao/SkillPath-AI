import random
import time
import os
import json
import hashlib
import urllib.request
import urllib.error
from datetime import datetime

import streamlit as st

from database import assessments_collection


# ============================================================
# ASSESSMENT SETTINGS
# ============================================================

TOTAL_QUESTIONS = 20
TOTAL_MARKS = 20
MARKS_PER_QUESTION = 1
TIME_LIMIT_SECONDS = 20 * 60


# ============================================================
# QUESTION BANK
# ============================================================

QUESTIONS = [

    # ========================================================
    # PYTHON
    # ========================================================

    {
        "skill": "Python",
        "question": "Which keyword is used to define a function in Python?",
        "options": [
            "func",
            "define",
            "def",
            "function"
        ],
        "answer": "def"
    },

    {
        "skill": "Python",
        "question": "Which data type is immutable in Python?",
        "options": [
            "List",
            "Dictionary",
            "Set",
            "Tuple"
        ],
        "answer": "Tuple"
    },

    {
        "skill": "Python",
        "question": "Which symbol is used to write a single-line comment in Python?",
        "options": [
            "//",
            "#",
            "/*",
            "--"
        ],
        "answer": "#"
    },

    {
        "skill": "Python",
        "question": "Which function is used to find the length of a list in Python?",
        "options": [
            "size()",
            "length()",
            "count()",
            "len()"
        ],
        "answer": "len()"
    },


    # ========================================================
    # SQL
    # ========================================================

    {
        "skill": "SQL",
        "question": "Which SQL command is used to retrieve data from a table?",
        "options": [
            "GET",
            "FETCH",
            "SELECT",
            "READ"
        ],
        "answer": "SELECT"
    },

    {
        "skill": "SQL",
        "question": "Which SQL clause is used to filter records?",
        "options": [
            "ORDER BY",
            "WHERE",
            "GROUP BY",
            "FILTER"
        ],
        "answer": "WHERE"
    },

    {
        "skill": "SQL",
        "question": "Which command is used to add a new row to a table?",
        "options": [
            "ADD",
            "INSERT",
            "UPDATE",
            "CREATE"
        ],
        "answer": "INSERT"
    },

    {
        "skill": "SQL",
        "question": "Which keyword is used to remove duplicate records from query results?",
        "options": [
            "UNIQUE",
            "DISTINCT",
            "REMOVE",
            "DIFFERENT"
        ],
        "answer": "DISTINCT"
    },


    # ========================================================
    # DSA
    # ========================================================

    {
        "skill": "DSA",
        "question": "Which data structure follows the LIFO principle?",
        "options": [
            "Queue",
            "Stack",
            "Array",
            "Linked List"
        ],
        "answer": "Stack"
    },

    {
        "skill": "DSA",
        "question": "Which data structure follows the FIFO principle?",
        "options": [
            "Stack",
            "Tree",
            "Queue",
            "Graph"
        ],
        "answer": "Queue"
    },

    {
        "skill": "DSA",
        "question": "What is the average time complexity of binary search on a sorted array?",
        "options": [
            "O(n)",
            "O(log n)",
            "O(n²)",
            "O(1)"
        ],
        "answer": "O(log n)"
    },

    {
        "skill": "DSA",
        "question": "Which traversal visits the root node between the left and right subtrees?",
        "options": [
            "Preorder",
            "Postorder",
            "Inorder",
            "Level order"
        ],
        "answer": "Inorder"
    },


    # ========================================================
    # MACHINE LEARNING
    # ========================================================

    {
        "skill": "Machine Learning",
        "question": "Which type of learning uses labelled training data?",
        "options": [
            "Unsupervised learning",
            "Supervised learning",
            "Reinforcement learning",
            "Random learning"
        ],
        "answer": "Supervised learning"
    },

    {
        "skill": "Machine Learning",
        "question": "Which algorithm is commonly used for classification?",
        "options": [
            "Linear Regression",
            "Logistic Regression",
            "K-Means only",
            "PCA"
        ],
        "answer": "Logistic Regression"
    },

    {
        "skill": "Machine Learning",
        "question": "What is overfitting?",
        "options": [
            "Model performs poorly on training data",
            "Model performs well on training data but poorly on unseen data",
            "Model has no parameters",
            "Model always predicts the same value"
        ],
        "answer": "Model performs well on training data but poorly on unseen data"
    },

    {
        "skill": "Machine Learning",
        "question": "Which metric is commonly used for classification performance?",
        "options": [
            "Accuracy",
            "Mean squared error only",
            "Variance",
            "Standard deviation"
        ],
        "answer": "Accuracy"
    },


    # ========================================================
    # PROBLEM SOLVING
    # ========================================================

    {
        "skill": "Problem Solving",
        "question": "What should you generally do first when solving a programming problem?",
        "options": [
            "Start coding immediately",
            "Understand and analyse the problem",
            "Delete the input",
            "Choose random variables"
        ],
        "answer": "Understand and analyse the problem"
    },

    {
        "skill": "Problem Solving",
        "question": "Which approach breaks a problem into smaller subproblems?",
        "options": [
            "Decomposition",
            "Compilation",
            "Encryption",
            "Formatting"
        ],
        "answer": "Decomposition"
    },

    {
        "skill": "Problem Solving",
        "question": "What is an algorithm?",
        "options": [
            "A programming language",
            "A step-by-step procedure for solving a problem",
            "A database",
            "A computer"
        ],
        "answer": "A step-by-step procedure for solving a problem"
    },

    {
        "skill": "Problem Solving",
        "question": "Why is testing important in problem solving?",
        "options": [
            "To make code longer",
            "To identify errors and verify correctness",
            "To remove all comments",
            "To increase file size"
        ],
        "answer": "To identify errors and verify correctness"
    },

    # ========================================================
    # ADDITIONAL PYTHON QUESTIONS
    # ========================================================
    {
        "skill": "Python",
        "question": "Which Python keyword is used to handle exceptions?",
        "options": ["catch", "except", "error", "finally"],
        "answer": "except"
    },
    {
        "skill": "Python",
        "question": "What is the output of len([10, 20, 30])?",
        "options": ["2", "3", "10", "30"],
        "answer": "3"
    },
    {
        "skill": "Python",
        "question": "Which operator is used for exponentiation in Python?",
        "options": ["^", "**", "//", "%%"],
        "answer": "**"
    },
    {
        "skill": "Python",
        "question": "Which collection type stores unique elements?",
        "options": ["List", "Tuple", "Set", "String"],
        "answer": "Set"
    },

    # ========================================================
    # ADDITIONAL SQL QUESTIONS
    # ========================================================
    {
        "skill": "SQL",
        "question": "Which SQL clause is used to sort query results?",
        "options": ["SORT", "ORDER BY", "ARRANGE", "GROUP"],
        "answer": "ORDER BY"
    },
    {
        "skill": "SQL",
        "question": "Which SQL function returns the number of rows?",
        "options": ["SUM()", "COUNT()", "TOTAL()", "NUMBER()"],
        "answer": "COUNT()"
    },
    {
        "skill": "SQL",
        "question": "Which command is used to modify existing rows in a table?",
        "options": ["CHANGE", "MODIFY", "UPDATE", "ALTER"],
        "answer": "UPDATE"
    },
    {
        "skill": "SQL",
        "question": "Which JOIN returns only rows with matching values in both tables?",
        "options": ["LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "INNER JOIN"],
        "answer": "INNER JOIN"
    },

    # ========================================================
    # ADDITIONAL DSA QUESTIONS
    # ========================================================
    {
        "skill": "DSA",
        "question": "Which data structure is commonly used to implement recursion?",
        "options": ["Queue", "Stack", "Graph", "Hash table"],
        "answer": "Stack"
    },
    {
        "skill": "DSA",
        "question": "What is the worst-case time complexity of linear search?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        "answer": "O(n)"
    },
    {
        "skill": "DSA",
        "question": "Which data structure stores elements as key-value pairs?",
        "options": ["Stack", "Queue", "Hash table", "Binary tree"],
        "answer": "Hash table"
    },
    {
        "skill": "DSA",
        "question": "Which tree traversal visits the root node before its subtrees?",
        "options": ["Inorder", "Preorder", "Postorder", "Level order"],
        "answer": "Preorder"
    },

    # ========================================================
    # ADDITIONAL MACHINE LEARNING QUESTIONS
    # ========================================================
    {
        "skill": "Machine Learning",
        "question": "Which learning approach groups similar unlabelled data points?",
        "options": ["Supervised learning", "Unsupervised learning", "Reinforcement learning", "Transfer learning"],
        "answer": "Unsupervised learning"
    },
    {
        "skill": "Machine Learning",
        "question": "What is the main purpose of a training dataset?",
        "options": ["To evaluate only the final model", "To fit the model parameters", "To store predictions only", "To remove model features"],
        "answer": "To fit the model parameters"
    },
    {
        "skill": "Machine Learning",
        "question": "Which technique helps reduce overfitting by penalizing large model weights?",
        "options": ["Regularization", "Normalization only", "Encoding", "Sampling with replacement"],
        "answer": "Regularization"
    },
    {
        "skill": "Machine Learning",
        "question": "Which metric is the harmonic mean of precision and recall?",
        "options": ["Accuracy", "F1-score", "Mean absolute error", "R-squared"],
        "answer": "F1-score"
    },

    # ========================================================
    # ADDITIONAL PROBLEM-SOLVING QUESTIONS
    # ========================================================
    {
        "skill": "Problem Solving",
        "question": "After identifying a problem, what is a useful next step before implementation?",
        "options": ["Ignore constraints", "Plan a possible solution", "Delete the requirements", "Skip validation"],
        "answer": "Plan a possible solution"
    },
    {
        "skill": "Problem Solving",
        "question": "What is the purpose of debugging?",
        "options": ["To find and fix defects", "To increase code length", "To rename every variable", "To remove test cases"],
        "answer": "To find and fix defects"
    },
    {
        "skill": "Problem Solving",
        "question": "Which method checks a solution using a small, manageable input first?",
        "options": ["Random deployment", "Dry run", "Data deletion", "Code obfuscation"],
        "answer": "Dry run"
    },
    {
        "skill": "Problem Solving",
        "question": "Why should edge cases be considered when testing a solution?",
        "options": ["They make the program slower", "They reveal failures at boundary or unusual inputs", "They replace normal test cases", "They remove the need for validation"],
        "answer": "They reveal failures at boundary or unusual inputs"
    }
]


# ============================================================
# HYBRID QUESTION GENERATION
# ============================================================

SKILLS = [
    "Python",
    "SQL",
    "DSA",
    "Machine Learning",
    "Problem Solving",
]

AI_QUESTIONS_PER_SKILL = 1
BANK_QUESTIONS_PER_SKILL = 2
TEMPLATE_QUESTIONS_PER_SKILL = 1


def _question_id(question):
    """Create a stable ID from the question text."""
    normalized = " ".join(str(question).lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:20]


def _make_question(skill, question, options, answer, source):
    """Create a consistent question record and attach generation metadata."""
    clean_options = [str(option).strip() for option in options]
    return {
        "id": _question_id(question),
        "skill": skill,
        "question": str(question).strip(),
        "options": clean_options,
        "answer": str(answer).strip(),
        "source": source,
    }


def _numeric_options(correct, distractors):
    """Build four distinct options while preserving the correct answer."""
    values = [str(correct)]
    for value in distractors:
        value = str(value)
        if value not in values:
            values.append(value)
    fallback = 1
    while len(values) < 4:
        candidate = str(int(correct) + fallback)
        if candidate not in values:
            values.append(candidate)
        fallback += 1
    random.shuffle(values)
    return values[:4]


def generate_template_questions(skill, count=8):
    """
    Generate locally computed or rule-based questions.
    Randomized values and scenarios create fresh prompts on each attempt.
    """
    generated = []
    tables = ["employees", "orders", "students", "products", "transactions"]
    columns = ["salary", "age", "price", "score", "quantity", "created_at"]
    labels = ["emails", "customer reviews", "transactions", "support tickets"]

    if skill == "Python":
        for _ in range(count * 3):
            kind = random.choice(["addition", "remainder", "index", "power", "list_length"])
            if kind == "addition":
                a, b = random.randint(4, 35), random.randint(3, 25)
                answer = a + b
                question = f"What is the output of {a} + {b} in Python?"
                options = _numeric_options(answer, [answer + 1, answer - 1, a * b])
            elif kind == "remainder":
                divisor = random.randint(3, 9)
                number = random.randint(20, 90)
                answer = number % divisor
                question = f"What is the value of {number} % {divisor} in Python?"
                options = _numeric_options(answer, [answer + 1, divisor, number // divisor])
            elif kind == "index":
                values = random.sample(range(10, 90), 4)
                index = random.randrange(4)
                answer = values[index]
                question = f"What value is returned by values[{index}] for values = {values}?"
                options = _numeric_options(answer, [v for v in values if v != answer])
            elif kind == "power":
                base = random.randint(2, 5)
                exponent = random.randint(2, 3)
                answer = base ** exponent
                question = f"What is the result of {base} ** {exponent} in Python?"
                options = _numeric_options(answer, [answer + base, answer - 1, base * exponent])
            else:
                values = random.sample(range(1, 60), random.randint(3, 7))
                answer = len(values)
                question = f"What does len(values) return when values = {values}?"
                options = _numeric_options(answer, [answer + 1, answer - 1, values[0]])
            generated.append(_make_question(skill, question, options, str(answer), "template"))

    elif skill == "SQL":
        for _ in range(count * 2):
            table = random.choice(tables)
            column = random.choice(columns)
            threshold = random.randint(10, 900)
            kind = random.choice([
                "where", "order", "count", "distinct",
                "group", "having", "update", "insert"
            ])
            if kind == "where":
                question = (
                    f"You need only rows from {table} where {column} > {threshold}. "
                    "Which SQL clause filters the rows?"
                )
                options, answer = ["ORDER BY", "WHERE", "GROUP BY", "HAVING"], "WHERE"
            elif kind == "order":
                question = f"Which SQL clause sorts rows in {table} by {column}?"
                options, answer = ["GROUP BY", "ORDER BY", "HAVING", "DISTINCT"], "ORDER BY"
            elif kind == "count":
                question = f"Which SQL aggregate counts the rows in {table}?"
                options, answer = ["SUM(*)", "COUNT(*)", "TOTAL(*)", "NUMBER(*)"], "COUNT(*)"
            elif kind == "distinct":
                question = f"Which SQL keyword returns distinct values from {column} in {table}?"
                options, answer = ["UNIQUE", "DISTINCT", "DIFFERENT", "FILTER"], "DISTINCT"
            elif kind == "group":
                question = f"You need totals grouped by {column} in {table}. Which clause is used?"
                options, answer = ["ORDER BY", "GROUP BY", "WHERE", "LIMIT"], "GROUP BY"
            elif kind == "having":
                question = f"Which SQL clause filters grouped results after aggregation in {table}?"
                options, answer = ["WHERE", "HAVING", "FROM", "SELECT"], "HAVING"
            elif kind == "update":
                question = f"Which SQL command changes existing {column} values in {table}?"
                options, answer = ["INSERT", "UPDATE", "CREATE", "SELECT"], "UPDATE"
            else:
                question = f"Which SQL command adds a new row to {table}?"
                options, answer = ["ALTER", "INSERT", "UPDATE", "DROP"], "INSERT"
            generated.append(_make_question(skill, question, options, answer, "template"))

    elif skill == "DSA":
        for _ in range(count * 2):
            kind = random.choice(["linear", "binary", "stack", "queue", "bfs", "dfs", "tree", "sort"])
            n = random.choice([32, 64, 100, 128, 256, 500])
            if kind == "linear":
                question = f"A linear search checks an unsorted array of {n} items. What is its worst-case time complexity?"
                options, answer = ["O(1)", "O(log n)", "O(n)", "O(n log n)"], "O(n)"
            elif kind == "binary":
                question = f"A binary search is performed on a sorted array of {n} items. What is its time complexity?"
                options, answer = ["O(n)", "O(log n)", "O(n²)", "O(1)"], "O(log n)"
            elif kind == "stack":
                item = random.choice(["function calls", "browser history", "undo operations"])
                question = f"Which data structure is suitable for managing {item} in last-in, first-out order?"
                options, answer = ["Queue", "Stack", "Graph", "Hash table"], "Stack"
            elif kind == "queue":
                item = random.choice(["print jobs", "customers at a counter", "tasks waiting to run"])
                question = f"Which data structure processes {item} in first-in, first-out order?"
                options, answer = ["Stack", "Queue", "Tree", "Heap"], "Queue"
            elif kind == "bfs":
                question = f"Which data structure is commonly used by breadth-first search when exploring a graph of {n} vertices?"
                options, answer = ["Stack", "Queue", "Binary search tree", "Priority array"], "Queue"
            elif kind == "dfs":
                question = f"Which structure is commonly used to manage the frontier in depth-first search of a graph with {n} vertices?"
                options, answer = ["Queue", "Stack", "Sorted array", "Circular buffer only"], "Stack"
            elif kind == "tree":
                question = "Which tree traversal visits the left subtree, then the root, then the right subtree?"
                options, answer = ["Preorder", "Postorder", "Inorder", "Level order"], "Inorder"
            else:
                question = "Which sorting algorithm repeatedly selects the smallest remaining element and places it next?"
                options, answer = ["Merge sort", "Selection sort", "Quick sort", "Heap sort"], "Selection sort"
            generated.append(_make_question(skill, question, options, answer, "template"))

    elif skill == "Machine Learning":
        for _ in range(count * 2):
            kind = random.choice(["supervised", "unsupervised", "classification", "regression", "f1", "validation", "overfit", "regularize"])
            subject = random.choice(labels)
            if kind == "supervised":
                question = f"A model learns from labelled examples of {subject}. Which learning approach is being used?"
                options, answer = ["Unsupervised learning", "Supervised learning", "Clustering", "Dimensionality reduction"], "Supervised learning"
            elif kind == "unsupervised":
                question = f"A model groups {subject} without supplied category labels. Which learning approach is this?"
                options, answer = ["Supervised learning", "Unsupervised learning", "Classification with labels", "Rule-based learning"], "Unsupervised learning"
            elif kind == "classification":
                question = f"A system predicts whether {subject} belong to one of two categories. Which task is this?"
                options, answer = ["Regression", "Classification", "Clustering only", "Dimensionality reduction"], "Classification"
            elif kind == "regression":
                target = random.choice(["house prices", "delivery time", "monthly sales"])
                question = f"A model predicts a continuous value such as {target}. Which task is this?"
                options, answer = ["Classification", "Regression", "Clustering", "Association"], "Regression"
            elif kind == "f1":
                question = "Which evaluation metric is the harmonic mean of precision and recall?"
                options, answer = ["Accuracy", "F1-score", "Mean squared error", "R-squared"], "F1-score"
            elif kind == "validation":
                question = "Which dataset is commonly used to compare model settings during development?"
                options, answer = ["Training set", "Validation set", "Production set", "Only the final test set"], "Validation set"
            elif kind == "overfit":
                question = "A model performs very well on training data but poorly on new examples. What is this called?"
                options, answer = ["Underfitting", "Overfitting", "Normalization", "Feature scaling"], "Overfitting"
            else:
                question = "Which technique discourages overly complex models by adding a penalty to the learning objective?"
                options, answer = ["Regularization", "Tokenization", "Sorting", "Data deletion"], "Regularization"
            generated.append(_make_question(skill, question, options, answer, "template"))

    elif skill == "Problem Solving":
        for _ in range(count * 2):
            kind = random.choice(["requirements", "debug", "decompose", "edge", "dryrun", "test", "pseudo", "compare"])
            scenario = random.choice(["a billing application", "a student portal", "an inventory system", "a booking system"])
            if kind == "requirements":
                question = f"Before coding {scenario}, what should a developer clarify first?"
                options, answer = ["Start implementation immediately", "Understand the requirements", "Delete input data", "Choose random variables"], "Understand the requirements"
            elif kind == "debug":
                question = f"A feature in {scenario} produces an incorrect result. What activity helps locate and fix the defect?"
                options, answer = ["Debugging", "Formatting", "Deployment", "Compression"], "Debugging"
            elif kind == "decompose":
                question = f"What is the benefit of decomposing {scenario} into smaller tasks?"
                options, answer = ["It breaks a complex problem into manageable parts", "It removes the need for testing", "It guarantees no defects", "It replaces requirements"], "It breaks a complex problem into manageable parts"
            elif kind == "edge":
                question = f"Why test boundary values in {scenario}?"
                options, answer = ["They reveal failures at limits or unusual inputs", "They replace all normal tests", "They remove validation", "They guarantee perfect performance"], "They reveal failures at limits or unusual inputs"
            elif kind == "dryrun":
                question = f"What is a dry run when checking an algorithm for {scenario}?"
                options, answer = ["Tracing the steps with sample input", "Deleting the algorithm", "Deploying without checks", "Changing the database"], "Tracing the steps with sample input"
            elif kind == "test":
                question = f"After implementing a solution for {scenario}, what should happen before release?"
                options, answer = ["Skip verification", "Test it with suitable inputs", "Remove error handling", "Ignore constraints"], "Test it with suitable inputs"
            elif kind == "pseudo":
                question = f"How can pseudocode help when planning {scenario}?"
                options, answer = ["Describe logic without depending on a programming language", "Execute machine instructions", "Store production records", "Measure network speed"], "Describe logic without depending on a programming language"
            else:
                question = f"When choosing between two solutions for {scenario}, what should be compared?"
                options, answer = ["Correctness and efficiency", "Only code length", "Variable names only", "Number of comments only"], "Correctness and efficiency"
            generated.append(_make_question(skill, question, options, answer, "template"))

    # Deduplicate and shuffle generated candidate questions.
    unique = {}
    for item in generated:
        unique[item["id"]] = item
    candidates = list(unique.values())
    random.shuffle(candidates)
    return candidates[:count]


def _validate_ai_question(item, skill):
    """Reject malformed AI output before it can enter a live assessment."""
    if not isinstance(item, dict):
        return None

    question = str(item.get("question", "")).strip()
    options = item.get("options")
    answer = str(item.get("answer", "")).strip()

    if not question or len(question) < 12:
        return None
    if not isinstance(options, list) or len(options) != 4:
        return None

    options = [str(option).strip() for option in options]
    if any(not option for option in options):
        return None
    if len({option.casefold() for option in options}) != 4:
        return None
    if answer not in options:
        return None

    # Avoid questions that exactly duplicate a question already in the bank.
    existing_texts = {
        " ".join(q.get("question", "").lower().split())
        for q in QUESTIONS
    }
    if " ".join(question.lower().split()) in existing_texts:
        return None

    return _make_question(skill, question, options, answer, "ai")


def generate_ai_questions():
    """
    Optionally request one question for each skill using OpenAI's Chat
    Completions JSON mode. Returns an empty list when no API key is configured
    or the API is unavailable; local generation remains fully functional.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return []

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    prompt = {
        "skills": SKILLS,
        "requirements": (
            "Create exactly one beginner-to-intermediate multiple-choice "
            "question for each listed skill. Each question must have exactly "
            "four distinct options and exactly one correct answer. Avoid "
            "trick questions, ambiguous wording, and questions that depend "
            "on missing context. Keep questions suitable for a student skill "
            "assessment. Return JSON only in the shape "
            '{"questions":[{"skill":"Python","question":"...","options":["...","...","...","..."],"answer":"..."}]}.'
        ),
        "avoid_questions": [q["question"] for q in QUESTIONS],
    }

    payload = {
        "model": model,
        "temperature": 0.7,
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "skillpath_assessment_questions",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "questions": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "skill": {
                                        "type": "string",
                                        "enum": SKILLS,
                                    },
                                    "question": {"type": "string"},
                                    "options": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                    },
                                    "answer": {"type": "string"},
                                },
                                "required": [
                                    "skill",
                                    "question",
                                    "options",
                                    "answer",
                                ],
                                "additionalProperties": False,
                            },
                        }
                    },
                    "required": ["questions"],
                    "additionalProperties": False,
                },
            },
        },
        "messages": [
            {
                "role": "system",
                "content": (
                    "You create accurate educational multiple-choice questions. "
                    "Return valid JSON. Ensure the answer exactly matches one "
                    "of the four option strings."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(prompt, ensure_ascii=False),
            },
        ],
    }

    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            result = json.loads(response.read().decode("utf-8"))

        content = result["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        raw_questions = parsed.get("questions", [])

        accepted = []
        for skill in SKILLS:
            matching = [
                item for item in raw_questions
                if isinstance(item, dict) and item.get("skill") == skill
            ]
            if matching:
                validated = _validate_ai_question(matching[0], skill)
                if validated:
                    accepted.append(validated)

        return accepted

    except Exception:
        # Never block a student's assessment because an external AI service failed.
        return []


def get_previously_used_question_ids():
    """Read prior question IDs for this student, if available."""
    student = st.session_state.get("student", {}) or {}
    email = student.get("email")
    if not email:
        return set()

    try:
        cursor = assessments_collection.find(
            {"student_email": email},
            {"question_ids": 1},
        ).limit(200)

        used = set()
        for record in cursor:
            used.update(record.get("question_ids", []))
        return used
    except Exception:
        return set()


def _select_unseen(pool, count, used_ids):
    """Prefer unseen questions, then allow repeats if the pool is exhausted."""
    unseen = [q for q in pool if q["id"] not in used_ids]
    random.shuffle(unseen)

    if len(unseen) >= count:
        return unseen[:count]

    selected = unseen[:]
    remaining = count - len(selected)
    already_selected = {q["id"] for q in selected}
    repeatable = [
        q for q in pool
        if q["id"] not in already_selected
    ]
    random.shuffle(repeatable)
    selected.extend(repeatable[:remaining])
    return selected


def build_hybrid_question_set():
    """
    Build 20 questions: per domain, 2 curated + 1 template + 1 AI.
    If AI is unavailable, replace its slot with another template question.
    """
    used_ids = get_previously_used_question_ids()
    ai_questions = generate_ai_questions()
    selected = []
    source_counts = {"bank": 0, "template": 0, "ai": 0}

    for skill in SKILLS:
        bank_pool = [
            _make_question(
                skill,
                q["question"],
                q["options"],
                q["answer"],
                "bank",
            )
            for q in QUESTIONS
            if q.get("skill") == skill
        ]

        bank_ids = {q["id"] for q in bank_pool}
        template_pool = [
            q for q in generate_template_questions(skill, count=8)
            if q["id"] not in bank_ids
        ]
        template_ids = {q["id"] for q in template_pool}
        ai_pool = [
            q for q in ai_questions
            if q["skill"] == skill
            and q["id"] not in bank_ids
            and q["id"] not in template_ids
        ]

        # Keep the mix balanced when AI is available.
        chosen = []
        chosen.extend(_select_unseen(bank_pool, 2, used_ids))
        chosen.extend(_select_unseen(template_pool, 1, used_ids))

        if ai_pool:
            ai_choice = _select_unseen(ai_pool, 1, used_ids)
            if ai_choice:
                chosen.extend(ai_choice)
            else:
                chosen.extend(_select_unseen(template_pool, 1, used_ids | {q["id"] for q in chosen}))
        else:
            chosen.extend(
                _select_unseen(
                    template_pool,
                    2,
                    used_ids | {q["id"] for q in chosen},
                )
            )

        # If a small bank/pool ever leaves a slot empty, fill from local templates.
        if len(chosen) < 4:
            chosen_ids = {q["id"] for q in chosen}
            extras = [
                q for q in template_pool
                if q["id"] not in chosen_ids
            ]
            chosen.extend(extras[:4 - len(chosen)])

        # Remove any accidental duplicate question IDs before finalizing the domain.
        unique_chosen = []
        seen_chosen = set()
        for candidate in chosen:
            if candidate["id"] not in seen_chosen:
                unique_chosen.append(candidate)
                seen_chosen.add(candidate["id"])

        if len(unique_chosen) < 4:
            backup_pool = bank_pool + template_pool
            for candidate in _select_unseen(
                backup_pool,
                4 - len(unique_chosen),
                used_ids | seen_chosen,
            ):
                if candidate["id"] not in seen_chosen:
                    unique_chosen.append(candidate)
                    seen_chosen.add(candidate["id"])

        for question in unique_chosen[:4]:
            source_counts[question["source"]] = (
                source_counts.get(question["source"], 0) + 1
            )
            # Shuffle answer options without changing the answer key.
            question["options"] = list(question["options"])
            random.shuffle(question["options"])
            selected.append(question)

    # Final uniqueness guard across all five domains.
    deduplicated = []
    final_ids = set()
    for question in selected:
        if question["id"] not in final_ids:
            deduplicated.append(question)
            final_ids.add(question["id"])
    selected = deduplicated

    if len(selected) != TOTAL_QUESTIONS:
        raise RuntimeError(
            f"Hybrid generator created {len(selected)} questions instead of {TOTAL_QUESTIONS}."
        )

    return selected, source_counts


# ============================================================
# SESSION STATE
# ============================================================

def initialize_assessment_state():

    defaults = {
        "assessment_started": False,
        "assessment_submitted": False,

        "assessment_start_time": None,
        "assessment_end_time": None,

        "assessment_questions": [],
        "assessment_answers": {},

        "assessment_scores": {},
        "assessment_marks": {},

        "overall_score": 0,
        "overall_marks": 0,

        "assessment_attempt": 0,

        "assessment_auto_submitted": False,
        "assessment_question_sources": {},
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value


initialize_assessment_state()


# ============================================================
# START A NEW TEST
# ============================================================

def start_new_assessment():

    # Prepare a balanced hybrid set: verified bank + templates + optional AI.
    with st.spinner("Preparing your personalized question set..."):
        questions, source_counts = build_hybrid_question_set()

    # Clear all previous answers.
    st.session_state["assessment_answers"] = {}

    # Clear previous results.
    st.session_state["assessment_scores"] = {}
    st.session_state["assessment_marks"] = {}

    st.session_state["overall_score"] = 0
    st.session_state["overall_marks"] = 0

    # Increase attempt number.
    st.session_state["assessment_attempt"] = (
        st.session_state.get(
            "assessment_attempt",
            0
        ) + 1
    )

    # Start timer.
    start_time = time.time()

    st.session_state["assessment_start_time"] = start_time

    st.session_state["assessment_end_time"] = (
        start_time + TIME_LIMIT_SECONDS
    )

    # Store new questions.
    st.session_state["assessment_questions"] = questions
    st.session_state["assessment_question_sources"] = source_counts

    # Set assessment state.
    st.session_state["assessment_started"] = True
    st.session_state["assessment_submitted"] = False
    st.session_state["assessment_auto_submitted"] = False

    # Navigate to assessment.
    st.session_state["page"] = "assessment"

    st.rerun()


# ============================================================
# INSTRUCTIONS PAGE
# ============================================================

def assessment_instructions_page():

    # Page-scoped contrast fix: keep the shared navy theme while making
    # Streamlit's native headings, descriptions and metric text readable.
    st.markdown(
        """
        <div class="assessment-page-theme"></div>
        <style>
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] h1,
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] h2,
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] h3,
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] h4 {
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
            opacity: 1 !important;
        }
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] p,
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] label,
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"],
        .stApp:has(.assessment-page-theme) [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"] * {
            color: #E6EEFF !important;
            -webkit-text-fill-color: #E6EEFF !important;
            opacity: 1 !important;
        }
        .stApp:has(.assessment-page-theme) [data-testid="stMetricLabel"],
        .stApp:has(.assessment-page-theme) [data-testid="stMetricLabel"] *,
        .stApp:has(.assessment-page-theme) [data-testid="stMetricValue"],
        .stApp:has(.assessment-page-theme) [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
        }

        /* Dark metric cards: white text remains readable without browser selection. */
        .stApp:has(.assessment-page-theme) [data-testid="stMetric"] {
            background: linear-gradient(135deg, #172554, #20245B) !important;
            border: 1px solid #38BDF8 !important;
            border-radius: 14px !important;
            padding: 16px 18px !important;
        }
        .stApp:has(.assessment-page-theme) [data-testid="stMetric"] *,
        .stApp:has(.assessment-page-theme) [data-testid="stMetricLabel"],
        .stApp:has(.assessment-page-theme) [data-testid="stMetricValue"],
        .stApp:has(.assessment-page-theme) [data-testid="stMetricDelta"] {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
            font-weight: 800 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.title("📝 Skill Assessment")

    st.write(
        "Before starting the assessment, please read the instructions carefully."
    )

    st.markdown("")


    # --------------------------------------------------------
    # INSTRUCTIONS
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("📋 Test Instructions")

        instructions = [

            "The assessment contains 20 questions.",

            "Each question carries 1 mark.",

            "The maximum score is 20 marks.",

            "The total duration of the assessment is 20 minutes.",

            "The timer starts only after you click Start Test.",

            "Questions cover Python, SQL, DSA, Machine Learning and Problem Solving.",

            "No answer will be selected automatically.",

            "If the timer reaches zero, the assessment will be submitted automatically.",

            "You can submit the assessment before the time limit.",

            "A retest will generate a different randomized question order.",

        ]

        instruction_columns = st.columns(2, gap="small")

        for number, instruction in enumerate(instructions, start=1):
            column = instruction_columns[(number - 1) % 2]

            with column:
                st.markdown(
                    f"""
                    <div style="
                        display:flex;
                        align-items:center;
                        gap:12px;
                        min-height:48px;
                        padding:10px 13px;
                        margin:0 0 8px 0;
                        border-radius:11px;
                        background:linear-gradient(135deg,#17345c,#123b53);
                        border:1px solid #2877c8;
                        color:#f8fafc;
                        font-size:13px;
                        line-height:1.4;
                        box-sizing:border-box;
                    ">
                        <span style="
                            flex:0 0 32px;
                            width:32px;
                            height:26px;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            border-radius:999px;
                            background:linear-gradient(135deg,#6366f1,#0891b2);
                            color:#ffffff;
                            font-weight:800;
                        ">{number}.</span>
                        <span style="color:#f8fafc;">{instruction}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


    st.markdown("")


    # --------------------------------------------------------
    # SUMMARY CARDS
    # --------------------------------------------------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "Questions",
            "20"
        )

    with c2:

        st.metric(
            "Total Marks",
            "20"
        )

    with c3:

        st.metric(
            "Duration",
            "20 min"
        )

    with c4:

        st.metric(
            "Marks / Question",
            "1"
        )


    st.markdown("")


    st.warning(
        "⚠️ Once you click Start Test, the 20-minute timer will begin."
    )


    # --------------------------------------------------------
    # START BUTTON
    # --------------------------------------------------------

    left, center, right = st.columns(
        [1, 2, 1]
    )

    with center:

        if st.button(
            "🚀 Start Test",
            type="primary",
            use_container_width=True
        ):

            start_new_assessment()


# ============================================================
# GET REMAINING TIME
# ============================================================

def get_remaining_seconds():

    end_time = st.session_state.get(
        "assessment_end_time"
    )

    if not end_time:
        return 0

    remaining = int(
        end_time - time.time()
    )

    return max(
        0,
        remaining
    )


# ============================================================
# FIXED TIMER
# ============================================================

def display_timer():

    remaining = get_remaining_seconds()

    minutes = remaining // 60
    seconds = remaining % 60


    # Change appearance during final minute.

    if remaining <= 60:

        border_color = "#dc2626"
        background_color = "#fff1f2"
        text_color = "#b91c1c"

    else:

        border_color = "#4f46e5"
        background_color = "#eef2ff"
        text_color = "#4338ca"


    # IMPORTANT:
    #
    # position: fixed
    #
    # means the timer is attached to the browser viewport
    # and does NOT move when the user scrolls.
    #
    # st.html() is used instead of st.markdown() so that
    # the HTML/CSS is rendered instead of appearing as text.

    st.html(
        f"""
        <style>

        /* ==================================================
           SKILLPATH AI FIXED TIMER
           ================================================== */

        #skillpath-fixed-timer {{

            position: fixed !important;

            top: 18px !important;

            right: 28px !important;

            z-index: 999999999 !important;

            width: 235px !important;

            min-height: 78px !important;

            box-sizing: border-box !important;

            padding: 12px 18px !important;

            border-radius: 16px !important;

            border: 2px solid
                {border_color} !important;

            background:
                {background_color} !important;

            box-shadow:
                0 8px 25px
                rgba(15, 23, 42, 0.18) !important;

            display: flex !important;

            flex-direction: column !important;

            align-items: center !important;

            justify-content: center !important;

            text-align: center !important;

            font-family:
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif !important;

        }}


        #skillpath-fixed-timer
        .timer-title {{

            color:
                {text_color} !important;

            font-size:
                12px !important;

            font-weight:
                800 !important;

            letter-spacing:
                0.5px !important;

            margin:
                0 0 5px 0 !important;

            padding:
                0 !important;

        }}


        #skillpath-fixed-timer
        .timer-value {{

            color:
                {text_color} !important;

            font-size:
                30px !important;

            line-height:
                1 !important;

            font-weight:
                900 !important;

            font-variant-numeric:
                tabular-nums !important;

            letter-spacing:
                1px !important;

            margin:
                0 !important;

            padding:
                0 !important;

        }}


        /* ==================================================
           MOBILE
           ================================================== */

        @media (max-width: 700px) {{

            #skillpath-fixed-timer {{

                top:
                    10px !important;

                right:
                    10px !important;

                width:
                    175px !important;

                min-height:
                    65px !important;

                padding:
                    9px 12px !important;

            }}


            #skillpath-fixed-timer
            .timer-title {{

                font-size:
                    10px !important;

            }}


            #skillpath-fixed-timer
            .timer-value {{

                font-size:
                    25px !important;

            }}

        }}

        </style>


        <div id="skillpath-fixed-timer">

            <div class="timer-title">
                ⏱️ TIME REMAINING
            </div>

            <div class="timer-value">
                {minutes:02d}:{seconds:02d}
            </div>

        </div>
        """
    )

    return remaining


# ============================================================
# CALCULATE RESULTS
# ============================================================

def calculate_results(
    questions,
    answers
):

    skill_marks = {}

    skill_totals = {}

    total_marks = 0


    for question in questions:

        skill = question["skill"]

        skill_totals[skill] = (
            skill_totals.get(
                skill,
                0
            ) + 1
        )

        skill_marks.setdefault(
            skill,
            0
        )


        selected_answer = answers.get(
            question["question"]
        )


        if selected_answer == question["answer"]:

            skill_marks[skill] += 1

            total_marks += 1


    skill_scores = {}


    for skill in skill_totals:

        marks = skill_marks.get(
            skill,
            0
        )

        total = skill_totals[skill]

        skill_scores[skill] = (
            marks / total
        ) * 100


    overall_percentage = (
        total_marks /
        TOTAL_MARKS
    ) * 100


    return (
        skill_marks,
        skill_scores,
        total_marks,
        overall_percentage
    )


# ============================================================
# SAVE RESULT TO MONGODB
# ============================================================

def save_result(
    skill_marks,
    skill_scores,
    total_marks,
    overall_percentage
):

    student = st.session_state.get(
        "student",
        {}
    )


    result_document = {

        "student_email":
            student.get(
                "email"
            ),

        "student_name":
            student.get(
                "name"
            ),

        "scores":
            skill_scores,

        "skill_marks":
            skill_marks,

        "overall_score":
            overall_percentage,

        "overall_marks":
            total_marks,

        "obtained_marks":
            total_marks,

        "question_ids": [q.get("id", _question_id(q.get("question", ""))) for q in st.session_state.get("assessment_questions", [])],

        "question_sources": st.session_state.get("assessment_question_sources", {}),

        "attempt":
            st.session_state.get(
                "assessment_attempt",
                1
            ),

        "completed_at":
            datetime.now()
    }


    try:

        assessments_collection.insert_one(
            result_document
        )

    except Exception as error:

        st.error(
            f"Unable to save assessment result: {error}"
        )


# ============================================================
# SUBMIT ASSESSMENT
# ============================================================

def submit_assessment(
    auto_submitted=False
):

    questions = st.session_state.get(
        "assessment_questions",
        []
    )

    answers = st.session_state.get(
        "assessment_answers",
        {}
    )


    (
        skill_marks,
        skill_scores,
        total_marks,
        overall_percentage
    ) = calculate_results(
        questions,
        answers
    )


    # Store results.

    st.session_state[
        "assessment_marks"
    ] = skill_marks

    st.session_state[
        "assessment_scores"
    ] = skill_scores

    st.session_state[
        "overall_marks"
    ] = total_marks

    st.session_state[
        "overall_score"
    ] = overall_percentage

    st.session_state[
        "assessment_auto_submitted"
    ] = auto_submitted

    st.session_state[
        "assessment_submitted"
    ] = True

    st.session_state[
        "assessment_started"
    ] = False


    # Save to MongoDB.

    save_result(
        skill_marks,
        skill_scores,
        total_marks,
        overall_percentage
    )


    st.rerun()


# ============================================================
# RESULTS PAGE
# ============================================================

def show_results():

    # Scope result-card styling to this page only.
    st.html(
        """
        <div class="assessment-results-theme"></div>
        <style>
        .stApp:has(.assessment-results-theme) [data-testid="stMetric"] {
            background: linear-gradient(135deg, #172554 0%, #25205F 58%, #123B59 100%) !important;
            border: 1px solid #38BDF8 !important;
            border-radius: 16px !important;
            padding: 20px 22px !important;
            min-height: 112px !important;
            box-shadow: 0 0 16px rgba(56, 189, 248, 0.12) !important;
        }
        .stApp:has(.assessment-results-theme) [data-testid="stMetric"] *,
        .stApp:has(.assessment-results-theme) [data-testid="stMetricLabel"],
        .stApp:has(.assessment-results-theme) [data-testid="stMetricValue"],
        .stApp:has(.assessment-results-theme) [data-testid="stMetricDelta"],
        .stApp:has(.assessment-results-theme) [data-testid="stCaption"] {
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
            opacity: 1 !important;
        }
        .stApp:has(.assessment-results-theme) [data-testid="stMetricLabel"] {
            font-size: 16px !important;
            font-weight: 700 !important;
        }
        .stApp:has(.assessment-results-theme) [data-testid="stMetricValue"] {
            font-size: 30px !important;
            font-weight: 800 !important;
        }
        .stApp:has(.assessment-results-theme) [data-testid="stCaption"] {
            font-size: 14px !important;
            font-weight: 600 !important;
        }

        /* Keep both result buttons identical in size and alignment. */
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] {
            width: 100% !important;
        }
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] > button,
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[data-testid^="stBaseButton"] {
            box-sizing: border-box !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            width: 100% !important;
            height: 52px !important;
            min-height: 52px !important;
            max-height: 52px !important;
            padding: 0 16px !important;
            margin: 0 !important;
            border-radius: 12px !important;
            font-size: 15px !important;
            font-weight: 700 !important;
            line-height: 1.2 !important;
            opacity: 1 !important;
            box-shadow: none !important;
            outline: none !important;
        }

        /* Retest button */
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(100deg, #4F46E5 0%, #2563EB 55%, #0891B2 100%) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            border: none !important;
        }

        /* Back to Dashboard button */
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="secondary"] {
            background: linear-gradient(100deg, #4F46E5 0%, #2563EB 55%, #0891B2 100%) !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            border: none !important;
        }

        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="primary"] *,
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="secondary"] * {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
            font-size: 15px !important;
            font-weight: 700 !important;
        }

        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="primary"]:hover,
        .stApp:has(.assessment-results-theme) [data-testid="stButton"] button[kind="secondary"]:hover {
            background: linear-gradient(100deg, #6366F1 0%, #3B82F6 55%, #06B6D4 100%) !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
        }
        </style>
        """
    )

    st.title(
        "🎉 Assessment Results"
    )


    marks = st.session_state.get(
        "overall_marks",
        0
    )

    percentage = st.session_state.get(
        "overall_score",
        0
    )


    # --------------------------------------------------------
    # SUBMISSION MESSAGE
    # --------------------------------------------------------

    if st.session_state.get(
        "assessment_auto_submitted",
        False
    ):

        st.warning(
            "⏰ Time is over. Your assessment was submitted automatically."
        )

    else:

        st.success(
            "✅ Assessment submitted successfully!"
        )


    # --------------------------------------------------------
    # OVERALL RESULT
    # --------------------------------------------------------

    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Marks Obtained",
            f"{int(marks)} / 20"
        )


    with col2:

        st.metric(
            "Percentage",
            f"{float(percentage):.0f}%"
        )


    st.markdown("---")


    # --------------------------------------------------------
    # SKILL-WISE RESULT
    # --------------------------------------------------------

    st.subheader(
        "📊 Skill-wise Performance"
    )


    skill_marks = st.session_state.get(
        "assessment_marks",
        {}
    )


    skill_scores = st.session_state.get(
        "assessment_scores",
        {}
    )


    skills = [
        "Python",
        "SQL",
        "DSA",
        "Machine Learning",
        "Problem Solving"
    ]


    columns = st.columns(5)


    for index, skill in enumerate(
        skills
    ):

        with columns[index]:

            skill_mark = int(
                skill_marks.get(
                    skill,
                    0
                )
            )

            skill_percentage = float(
                skill_scores.get(
                    skill,
                    0
                )
            )


            st.metric(
                skill,
                f"{skill_percentage:.0f}%"
            )


            st.caption(
                f"{skill_mark} / 4 marks"
            )


    st.markdown("---")


    # --------------------------------------------------------
    # BUTTONS
    # --------------------------------------------------------

    col1, col2 = st.columns(2)


    with col1:

        if st.button(
            "🔄 Retest",
            type="primary",
            use_container_width=True
        ):

            start_new_assessment()


    with col2:

        if st.button(
            "🏠 Back to Dashboard",
            use_container_width=True
        ):

            st.session_state[
                "assessment_submitted"
            ] = False

            st.session_state[
                "assessment_started"
            ] = False

            st.session_state[
                "page"
            ] = "dashboard"

            st.rerun()


# ============================================================
# MAIN ASSESSMENT PAGE
# ============================================================

def skill_assessment_page():

    # Keep question text readable on the navy assessment background.
    # Metric-card styling is limited to the intro page marker above.
    st.markdown(
        """
        <div class="active-assessment-page-theme"></div>
        <style>
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] h1,
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] h2,
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] h3,
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] h4,
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] p,
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] [data-testid="stCaption"],
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"],
        .stApp:has(.active-assessment-page-theme) [data-testid="stMainBlockContainer"] [data-testid="stMarkdownContainer"] * {
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
            opacity: 1 !important;
        }

        /* Multiple-choice options: dark surface + white readable labels. */
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [role="radiogroup"] label {
            background: #172554 !important;
            border: 1px solid #38BDF8 !important;
            border-radius: 10px !important;
            padding: 8px 14px !important;
            margin: 5px 0 !important;
            opacity: 1 !important;
        }
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [role="radiogroup"] label *,
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [role="radiogroup"] label p,
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [role="radiogroup"] label span {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
            font-weight: 600 !important;
        }
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [role="radiogroup"] label:hover {
            background: #243B78 !important;
            border-color: #A78BFA !important;
        }
        .stApp:has(.active-assessment-page-theme) [data-testid="stRadio"] [data-testid="stWidgetLabel"] {
            color: #F8FAFC !important;
            -webkit-text-fill-color: #F8FAFC !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # SHOW RESULTS IF SUBMITTED
    # --------------------------------------------------------

    if st.session_state.get(
        "assessment_submitted",
        False
    ):

        show_results()

        return


    # --------------------------------------------------------
    # SAFETY CHECK
    # --------------------------------------------------------

    if not st.session_state.get(
        "assessment_started",
        False
    ):

        st.session_state[
            "page"
        ] = "assessment_intro"

        st.rerun()

        return


    # --------------------------------------------------------
    # GET QUESTIONS
    # --------------------------------------------------------

    questions = st.session_state.get(
        "assessment_questions",
        []
    )


    if not questions:

        st.session_state[
            "page"
        ] = "assessment_intro"

        st.rerun()

        return


    # --------------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------------

    st.title(
        "📝 Skill Assessment"
    )


    st.caption(
        "20 questions • 20 marks • 20 minutes • 1 mark per question"
    )


    # --------------------------------------------------------
    # FIXED TIMER
    # --------------------------------------------------------

    remaining = display_timer()


    # --------------------------------------------------------
    # PROGRESS
    # --------------------------------------------------------

    answers = st.session_state.get(
        "assessment_answers",
        {}
    )


    answered_count = len(
        answers
    )


    progress_percent = int(
        (answered_count / TOTAL_QUESTIONS) * 100
    )

    st.markdown(
        f"""
        <div style="
            width:100%;
            height:12px;
            margin:10px 0 8px 0;
            padding:0;
            overflow:hidden;
            border-radius:999px;
            background:rgba(226,232,240,0.24);
            border:1px solid rgba(226,232,240,0.48);
            box-sizing:border-box;
        ">
            <div style="
                width:{progress_percent}%;
                height:100%;
                min-width:0;
                border-radius:999px;
                background:linear-gradient(90deg,#6366f1 0%,#06b6d4 100%);
                transition:width 0.25s ease;
            "></div>
        </div>
        """,
        unsafe_allow_html=True
    )


    st.caption(
        f"{answered_count} / {TOTAL_QUESTIONS} questions answered"
    )


    # --------------------------------------------------------
    # QUESTIONS
    # --------------------------------------------------------

    for index, question in enumerate(
        questions
    ):
        st.subheader(
            f"{index + 1}. {question['question']}"
        )
        st.caption(
            f"{question['skill']} • 1 mark"
        )
        # The attempt number is part of the key.
        #
        # Therefore a retest receives completely fresh
        # radio-button state.
        question_key = (
            f"assessment_"
            f"{st.session_state['assessment_attempt']}_"
            f"{index}"
        )
        options = [
            "Select an answer"
        ] + question["options"]
        selected_answer = st.radio(
            "Answer",
            options,
            index=0,
            key=question_key,
            label_visibility="collapsed"
        )
        # Never save the placeholder.
        if selected_answer != "Select an answer":
            answers[
                question["question"]
            ] = selected_answer
        else:
            answers.pop(
                question["question"],
                None
            )
        st.divider()
    # Save answers.
    st.session_state[
        "assessment_answers"
    ] = answers
    # --------------------------------------------------------
    # UNANSWERED COUNT
    # --------------------------------------------------------
    unanswered = (
        TOTAL_QUESTIONS -
        len(answers)
    )
    if unanswered > 0:

        st.warning(
            f"{unanswered} question(s) are unanswered."
        )
    # --------------------------------------------------------
    # SUBMIT BUTTON
    # --------------------------------------------------------
    if st.button(
        "✅ Submit Assessment",
        type="primary",
        use_container_width=True
    ):
        submit_assessment(
            auto_submitted=False
        )

        return
    # --------------------------------------------------------
    # TIME EXPIRED
    # --------------------------------------------------------
    if remaining <= 0:
        submit_assessment(
            auto_submitted=True
        )
        return
    # --------------------------------------------------------
    # TIMER REFRESH
    # --------------------------------------------------------
    try:
        from streamlit_autorefresh import (
            st_autorefresh
        )
        st_autorefresh(
            interval=1000,

            key=(
                "assessment_timer_"
                f"{st.session_state['assessment_attempt']}"
            )
        )
    except ImportError:

        st.error(
            "The timer refresh package is not installed."
        )
        st.code(
            "pip install streamlit-autorefresh"
        )
import json
import random
from pathlib import Path
from typing import List, Optional

from eeg_learning.data.models import TestQuestion


class QuestionBank:
    """Manages a bank of test questions"""

    def __init__(self, questions_file: Path):
        """Initialize question bank from JSON file"""
        self.questions_file = questions_file
        self.questions: List[TestQuestion] = []
        self._load_questions()

    def _load_questions(self):
        """Load questions from JSON file"""
        if not self.questions_file.exists():
            self.questions = self._create_default_questions()
            self._save_questions()
            return

        with open(self.questions_file, "r") as f:
            data = json.load(f)

        for q_data in data:
            question = TestQuestion(
                id=q_data.get("id"),
                content=q_data["content"],
                options=q_data["options"],
                correct_answer=q_data["correct_answer"],
                difficulty=q_data["difficulty"],
                subject=q_data["subject"],
                topic=q_data.get("topic", ""),
            )
            self.questions.append(question)

    def _save_questions(self):
        """Save questions to JSON file"""
        self.questions_file.parent.mkdir(parents=True, exist_ok=True)

        data = []
        for q in self.questions:
            data.append(
                {
                    "id": q.id,
                    "content": q.content,
                    "options": q.options,
                    "correct_answer": q.correct_answer,
                    "difficulty": q.difficulty,
                    "subject": q.subject,
                    "topic": q.topic,
                }
            )

        with open(self.questions_file, "w") as f:
            json.dump(data, f, indent=2)

    def _create_default_questions(self) -> List[TestQuestion]:
        """Create default sample questions"""
        questions = []

        math_questions = [
            {
                "content": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"],
                "correct_answer": "4",
                "difficulty": 0.1,
                "topic": "Basic Addition",
            },
            {
                "content": "What is 15 × 3?",
                "options": ["35", "40", "45", "50"],
                "correct_answer": "45",
                "difficulty": 0.3,
                "topic": "Multiplication",
            },
            {
                "content": "Solve for x: 2x + 5 = 15",
                "options": ["5", "10", "7.5", "2.5"],
                "correct_answer": "5",
                "difficulty": 0.5,
                "topic": "Linear Equations",
            },
            {
                "content": "What is the derivative of x²?",
                "options": ["x", "2x", "x³", "2x²"],
                "correct_answer": "2x",
                "difficulty": 0.7,
                "topic": "Calculus",
            },
            {
                "content": "Find the integral of 2x dx",
                "options": ["x²", "x² + C", "2x²", "2x² + C"],
                "correct_answer": "x² + C",
                "difficulty": 0.8,
                "topic": "Calculus",
            },
            {
                "content": "What is 25% of 80?",
                "options": ["15", "20", "25", "30"],
                "correct_answer": "20",
                "difficulty": 0.2,
                "topic": "Percentages",
            },
            {
                "content": "Solve: √144",
                "options": ["10", "11", "12", "13"],
                "correct_answer": "12",
                "difficulty": 0.25,
                "topic": "Square Roots",
            },
            {
                "content": "What is the value of π (pi) rounded to 2 decimal places?",
                "options": ["3.12", "3.14", "3.16", "3.18"],
                "correct_answer": "3.14",
                "difficulty": 0.15,
                "topic": "Constants",
            },
            {
                "content": "Factor: x² - 9",
                "options": ["(x-3)(x-3)", "(x+3)(x+3)", "(x-3)(x+3)", "(x+9)(x-1)"],
                "correct_answer": "(x-3)(x+3)",
                "difficulty": 0.6,
                "topic": "Factoring",
            },
            {
                "content": "Solve the quadratic equation: x² - 5x + 6 = 0",
                "options": ["x = 1, 6", "x = 2, 3", "x = -2, -3", "x = 0, 5"],
                "correct_answer": "x = 2, 3",
                "difficulty": 0.65,
                "topic": "Quadratic Equations",
            },
        ]

        for idx, q_data in enumerate(math_questions):
            question = TestQuestion(
                id=f"q_math_{idx}",
                content=q_data["content"],
                options=q_data["options"],
                correct_answer=q_data["correct_answer"],
                difficulty=q_data["difficulty"],
                subject="math",
                topic=q_data["topic"],
            )
            questions.append(question)

        return questions

    def get_questions_by_difficulty(
        self,
        min_difficulty: float,
        max_difficulty: float,
        subject: Optional[str] = None,
    ) -> List[TestQuestion]:
        """Get questions within a difficulty range"""
        filtered = [
            q
            for q in self.questions
            if min_difficulty <= q.difficulty <= max_difficulty
        ]

        if subject:
            filtered = [q for q in filtered if q.subject == subject]

        return filtered

    def get_questions_by_subject(self, subject: str) -> List[TestQuestion]:
        """Get all questions for a subject"""
        return [q for q in self.questions if q.subject == subject]

    def get_random_question(
        self,
        difficulty: Optional[float] = None,
        subject: Optional[str] = None,
        tolerance: float = 0.2,
    ) -> Optional[TestQuestion]:
        """Get a random question, optionally filtered by difficulty and subject"""
        if difficulty is not None:
            candidates = self.get_questions_by_difficulty(
                max(0.0, difficulty - tolerance),
                min(1.0, difficulty + tolerance),
                subject,
            )
        elif subject is not None:
            candidates = self.get_questions_by_subject(subject)
        else:
            candidates = self.questions

        if not candidates:
            return None

        return random.choice(candidates)

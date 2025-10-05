from datetime import datetime
from typing import List, Optional

from eeg_learning.core.cognitive_state import CognitiveState
from eeg_learning.data.models import Student, TestQuestion, TestSession
from eeg_learning.testing.question_bank import QuestionBank


class AdaptiveTest:
    """Manages adaptive testing with dynamic difficulty adjustment"""

    def __init__(
        self,
        student: Student,
        question_bank: QuestionBank,
        initial_difficulty: float = 0.5,
    ):
        """Initialize adaptive test"""
        self.student = student
        self.question_bank = question_bank
        self.current_difficulty = initial_difficulty
        self.session = TestSession(
            id=f"session_{datetime.now().timestamp()}",
            student_id=student.id,
            start_time=datetime.now(),
        )
        self.current_question: Optional[TestQuestion] = None
        self.correct_answers = 0
        self.total_answers = 0

    async def get_next_question(
        self, cognitive_state: CognitiveState, subject: str = "math"
    ) -> Optional[TestQuestion]:
        """Get next question based on cognitive state and performance"""
        difficulty_adjustment = self._calculate_difficulty_adjustment(cognitive_state)
        self.current_difficulty = max(
            0.0, min(1.0, self.current_difficulty + difficulty_adjustment)
        )

        question = self.question_bank.get_random_question(
            difficulty=self.current_difficulty, subject=subject, tolerance=0.2
        )

        if question:
            self.current_question = question
            self.session.questions_asked.append(question.id)

        return question

    def _calculate_difficulty_adjustment(
        self, cognitive_state: CognitiveState
    ) -> float:
        """Calculate how much to adjust difficulty based on cognitive state"""
        if self.total_answers == 0:
            return 0.0

        performance_factor = (self.correct_answers / self.total_answers) - 0.5

        engagement_factor = (cognitive_state.engagement - 0.5) * 0.3
        load_factor = (0.5 - cognitive_state.cognitive_load) * 0.2
        fatigue_factor = -cognitive_state.fatigue * 0.1

        total_adjustment = (
            performance_factor * 0.4 + engagement_factor + load_factor + fatigue_factor
        )

        return total_adjustment * 0.1

    def submit_answer(self, answer: str) -> bool:
        """Submit an answer and return if it was correct"""
        if not self.current_question:
            return False

        is_correct = answer == self.current_question.correct_answer

        self.total_answers += 1
        if is_correct:
            self.correct_answers += 1

        cognitive_state_dict = {
            "timestamp": datetime.now().isoformat(),
            "correct": is_correct,
            "difficulty": self.current_difficulty,
        }
        self.session.cognitive_states.append(cognitive_state_dict)

        return is_correct

    async def end_session(self) -> TestSession:
        """End the test session and return results"""
        self.session.end_time = datetime.now()

        if self.total_answers > 0:
            self.session.final_score = self.correct_answers / self.total_answers
        else:
            self.session.final_score = 0.0

        return self.session

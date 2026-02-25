from typing import Optional, List, Dict
import asyncio
import logging
from datetime import datetime
from enum import Enum

from ..core.cognitive_state import CognitiveState
from ..data.models import TestQuestion, TestSession, Student
from .question_bank import QuestionBank

logger = logging.getLogger(__name__)


class AssessmentPhase(Enum):
    """Two-layer architecture per feasibility Section 8.

    Formative: physiological data informs scaffolding and pacing decisions.
    Summative: item selection reverts to standard maximum-information algorithms
    to preserve score comparability.
    """
    FORMATIVE = "formative"
    SUMMATIVE = "summative"


class AdaptiveTest:
    """Manages adaptive testing with evidence-based difficulty adjustment.

    Key updates per feasibility assessment:
    - Two-layer architecture: formative (physiology-informed) vs summative (standard CAT)
    - 85% rule target (Wilson et al. 2019, Nature Communications):
      optimal training error rate ~15.87%, students should succeed ~85% of the time
    - State impairment detection: distinguish knowledge gaps from anxiety/fatigue
    - Desirable difficulty preservation: avoid over-accommodation (Bjork 1994-2020)
    - Confidence-gated adaptation: only adjust when classifier confidence > threshold
    """

    # Optimal success rate target (Wilson et al. 2019, Nature Communications)
    # For stochastic gradient-descent-based learning, optimal error rate ~15.87%
    TARGET_SUCCESS_RATE = 0.85

    # Desirable difficulty bounds (Bjork): don't make too easy or too hard
    MIN_DIFFICULTY = 0.1
    MAX_DIFFICULTY = 0.9

    # Confidence threshold for physiological adaptation
    CONFIDENCE_THRESHOLD = 0.7

    def __init__(
        self,
        student: Student,
        question_bank: QuestionBank,
        initial_difficulty: float = 0.5,
        session_id: Optional[str] = None,
        phase: AssessmentPhase = AssessmentPhase.FORMATIVE,
    ):
        self.student = student
        self.question_bank = question_bank
        self.current_difficulty = initial_difficulty
        self.phase = phase
        self.session = TestSession(
            id=session_id,
            student_id=student.id,
            start_time=datetime.now(),
            questions_asked=[],
            cognitive_states=[]
        )
        self.current_question: Optional[TestQuestion] = None
        self.consecutive_correct = 0
        self.consecutive_incorrect = 0
        self.total_correct = 0
        self.total_answered = 0
        self._state_impairment_events: List[Dict] = []

    async def get_next_question(
        self,
        cognitive_state: CognitiveState,
        subject: str
    ) -> Optional[TestQuestion]:
        """Get the next question based on current cognitive state and performance."""
        self.session.cognitive_states.append(cognitive_state.to_dict())

        # Route to appropriate adjustment strategy based on assessment phase
        if self.phase == AssessmentPhase.FORMATIVE:
            self._adjust_difficulty_formative(cognitive_state)
        else:
            self._adjust_difficulty_summative(cognitive_state)

        question = self.question_bank.get_question(
            subject=subject,
            difficulty=self.current_difficulty,
            tolerance=0.1
        )

        if question:
            self.current_question = question
            self.session.questions_asked.append(question.id)

        return question

    def submit_answer(self, answer: str) -> bool:
        """Submit an answer for the current question."""
        if not self.current_question:
            raise RuntimeError("No active question")

        is_correct = answer == self.current_question.correct_answer

        self.total_answered += 1
        if is_correct:
            self.consecutive_correct += 1
            self.consecutive_incorrect = 0
            self.total_correct += 1
        else:
            self.consecutive_incorrect += 1
            self.consecutive_correct = 0

        return is_correct

    def _adjust_difficulty_formative(self, cognitive_state: CognitiveState) -> None:
        """Formative phase: physiological data informs scaffolding and pacing.

        This is the physiologically-informed layer. It uses cognitive state to:
        1. Detect state impairment (anxiety, fatigue, overload) and provide accommodation
        2. Target ~85% success rate for optimal learning
        3. Preserve desirable difficulty (Bjork) — don't over-accommodate

        Feasibility Section 8: the expertise reversal effect means support beneficial
        for novices becomes detrimental for experts, so adaptation must consider ability.
        """
        # Only use physiological adjustment if confidence meets threshold
        if cognitive_state.is_high_confidence(self.CONFIDENCE_THRESHOLD):
            # State impairment: provide temporary accommodation
            if cognitive_state.is_state_impaired():
                self._state_impairment_events.append({
                    'timestamp': datetime.now().isoformat(),
                    'test_anxiety': cognitive_state.test_anxiety,
                    'fatigue': cognitive_state.fatigue,
                    'cognitive_overload': cognitive_state.cognitive_overload,
                })
                # Moderate reduction — don't eliminate all challenge (desirable difficulty)
                cognitive_adjustment = -0.15
                logger.info(
                    "State impairment detected (anxiety=%.2f, fatigue=%.2f, "
                    "overload=%.2f) — reducing difficulty by 0.15",
                    cognitive_state.test_anxiety,
                    cognitive_state.fatigue,
                    cognitive_state.cognitive_overload,
                )
            else:
                # Normal physiological adjustment targeting optimal cognitive load
                load_adjustment = (0.7 - cognitive_state.cognitive_load) * 0.2
                engagement_adjustment = (cognitive_state.engagement - 0.5) * 0.1
                cognitive_adjustment = load_adjustment + engagement_adjustment
        else:
            # Low confidence: fall back to behavioral-only adjustment
            cognitive_adjustment = 0.0

        # Performance-based adjustment targeting 85% success rate
        performance_adjustment = self._compute_performance_adjustment()

        # Combine adjustments
        total_adjustment = cognitive_adjustment + performance_adjustment

        # Apply with desirable difficulty bounds
        self.current_difficulty = max(
            self.MIN_DIFFICULTY,
            min(self.MAX_DIFFICULTY,
                self.current_difficulty + total_adjustment)
        )

    def _adjust_difficulty_summative(self, cognitive_state: CognitiveState) -> None:
        """Summative phase: standard behavioral CAT, no physiological item selection.

        Feasibility Section 8: physiologically-driven item selection that deviates
        from maximum Fisher information will increase measurement error, potentially
        bias estimates, and require more items to achieve equivalent precision.

        In summative mode, physiology is logged but NOT used for item selection.
        This preserves score comparability on the IRT latent scale.
        """
        # Pure performance-based adjustment (standard CAT behavior)
        performance_adjustment = self._compute_performance_adjustment()

        self.current_difficulty = max(
            self.MIN_DIFFICULTY,
            min(self.MAX_DIFFICULTY,
                self.current_difficulty + performance_adjustment)
        )

    def _compute_performance_adjustment(self) -> float:
        """Compute adjustment from behavioral performance data.

        Targets ~85% success rate (Wilson et al. 2019).
        Greving (2020) found adaptive testing more beneficial at longer retention
        intervals. Minear et al. (2018) found ability moderates optimal difficulty.
        """
        adjustment = 0.0

        # Track running success rate and adjust toward 85% target
        if self.total_answered >= 3:
            success_rate = self.total_correct / self.total_answered
            rate_deviation = success_rate - self.TARGET_SUCCESS_RATE
            # Proportional adjustment: too easy -> increase, too hard -> decrease
            adjustment += rate_deviation * 0.15

        # Streak-based acceleration (faster response to consistent patterns)
        if self.consecutive_correct >= 3:
            adjustment += 0.1
        elif self.consecutive_incorrect >= 2:
            adjustment -= 0.1

        return adjustment

    @property
    def current_success_rate(self) -> float:
        """Current running success rate."""
        if self.total_answered == 0:
            return 0.0
        return self.total_correct / self.total_answered

    @property
    def state_impairment_count(self) -> int:
        """Number of state impairment events detected during session."""
        return len(self._state_impairment_events)

    async def end_session(self) -> TestSession:
        """End the test session and return results."""
        self.session.end_time = datetime.now()
        return self.session

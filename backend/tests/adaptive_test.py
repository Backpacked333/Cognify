from typing import Optional, List, Dict
import asyncio
import logging
from datetime import datetime

from ..core.cognitive_state import CognitiveState
from ..data.models import TestQuestion, TestSession, Student
from .question_bank import QuestionBank

logger = logging.getLogger(__name__)

class AdaptiveTest:
    """
    Manages adaptive testing based on cognitive state and performance
    """
    
    def __init__(
        self,
        student: Student,
        question_bank: QuestionBank,
        initial_difficulty: float = 0.5,
        session_id: Optional[str] = None
    ):
        self.student = student
        self.question_bank = question_bank
        self.current_difficulty = initial_difficulty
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
        
    async def get_next_question(
        self,
        cognitive_state: CognitiveState,
        subject: str
    ) -> Optional[TestQuestion]:
        """
        Get the next question based on current cognitive state and performance
        
        Args:
            cognitive_state: Current cognitive state
            subject: Subject area for the question
            
        Returns:
            Next question to ask
        """
        # Record cognitive state
        self.session.cognitive_states.append(cognitive_state.to_dict())
        
        # Adjust difficulty based on cognitive state and performance
        self._adjust_difficulty(cognitive_state)
        
        # Get question at current difficulty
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
        """
        Submit an answer for the current question
        
        Returns:
            True if answer is correct, False otherwise
        """
        if not self.current_question:
            raise RuntimeError("No active question")
            
        is_correct = answer == self.current_question.correct_answer
        
        if is_correct:
            self.consecutive_correct += 1
            self.consecutive_incorrect = 0
        else:
            self.consecutive_incorrect += 1
            self.consecutive_correct = 0
            
        return is_correct
    
    def _adjust_difficulty(self, cognitive_state: CognitiveState) -> None:
        """Adjust difficulty based on cognitive state and performance"""
        # Base adjustment on cognitive load and engagement
        cognitive_adjustment = (
            (0.7 - cognitive_state.cognitive_load) * 0.3 +  # Aim for 0.7 load
            (cognitive_state.engagement - 0.5) * 0.2        # Reward engagement
        )
        
        # Performance adjustment
        performance_adjustment = 0.0
        if self.consecutive_correct >= 2:
            performance_adjustment = 0.1
        elif self.consecutive_incorrect >= 2:
            performance_adjustment = -0.1
            
        # Combine adjustments
        total_adjustment = cognitive_adjustment + performance_adjustment
        
        # Update difficulty with bounds
        self.current_difficulty = max(0.1, min(0.9,
            self.current_difficulty + total_adjustment
        ))
        
    async def end_session(self) -> TestSession:
        """End the test session and return results"""
        self.session.end_time = datetime.now()
        return self.session 
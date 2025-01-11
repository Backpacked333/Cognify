from typing import List, Dict, Optional
import random
from ..data.models import TestQuestion
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class QuestionBank:
    """Manages the pool of available test questions"""
    
    def __init__(self, questions_path: Optional[Path] = None):
        self.questions: Dict[str, TestQuestion] = {}
        self.questions_by_subject: Dict[str, Dict[float, List[TestQuestion]]] = {}
        
        if questions_path:
            self.load_questions(questions_path)
    
    def load_questions(self, path: Path) -> None:
        """Load questions from a JSON file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
                
            for q_data in questions_data:
                question = TestQuestion(
                    id=q_data.get('id'),
                    content=q_data['content'],
                    difficulty=float(q_data['difficulty']),
                    subject=q_data['subject'],
                    topic=q_data['topic'],
                    correct_answer=q_data['correct_answer'],
                    options=q_data['options']
                )
                self.add_question(question)
                
        except Exception as e:
            logger.error(f"Error loading questions: {e}")
            raise
    
    def add_question(self, question: TestQuestion) -> None:
        """Add a question to the bank"""
        self.questions[question.id] = question
        
        # Organize by subject and difficulty
        if question.subject not in self.questions_by_subject:
            self.questions_by_subject[question.subject] = {}
            
        difficulty = round(question.difficulty, 1)  # Round to nearest 0.1
        if difficulty not in self.questions_by_subject[question.subject]:
            self.questions_by_subject[question.subject][difficulty] = []
            
        self.questions_by_subject[question.subject][difficulty].append(question)
    
    def get_question(
        self,
        subject: str,
        difficulty: float,
        tolerance: float = 0.1
    ) -> Optional[TestQuestion]:
        """
        Get a question of specified difficulty with tolerance
        
        Args:
            subject: Subject area
            difficulty: Target difficulty (0-1)
            tolerance: Acceptable difficulty range (+/-)
            
        Returns:
            A question matching the criteria or None if not found
        """
        if subject not in self.questions_by_subject:
            return None
            
        # Find questions within difficulty range
        suitable_questions = []
        target = round(difficulty, 1)
        
        for diff, questions in self.questions_by_subject[subject].items():
            if abs(diff - target) <= tolerance:
                suitable_questions.extend(questions)
                
        return random.choice(suitable_questions) if suitable_questions else None 
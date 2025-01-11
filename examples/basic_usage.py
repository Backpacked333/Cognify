import asyncio
import logging
from pathlib import Path
from datetime import datetime

from eeg_learning.device.device_manager import DeviceManager
from eeg_learning.core.eeg_processor import EEGProcessor
from eeg_learning.testing.adaptive_test import AdaptiveTest
from eeg_learning.testing.question_bank import QuestionBank
from eeg_learning.data.models import Student
from eeg_learning.utils.logging_config import setup_logging

async def main():
    # Setup logging
    setup_logging(Path("logs"), level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize components
        device_manager = DeviceManager()
        eeg_processor = EEGProcessor()
        question_bank = QuestionBank(Path("data/questions.json"))
        
        # Create test student
        student = Student(
            id=None,  # Will be auto-generated
            name="Test Student",
            age=15,
            grade_level=10
        )
        
        # Connect to EEG device (using mock device for example)
        device = await device_manager.connect_device("mock")
        logger.info("Connected to EEG device")
        
        # Initialize adaptive test
        adaptive_test = AdaptiveTest(
            student=student,
            question_bank=question_bank,
            initial_difficulty=0.5
        )
        
        # Process EEG readings and adapt test
        async for reading in device.stream():
            # Process EEG reading
            cognitive_state = await eeg_processor.process_reading(reading)
            
            # Get next question based on cognitive state
            question = await adaptive_test.get_next_question(
                cognitive_state=cognitive_state,
                subject="math"
            )
            
            if question:
                logger.info(
                    f"Question (difficulty={question.difficulty:.2f}): "
                    f"{question.content}"
                )
                logger.info(
                    f"Cognitive State: {cognitive_state.to_dict()}"
                )
                
                # Simulate answer (random for example)
                import random
                answer = random.choice(question.options)
                is_correct = adaptive_test.submit_answer(answer)
                
                logger.info(
                    f"Answer: {answer} "
                    f"({'Correct' if is_correct else 'Incorrect'})"
                )
            
            # Stop after 10 questions
            if len(adaptive_test.session.questions_asked) >= 10:
                break
                
        # End session
        session = await adaptive_test.end_session()
        logger.info(f"Test session completed: {session}")
        
    except Exception as e:
        logger.error(f"Error during test session: {e}", exc_info=True)
    finally:
        await device_manager.disconnect_device()

if __name__ == "__main__":
    asyncio.run(main()) 
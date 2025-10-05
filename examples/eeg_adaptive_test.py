import asyncio
import logging
from pathlib import Path
from datetime import datetime
import random
import time
import math

from eeg_learning.device.device_manager import DeviceManager
from eeg_learning.core.eeg_processor import EEGProcessor
from eeg_learning.testing.adaptive_test import AdaptiveTest
from eeg_learning.testing.question_bank import QuestionBank
from eeg_learning.data.models import Student, EEGReading
from eeg_learning.utils.logging_config import setup_logging

def emulate_eeg_data() -> dict:
    """
    Simulate EEG data by generating random values for channels such as 'Fz', 'Cz', and 'Pz'.
    This is a replacement for actual EEG device readings.
    """
    return {
        'Fz': math.sin(time.time() / 10) + random.gauss(0, 0.1), 
        'Cz': math.cos(time.time() / 10) + random.gauss(0, 0.1),
        'Pz': math.sin(time.time() / 15) + random.gauss(0, 0.1),
    }

async def main():
    # Setup logging
    setup_logging(Path("logs"), level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Initialize components
    device_manager = DeviceManager()
    eeg_processor = EEGProcessor()
    question_bank = QuestionBank(Path("data/questions.json"))
    
    # Create multiple students for testing
    students = [
        Student(id=None, name=f"Student {i}", age=15, grade_level=10)
        for i in range(1, 6)  # Create 5 students for example
    ]
    
    # Connect to EEG device (using mock device for example)
    try:
        device = await device_manager.connect_device("mock")
        logger.info("Connected to EEG device")

        # Initialize adaptive tests for each student
        adaptive_tests = {
            student.id: AdaptiveTest(
                student=student,
                question_bank=question_bank,
                initial_difficulty=0.5
            ) for student in students
        }

        # Start test sessions for all students
        start_time = time.time()
        question_count = 0
        question_limit = 50  # Example of stopping after 50 questions total

        async for reading in device.stream():
            # Process EEG reading for all students
            for student in students:
                cognitive_state = await eeg_processor.process_reading(reading)

                # Get next question for the student based on cognitive state
                adaptive_test = adaptive_tests[student.id]
                question = await adaptive_test.get_next_question(
                    cognitive_state=cognitive_state,
                    subject="math"
                )

                if question:
                    logger.info(f"Student {student.name} (difficulty={question.difficulty:.2f}): {question.content}")
                    logger.info(f"Cognitive State: {cognitive_state.to_dict()}")

                    # Simulate answer (random for example)
                    answer = random.choice(question.options)
                    is_correct = adaptive_test.submit_answer(answer)

                    logger.info(f"Answer: {answer} ({'Correct' if is_correct else 'Incorrect'})")
                    question_count += 1

                    # Adjust difficulty dynamically (could be based on various factors)
                    difficulty_adjustment = eeg_processor.get_difficulty_adjustment()
                    logger.info(f"Difficulty adjustment based on cognitive state: {difficulty_adjustment:.2f}")

                # Stop when question limit is reached
                if question_count >= question_limit:
                    break

            if question_count >= question_limit:
                break

            # Simulate processing time (with emulation)
            await asyncio.sleep(0.1)

            # Emulate EEG data if not using a real device
            if not device.connected:
                reading_data = emulate_eeg_data()
                reading = EEGReading(
                    timestamp=datetime.now(),
                    channels=reading_data
                )
                # Call the EEG processor with the emulated data
                await eeg_processor.process_reading(reading)

        # End session and analyze results
        for student in students:
            adaptive_test = adaptive_tests[student.id]
            session = await adaptive_test.end_session()
            logger.info(f"Test session completed for {student.name}: {session}")

        total_duration = time.time() - start_time
        logger.info(f"Test completed for all students in {total_duration:.2f} seconds")

    except Exception as e:
        logger.error(f"Error during test session: {e}", exc_info=True)

    finally:
        await device_manager.disconnect_device()

if __name__ == "__main__":
    asyncio.run(main())

from datetime import datetime
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from eeg_learning.api.dependencies import get_current_user, get_eeg_processor
from eeg_learning.core.cognitive_state import CognitiveState
from eeg_learning.core.eeg_processor import EEGProcessor
from eeg_learning.data.models import EEGReading

router = APIRouter(tags=["sessions"])


class SessionStart(BaseModel):
    student_id: str
    test_type: str = "adaptive"
    subject: str = "math"


class SessionResponse(BaseModel):
    session_id: str
    student_id: str
    start_time: datetime
    status: str


class EEGReadingInput(BaseModel):
    channels: Dict[str, float]
    quality: Optional[float] = 0.95


class CognitiveStateResponse(BaseModel):
    attention: float
    engagement: float
    cognitive_load: float
    fatigue: float
    timestamp: datetime


active_sessions: Dict[str, dict] = {}


@router.post("/start", response_model=SessionResponse)
async def start_session(
    session_data: SessionStart, current_user: dict = Depends(get_current_user)
):
    """Start a new test session"""
    session_id = f"session_{datetime.now().timestamp()}"

    session = {
        "session_id": session_id,
        "student_id": session_data.student_id,
        "start_time": datetime.now(),
        "status": "active",
        "test_type": session_data.test_type,
        "subject": session_data.subject,
    }

    active_sessions[session_id] = session

    return SessionResponse(**session)


@router.post("/{session_id}/end")
async def end_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """End a test session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = active_sessions[session_id]
    session["end_time"] = datetime.now()
    session["status"] = "completed"

    return session


@router.post("/reading")
async def process_eeg_reading(
    reading_input: EEGReadingInput,
    eeg_processor: EEGProcessor = Depends(get_eeg_processor),
    current_user: dict = Depends(get_current_user),
):
    """Process a new EEG reading"""
    import uuid

    reading = EEGReading(
        id=str(uuid.uuid4()),
        timestamp=datetime.now(),
        channels=reading_input.channels,
        quality=reading_input.quality,
    )

    cognitive_state = await eeg_processor.process_reading(reading)

    return CognitiveStateResponse(
        attention=cognitive_state.attention,
        engagement=cognitive_state.engagement,
        cognitive_load=cognitive_state.cognitive_load,
        fatigue=cognitive_state.fatigue,
        timestamp=datetime.now(),
    )


@router.get("/{session_id}")
async def get_session(session_id: str, current_user: dict = Depends(get_current_user)):
    """Get session details"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    return active_sessions[session_id]


@router.get("/{session_id}/cognitive-state")
async def get_cognitive_state(
    session_id: str,
    eeg_processor: EEGProcessor = Depends(get_eeg_processor),
    current_user: dict = Depends(get_current_user),
):
    """Get current cognitive state for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    if not eeg_processor.cognitive_state:
        raise HTTPException(status_code=400, detail="No cognitive state available yet")

    return CognitiveStateResponse(
        attention=eeg_processor.cognitive_state.attention,
        engagement=eeg_processor.cognitive_state.engagement,
        cognitive_load=eeg_processor.cognitive_state.cognitive_load,
        fatigue=eeg_processor.cognitive_state.fatigue,
        timestamp=datetime.now(),
    )


class QuestionResponse(BaseModel):
    id: str
    question: str
    options: List[str]
    difficulty: float


class AnswerSubmit(BaseModel):
    question_id: str
    answer: str


@router.get("/recent")
async def get_recent_sessions(current_user: dict = Depends(get_current_user)):
    """Get recent test sessions"""
    recent = sorted(
        active_sessions.values(),
        key=lambda x: x.get("start_time", datetime.min),
        reverse=True,
    )[:10]
    return recent


@router.get("/{session_id}/next-question", response_model=QuestionResponse)
async def get_next_question(
    session_id: str,
    eeg_processor: EEGProcessor = Depends(get_eeg_processor),
    current_user: dict = Depends(get_current_user),
):
    """Get next adaptive question based on cognitive state"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = active_sessions[session_id]

    difficulty = 0.5
    if eeg_processor.cognitive_state:
        adjustment = eeg_processor.get_difficulty_adjustment()
        difficulty = max(0.0, min(1.0, difficulty + adjustment))

    question = {
        "id": f"q_{len(session.get('questions_asked', []))+1}",
        "question": f"Sample math question at difficulty {difficulty:.2f}",
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "difficulty": difficulty,
    }

    if "questions_asked" not in session:
        session["questions_asked"] = []
    session["questions_asked"].append(question["id"])

    return QuestionResponse(**question)


@router.post("/{session_id}/answer")
async def submit_answer(
    session_id: str,
    answer_data: AnswerSubmit,
    current_user: dict = Depends(get_current_user),
):
    """Submit answer to a question"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = active_sessions[session_id]

    if "answers" not in session:
        session["answers"] = {}

    session["answers"][answer_data.question_id] = answer_data.answer

    is_correct = answer_data.answer == "Option A"

    return {
        "correct": is_correct,
        "feedback": "Correct!" if is_correct else "Incorrect, try again.",
    }

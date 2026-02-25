from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from datetime import datetime


class StudentCreate(BaseModel):
    name: str
    age: int
    grade_level: int

    class Config:
        schema_extra = {
            "example": {
                "name": "John Doe",
                "age": 12,
                "grade_level": 7
            }
        }


class DeviceStatus(BaseModel):
    connected: bool
    device_info: Optional[Dict[str, str]] = None
    signal_quality: Optional[Dict[str, float]] = None
    sensor_tier: Optional[str] = None


class CognitiveStateResponse(BaseModel):
    timestamp: datetime
    cognitive_state: Dict[str, float]
    difficulty_adjustment: float
    sensor_tier: str = "behavioral_only"
    confidence: float = 0.0
    state_impaired: bool = False


class TestSessionResponse(BaseModel):
    id: str
    student_id: str
    start_time: datetime
    end_time: Optional[datetime]
    questions_asked: List[str]
    cognitive_states: List[Dict[str, float]]
    final_score: Optional[float]
    assessment_phase: str = "formative"
    state_impairment_events: int = 0

    class Config:
        orm_mode = True

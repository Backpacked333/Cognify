import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class BrainwaveType(Enum):
    """Different types of brainwaves and their frequency ranges"""

    DELTA = (0.5, 4)  # Deep sleep
    THETA = (4, 8)  # Drowsiness/meditation
    ALPHA = (8, 13)  # Relaxed awareness
    BETA = (13, 30)  # Active thinking
    GAMMA = (30, 100)  # High-level cognitive processing

    @property
    def freq_range(self):
        return self.value


@dataclass
class EEGReading:
    """Single EEG reading with timestamp and channel data"""

    id: str
    timestamp: datetime
    channels: Dict[str, float]
    quality: Optional[float] = None

    def __post_init__(self):
        if not hasattr(self, "id") or not self.id:
            self.id = str(uuid.uuid4())
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)


@dataclass
class Student:
    """Student information and learning profile"""

    id: str
    name: str
    age: int
    grade_level: int
    baseline_metrics: Optional[Dict[str, float]] = None

    def __post_init__(self):
        if not hasattr(self, "id") or not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class TestQuestion:
    """Represents a test question with difficulty level"""

    id: str
    content: str
    difficulty: float  # 0.0 to 1.0
    subject: str
    topic: str
    correct_answer: str
    options: List[str]

    def __post_init__(self):
        if not hasattr(self, "id") or not self.id:
            self.id = str(uuid.uuid4())


@dataclass
class TestSession:
    """Records a student's test session with EEG data"""

    id: str
    student_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    questions_asked: List[str] = field(default_factory=list)
    cognitive_states: List[Dict[str, float]] = field(default_factory=list)
    final_score: Optional[float] = None

    def __post_init__(self):
        if not hasattr(self, "id") or not self.id:
            self.id = str(uuid.uuid4())
        if self.questions_asked is None:
            self.questions_asked = []
        if self.cognitive_states is None:
            self.cognitive_states = []

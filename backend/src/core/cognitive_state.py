from dataclasses import dataclass
from typing import Dict

@dataclass
class CognitiveState:
    """Represents the current cognitive state of the student"""
    attention: float = 0.0
    engagement: float = 0.0
    cognitive_load: float = 0.0
    fatigue: float = 0.0
    
    def to_dict(self) -> Dict[str, float]:
        return {
            'attention': self.attention,
            'engagement': self.engagement,
            'cognitive_load': self.cognitive_load,
            'fatigue': self.fatigue
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, float]) -> 'CognitiveState':
        return cls(**data) 
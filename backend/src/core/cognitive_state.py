from dataclasses import dataclass, field
from typing import Dict, Optional
from enum import Enum


class SensorTier(Enum):
    """Graceful degradation tiers for sensor availability.

    Based on feasibility assessment Section 12: system must degrade gracefully
    through defined tiers from full multimodal down to pure behavioral fallback.
    """
    FULL_MULTIMODAL = "full_multimodal"      # EEG + wrist sensors
    EEG_ONLY = "eeg_only"                     # EEG without peripheral sensors
    WRIST_ONLY = "wrist_only"                 # Wrist sensors without EEG
    INTERMITTENT = "intermittent"             # Sparse data with temporal decay
    BEHAVIORAL_FALLBACK = "behavioral_only"   # Pure behavioral CAT fallback


@dataclass
class PhysiologicalState:
    """Peripheral physiological signals from wrist-worn sensors.

    RMSSD is the only HRV metric reliably extractable from ultra-short windows
    (r = 0.93+ in 30-second windows per Munoz et al., N = 3,387).
    LF/HF ratio requires 300 seconds and is excluded by design.
    """
    heart_rate: float = 0.0
    rmssd: float = 0.0                 # Primary HRV metric (30-120s windows)
    skin_conductance_level: float = 0.0  # Tonic EDA
    scr_frequency: float = 0.0          # Non-specific SCR rate (phasic EDA)
    skin_temperature: float = 0.0
    motion_magnitude: float = 0.0        # Accelerometer for artifact gating
    signal_quality: float = 0.0          # 0-1, used for quality-weighted fusion

    def to_dict(self) -> Dict[str, float]:
        return {
            'heart_rate': self.heart_rate,
            'rmssd': self.rmssd,
            'skin_conductance_level': self.skin_conductance_level,
            'scr_frequency': self.scr_frequency,
            'skin_temperature': self.skin_temperature,
            'motion_magnitude': self.motion_magnitude,
            'signal_quality': self.signal_quality,
        }


@dataclass
class CognitiveState:
    """Represents the current cognitive state of the student.

    Updated to align with feasibility assessment evidence:
    - Frontal theta is primary workload biomarker (g = 0.68, Chikhi et al. 2022)
    - Test anxiety and math anxiety have distinct, detectable neural signatures
    - Flow state requires multimodal detection (U-shaped HRV relationship)
    - Confidence scores gate downstream adaptation decisions
    """
    # Core metrics (existing, recalibrated)
    attention: float = 0.0
    engagement: float = 0.0
    cognitive_load: float = 0.0       # Primary: frontal theta power
    fatigue: float = 0.0              # Progressive frontal theta accumulation

    # State-based metrics (new, from feasibility Sections 1 and 5)
    test_anxiety: float = 0.0         # Pre-task beta sync + low HRV + high EDA
    math_anxiety: float = 0.0         # Domain-specific N200 + high-beta (24-31 Hz)
    flow_state: float = 0.0           # Multimodal: U-shaped HRV + high EDA + alpha/theta
    cognitive_overload: float = 0.0   # Acute frontal theta spike (item-specific)

    # Classification reliability
    confidence: float = 0.0           # Ensemble classifier agreement (0-1)
    sensor_tier: str = SensorTier.BEHAVIORAL_FALLBACK.value

    # Peripheral physiology summary
    arousal: float = 0.0              # Composite sympathetic activation (EDA + HR)
    hrv_state: float = 0.0            # RMSSD-based autonomic state

    def to_dict(self) -> Dict[str, float]:
        return {
            'attention': self.attention,
            'engagement': self.engagement,
            'cognitive_load': self.cognitive_load,
            'fatigue': self.fatigue,
            'test_anxiety': self.test_anxiety,
            'math_anxiety': self.math_anxiety,
            'flow_state': self.flow_state,
            'cognitive_overload': self.cognitive_overload,
            'confidence': self.confidence,
            'sensor_tier': self.sensor_tier,
            'arousal': self.arousal,
            'hrv_state': self.hrv_state,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'CognitiveState':
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)

    def is_high_confidence(self, threshold: float = 0.7) -> bool:
        """Check if classification confidence meets threshold for adaptation.

        Feasibility assessment Section 12 recommends:
        - > 0.7 for any adaptation
        - > 0.85 for difficulty changes
        """
        return self.confidence >= threshold

    def is_state_impaired(self) -> bool:
        """Detect whether state effects may be degrading performance.

        Returns True if any state-based metric suggests construct-irrelevant
        variance, enabling the system to distinguish knowledge gaps from
        state-driven performance degradation.
        """
        return (
            self.test_anxiety > 0.6
            or self.math_anxiety > 0.6
            or self.fatigue > 0.7
            or self.cognitive_overload > 0.7
        )

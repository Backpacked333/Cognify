"""Multimodal sensor fusion with graceful degradation.

Evidence base (feasibility assessment Sections 3 and 12):
- Late fusion (decision-level) preferred for deployment: handles degraded/missing
  sensor data more gracefully than early fusion
- Typical fusion improvement: 3-13 percentage points over best unimodal approach
- Risk of catastrophic fusion (fused < individual) mitigated by signal quality-weighted
  arbitration
- Graceful degradation tiers: full multimodal -> EEG-only -> wrist-only ->
  intermittent -> behavioral fallback
- Flow state requires multimodal detection: U-shaped HRV, high EDA, alpha/theta
  dominance (2025 Nature Scientific Reports, N = 28)
"""

from typing import Optional, Dict
import logging
import time

from .cognitive_state import CognitiveState, PhysiologicalState, SensorTier

logger = logging.getLogger(__name__)


class SensorFusion:
    """Late fusion of EEG and peripheral physiological signals.

    Implements signal quality-weighted arbitration to prevent catastrophic
    fusion where fused performance is worse than individual sensors.
    """

    # Minimum signal quality to include a modality in fusion
    QUALITY_THRESHOLD = 0.3

    # Temporal decay rate for intermittent data (seconds)
    STALE_DATA_TIMEOUT = 30.0

    def __init__(self):
        self._last_eeg_time: float = 0.0
        self._last_peripheral_time: float = 0.0
        self._last_eeg_state: Optional[CognitiveState] = None
        self._last_peripheral_state: Optional[PhysiologicalState] = None

    def fuse(
        self,
        eeg_state: Optional[CognitiveState] = None,
        peripheral_state: Optional[PhysiologicalState] = None,
    ) -> CognitiveState:
        """Fuse EEG and peripheral sensor data using late fusion.

        Signal quality-weighted arbitration prevents catastrophic fusion.
        Returns the best available cognitive state estimate given the
        current sensor availability.
        """
        now = time.monotonic()

        # Update cached states
        if eeg_state is not None:
            self._last_eeg_state = eeg_state
            self._last_eeg_time = now
        if peripheral_state is not None:
            self._last_peripheral_state = peripheral_state
            self._last_peripheral_time = now

        # Determine sensor tier
        eeg_available = (
            self._last_eeg_state is not None
            and (now - self._last_eeg_time) < self.STALE_DATA_TIMEOUT
            and self._last_eeg_state.confidence >= self.QUALITY_THRESHOLD
        )
        peripheral_available = (
            self._last_peripheral_state is not None
            and (now - self._last_peripheral_time) < self.STALE_DATA_TIMEOUT
            and self._last_peripheral_state.signal_quality >= self.QUALITY_THRESHOLD
        )

        # Determine tier and route to appropriate fusion strategy
        if eeg_available and peripheral_available:
            return self._full_multimodal_fusion(
                self._last_eeg_state, self._last_peripheral_state)
        elif eeg_available:
            return self._eeg_only(self._last_eeg_state)
        elif peripheral_available:
            return self._wrist_only(self._last_peripheral_state)
        elif self._last_eeg_state is not None or self._last_peripheral_state is not None:
            return self._intermittent_fallback()
        else:
            return self._behavioral_fallback()

    def _full_multimodal_fusion(
        self,
        eeg_state: CognitiveState,
        peripheral: PhysiologicalState
    ) -> CognitiveState:
        """Full multimodal fusion: EEG + wrist sensors.

        Quality-weighted late fusion prevents catastrophic fusion.
        Flow state detection requires multimodal data (Section 2):
        U-shaped HRV (lowest during flow), high EDA during flow conditions,
        alpha/theta dominance consistent with transient hypofrontality.
        """
        fused = CognitiveState(
            # EEG-primary metrics (EEG is authoritative for these)
            attention=eeg_state.attention,
            engagement=eeg_state.engagement,
            cognitive_load=eeg_state.cognitive_load,
            cognitive_overload=eeg_state.cognitive_overload,
            math_anxiety=eeg_state.math_anxiety,

            # Fatigue: EEG theta trend + HRV decline
            fatigue=self._weighted_mean(
                eeg_state.fatigue, eeg_state.confidence,
                self._hrv_fatigue_index(peripheral), peripheral.signal_quality
            ),

            # Test anxiety: EEG beta sync + peripheral arousal (low HRV + high EDA)
            test_anxiety=self._weighted_mean(
                eeg_state.test_anxiety, eeg_state.confidence,
                self._peripheral_anxiety_index(peripheral), peripheral.signal_quality
            ),

            # Flow state: requires multimodal — U-shaped HRV + high EDA + alpha/theta
            flow_state=self._compute_flow_state(eeg_state, peripheral),

            # Peripheral summary
            arousal=self._compute_arousal(peripheral),
            hrv_state=self._normalize_rmssd(peripheral.rmssd),

            # Confidence: geometric mean of both sources
            confidence=min(
                1.0,
                (eeg_state.confidence * 0.6 + peripheral.signal_quality * 0.4)
            ),
            sensor_tier=SensorTier.FULL_MULTIMODAL.value,
        )
        return fused

    def _eeg_only(self, eeg_state: CognitiveState) -> CognitiveState:
        """EEG-only tier: no peripheral data available."""
        eeg_state.sensor_tier = SensorTier.EEG_ONLY.value
        # Flow state unreliable without HRV (set to 0)
        eeg_state.flow_state = 0.0
        eeg_state.arousal = 0.0
        eeg_state.hrv_state = 0.0
        return eeg_state

    def _wrist_only(self, peripheral: PhysiologicalState) -> CognitiveState:
        """Wrist-only tier: peripheral sensors but no EEG.

        Can still detect arousal/stress but cannot distinguish cognitive
        states that require EEG (workload, overload, math anxiety).
        """
        state = CognitiveState(
            arousal=self._compute_arousal(peripheral),
            hrv_state=self._normalize_rmssd(peripheral.rmssd),
            test_anxiety=self._peripheral_anxiety_index(peripheral),
            fatigue=self._hrv_fatigue_index(peripheral),
            confidence=peripheral.signal_quality * 0.5,  # Reduced confidence
            sensor_tier=SensorTier.WRIST_ONLY.value,
        )
        return state

    def _intermittent_fallback(self) -> CognitiveState:
        """Intermittent data with temporal decay.

        Use last known state with reduced confidence based on staleness.
        """
        now = time.monotonic()
        state = CognitiveState(sensor_tier=SensorTier.INTERMITTENT.value)

        if self._last_eeg_state is not None:
            staleness = (now - self._last_eeg_time) / self.STALE_DATA_TIMEOUT
            decay = max(0.0, 1.0 - staleness)
            state.attention = self._last_eeg_state.attention * decay
            state.engagement = self._last_eeg_state.engagement * decay
            state.cognitive_load = self._last_eeg_state.cognitive_load * decay
            state.fatigue = self._last_eeg_state.fatigue * decay
            state.confidence = self._last_eeg_state.confidence * decay * 0.5

        return state

    def _behavioral_fallback(self) -> CognitiveState:
        """Pure behavioral CAT fallback — no physiological data."""
        return CognitiveState(
            confidence=0.0,
            sensor_tier=SensorTier.BEHAVIORAL_FALLBACK.value,
        )

    def _compute_flow_state(
        self,
        eeg_state: CognitiveState,
        peripheral: PhysiologicalState
    ) -> float:
        """Detect flow state using multimodal signals.

        2025 Nature Scientific Reports (N = 28):
        - U-shaped relationship between flow and HRV (HRV lowest during flow)
        - EDA highest during flow conditions (Nacke and Lindley, 2008)
        - Alpha/theta dominance consistent with transient hypofrontality

        Flow indicators: moderate-high engagement + moderate load (not overloaded)
        + low HRV + high EDA + good attention.
        """
        engagement_ok = 0.4 < eeg_state.engagement < 0.9
        load_ok = 0.3 < eeg_state.cognitive_load < 0.8
        attention_ok = eeg_state.attention > 0.5
        low_anxiety = eeg_state.test_anxiety < 0.4
        high_eda = peripheral.scr_frequency > 2.0  # Active sympathetic
        low_hrv = peripheral.rmssd < 40.0 and peripheral.rmssd > 0  # U-shaped: lowest in flow

        indicators = [engagement_ok, load_ok, attention_ok, low_anxiety,
                      high_eda, low_hrv]
        return sum(indicators) / len(indicators)

    def _peripheral_anxiety_index(self, peripheral: PhysiologicalState) -> float:
        """Compute anxiety index from peripheral signals.

        Section 5: test anxiety signature includes reduced HRV (RMSSD),
        elevated EDA, elevated heart rate.
        """
        hr_component = min(1.0, max(0.0, (peripheral.heart_rate - 70) / 60))
        eda_component = min(1.0, peripheral.scr_frequency / 10.0)
        hrv_component = max(0.0, 1.0 - peripheral.rmssd / 80.0) if peripheral.rmssd > 0 else 0.0

        return (hr_component * 0.3 + eda_component * 0.3 + hrv_component * 0.4)

    def _hrv_fatigue_index(self, peripheral: PhysiologicalState) -> float:
        """Compute fatigue from HRV decline.

        Longitudinal HRV decrease indicates accumulated fatigue/stress.
        """
        if peripheral.rmssd <= 0:
            return 0.0
        # Low RMSSD indicates high stress/fatigue
        return max(0.0, 1.0 - peripheral.rmssd / 60.0)

    def _compute_arousal(self, peripheral: PhysiologicalState) -> float:
        """Composite sympathetic activation from EDA + HR."""
        hr_norm = min(1.0, max(0.0, (peripheral.heart_rate - 60) / 80))
        eda_norm = min(1.0, peripheral.skin_conductance_level / 10.0)
        return hr_norm * 0.5 + eda_norm * 0.5

    @staticmethod
    def _normalize_rmssd(rmssd: float) -> float:
        """Normalize RMSSD to 0-1 scale (0 = very low, 1 = very high)."""
        if rmssd <= 0:
            return 0.0
        return min(1.0, rmssd / 100.0)

    @staticmethod
    def _weighted_mean(
        val1: float, weight1: float,
        val2: float, weight2: float
    ) -> float:
        """Quality-weighted mean of two values."""
        total_weight = weight1 + weight2
        if total_weight <= 0:
            return 0.0
        return (val1 * weight1 + val2 * weight2) / total_weight

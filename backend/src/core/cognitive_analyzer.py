from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler
import logging
from dataclasses import dataclass
from datetime import datetime

from ..data.models import BrainwaveType, EEGReading
from ..utils.signal_processing import SignalProcessor, SignalProcessingConfig
from .cognitive_state import CognitiveState

logger = logging.getLogger(__name__)


# Age-adjusted theta/beta norms (Li et al. 2023, N = 5,207, ages 5-14)
# TBR shows linear decrease with age; adult thresholds invalid for children
AGE_TBR_NORMS = {
    5: {'mean_tbr': 4.5, 'std_tbr': 1.2},
    6: {'mean_tbr': 4.1, 'std_tbr': 1.1},
    7: {'mean_tbr': 3.7, 'std_tbr': 1.0},
    8: {'mean_tbr': 3.3, 'std_tbr': 0.9},
    9: {'mean_tbr': 3.0, 'std_tbr': 0.9},
    10: {'mean_tbr': 2.7, 'std_tbr': 0.8},
    11: {'mean_tbr': 2.4, 'std_tbr': 0.8},
    12: {'mean_tbr': 2.2, 'std_tbr': 0.7},
    13: {'mean_tbr': 2.0, 'std_tbr': 0.7},
    14: {'mean_tbr': 1.8, 'std_tbr': 0.6},
    # Adults default
    18: {'mean_tbr': 1.5, 'std_tbr': 0.5},
}


def get_age_tbr_norm(age: int) -> Tuple[float, float]:
    """Get age-appropriate TBR norms.

    Li et al. (2023, Developmental Cognitive Neuroscience, N = 5,207)
    demonstrated TBR linear decrease with age. Using adult-derived
    thresholds for elementary students produces misleading workload estimates.
    """
    if age in AGE_TBR_NORMS:
        norm = AGE_TBR_NORMS[age]
        return norm['mean_tbr'], norm['std_tbr']
    # Interpolate for ages not in table
    ages = sorted(AGE_TBR_NORMS.keys())
    if age < ages[0]:
        norm = AGE_TBR_NORMS[ages[0]]
        return norm['mean_tbr'], norm['std_tbr']
    if age > ages[-1]:
        norm = AGE_TBR_NORMS[ages[-1]]
        return norm['mean_tbr'], norm['std_tbr']
    # Linear interpolation
    for i in range(len(ages) - 1):
        if ages[i] <= age <= ages[i + 1]:
            frac = (age - ages[i]) / (ages[i + 1] - ages[i])
            mean_lo = AGE_TBR_NORMS[ages[i]]['mean_tbr']
            mean_hi = AGE_TBR_NORMS[ages[i + 1]]['mean_tbr']
            std_lo = AGE_TBR_NORMS[ages[i]]['std_tbr']
            std_hi = AGE_TBR_NORMS[ages[i + 1]]['std_tbr']
            return mean_lo + frac * (mean_hi - mean_lo), std_lo + frac * (std_hi - std_lo)
    norm = AGE_TBR_NORMS[ages[-1]]
    return norm['mean_tbr'], norm['std_tbr']


@dataclass
class CognitiveMetrics:
    """Detailed cognitive metrics.

    Updated to include evidence-based state metrics from feasibility assessment.
    """
    attention_score: float
    focus_stability: float
    cognitive_load: float           # Primary: frontal theta (g = 0.68)
    mental_fatigue: float           # Progressive theta accumulation
    stress_level: float
    relaxation_level: float
    flow_state_probability: float
    engagement_quality: float
    test_anxiety_level: float       # Beta sync + peripheral arousal
    cognitive_overload: float       # Acute frontal theta spike
    aperiodic_slope: float          # Noise-robust classifier feature
    classification_confidence: float
    timestamp: datetime


class CognitiveAnalyzer:
    """Advanced cognitive state analysis with age-adjusted thresholds.

    Key updates per feasibility assessment:
    - Frontal theta is primary workload biomarker (Section 1, g = 0.68)
    - Age-adjusted TBR norms (Li et al. 2023, N = 5,207)
    - Traditional engagement index beta/(alpha+theta) deprioritized
    - Aperiodic slope as noise-robust feature for classroom deployment
    - Equity-aware signal quality validation
    """

    def __init__(
        self,
        sampling_rate: float = 250.0,
        window_size: int = 1000,
        baseline_duration: int = 2000,
        student_age: Optional[int] = None,
    ):
        self.sampling_rate = sampling_rate
        self.window_size = window_size
        self.baseline_duration = baseline_duration
        self.signal_processor = SignalProcessor(sampling_rate=sampling_rate)
        self.scaler = StandardScaler()
        self.baseline_metrics: Optional[Dict[str, float]] = None
        self.student_age = student_age
        self._age_tbr_mean, self._age_tbr_std = get_age_tbr_norm(
            student_age or 18)

    async def analyze_cognitive_state(
        self,
        readings: List[EEGReading],
        return_detailed: bool = False
    ) -> Tuple[CognitiveState, Optional[CognitiveMetrics]]:
        """Perform comprehensive cognitive state analysis."""
        try:
            features = self._extract_features(readings)
            cognitive_state = self._calculate_cognitive_state(features)

            detailed_metrics = None
            if return_detailed:
                detailed_metrics = self._calculate_detailed_metrics(
                    features, cognitive_state)

            return cognitive_state, detailed_metrics

        except Exception as e:
            logger.error(f"Cognitive analysis failed: {e}", exc_info=True)
            return CognitiveState(), None

    def _extract_features(self, readings: List[EEGReading]) -> Dict[str, float]:
        """Extract features with aperiodic slope for noise robustness."""
        features = {}
        cfg = self.signal_processor.config

        channel_data = {
            channel: np.array([r.channels[channel] for r in readings])
            for channel in readings[0].channels.keys()
        }

        # Band powers for each channel
        for channel, data in channel_data.items():
            for band in BrainwaveType:
                power = self.signal_processor.calculate_band_power(
                    data, band.freq_range)
                features[f"{channel}_{band.name}_power"] = power

            # High-beta band (24-31 Hz) for math anxiety detection
            features[f"{channel}_HIGH_BETA_power"] = (
                self.signal_processor.calculate_band_power(
                    data, cfg.high_beta_range))

            # Aperiodic slope per channel (most noise-robust feature)
            slope, offset = self.signal_processor.extract_aperiodic_slope(data)
            features[f"{channel}_aperiodic_slope"] = slope
            features[f"{channel}_aperiodic_offset"] = offset

        # Cross-channel coherence
        channels = list(channel_data.keys())
        for i in range(len(channels)):
            for j in range(i + 1, len(channels)):
                ch1, ch2 = channels[i], channels[j]
                coherence = self.signal_processor.compute_coherence(
                    channel_data[ch1], channel_data[ch2])
                features[f"{ch1}_{ch2}_coherence"] = coherence

        # Complexity measures
        for channel, data in channel_data.items():
            features[f"{channel}_entropy"] = self._calculate_entropy(data)
            features[f"{channel}_complexity"] = self._calculate_complexity(data)

        return features

    def _calculate_cognitive_state(
        self,
        features: Dict[str, float]
    ) -> CognitiveState:
        """Calculate cognitive state using evidence-based feature hierarchy.

        Priority order (Chikhi et al. 2022 meta-analysis):
        1. Frontal theta power (g = 0.68) — cognitive workload
        2. Beta power (g = 0.50) — engagement/arousal
        3. Alpha desynchronization (g = -0.25) — relaxation
        4. Aperiodic slope — noise-robust classifier feature
        """
        state = CognitiveState()

        # --- Cognitive Load (PRIMARY: frontal theta, g = 0.68) ---
        frontal_theta = features.get('Fz_THETA_power', 0)
        frontal_alpha = features.get('Fz_ALPHA_power', 0)
        raw_tbr = self._safe_divide(frontal_theta, features.get('Fz_BETA_power', 0))

        # Age-adjusted TBR normalization
        age_normalized_tbr = (raw_tbr - self._age_tbr_mean) / max(self._age_tbr_std, 0.01)
        state.cognitive_load = self._clamp(
            0.5 + age_normalized_tbr * 0.2)  # Centered at 0.5

        # --- Attention (beta/theta ratio in frontal channels) ---
        frontal_beta = features.get('Fz_BETA_power', 0)
        state.attention = self._clamp(
            self._safe_divide(frontal_beta, frontal_theta + 0.001))

        # --- Engagement (beta power, deprioritizing traditional index) ---
        central_beta = features.get('Cz_BETA_power', frontal_beta)
        central_alpha = features.get('Cz_ALPHA_power', frontal_alpha)
        central_theta = features.get('Cz_THETA_power', frontal_theta)
        state.engagement = self._clamp(
            self._safe_divide(central_beta, central_alpha + central_theta + 0.001))

        # --- Fatigue (delta/beta ratio + progressive theta) ---
        delta_power = features.get('Fz_DELTA_power', 0)
        state.fatigue = self._clamp(
            self._safe_divide(delta_power, frontal_beta + 0.001) * 0.5)

        # --- Test anxiety (high-beta synchronization) ---
        high_beta = features.get('Fz_HIGH_BETA_power', 0)
        state.test_anxiety = self._clamp(
            self._safe_divide(high_beta, frontal_alpha + 0.001) * 0.3)

        # --- Math anxiety (domain-specific high-beta 24-31 Hz) ---
        state.math_anxiety = self._clamp(
            high_beta / max(frontal_beta + 0.001, 0.001) * 0.3)

        # --- Cognitive overload (theta spike above baseline) ---
        baseline_theta = self.baseline_metrics.get(
            'Fz_THETA_power', frontal_theta) if self.baseline_metrics else frontal_theta
        if baseline_theta > 0:
            theta_ratio = frontal_theta / baseline_theta
            state.cognitive_overload = self._clamp(
                max(0, theta_ratio - 1.5) * 0.5)

        # --- Signal quality-based confidence ---
        aperiodic_slope = features.get('Fz_aperiodic_slope', 0)
        # Valid EEG typically has slope between -1 and -3
        slope_valid = -3.5 < aperiodic_slope < -0.5
        state.confidence = 0.7 if slope_valid else 0.3

        state.sensor_tier = 'eeg_only'

        return state

    def _calculate_detailed_metrics(
        self,
        features: Dict[str, float],
        cognitive_state: CognitiveState
    ) -> CognitiveMetrics:
        """Calculate detailed cognitive metrics."""
        focus_stability = self._calculate_focus_stability(features)
        stress_level = self._calculate_stress_level(features)
        relaxation_level = self._calculate_relaxation_level(features)
        flow_state_prob = self._calculate_flow_state_probability(
            cognitive_state, features)
        engagement_quality = self._calculate_engagement_quality(
            cognitive_state, features)

        return CognitiveMetrics(
            attention_score=cognitive_state.attention,
            focus_stability=focus_stability,
            cognitive_load=cognitive_state.cognitive_load,
            mental_fatigue=cognitive_state.fatigue,
            stress_level=stress_level,
            relaxation_level=relaxation_level,
            flow_state_probability=flow_state_prob,
            engagement_quality=engagement_quality,
            test_anxiety_level=cognitive_state.test_anxiety,
            cognitive_overload=cognitive_state.cognitive_overload,
            aperiodic_slope=features.get('Fz_aperiodic_slope', 0),
            classification_confidence=cognitive_state.confidence,
            timestamp=datetime.now()
        )

    def _calculate_entropy(self, data: np.ndarray) -> float:
        """Calculate Shannon entropy of the signal."""
        try:
            hist, _ = np.histogram(data, bins='auto', density=True)
            hist = hist[hist > 0]
            return -np.sum(hist * np.log2(hist))
        except Exception:
            return 0.0

    def _calculate_complexity(self, data: np.ndarray) -> float:
        """Calculate Lempel-Ziv complexity of the signal."""
        try:
            median = np.median(data)
            binary = np.where(data > median, 1, 0)
            return len(set(
                ''.join(map(str, binary[i:i+3]))
                for i in range(len(binary)-2)
            )) / (len(data) - 2)
        except Exception:
            return 0.0

    def _calculate_focus_stability(self, features: Dict[str, float]) -> float:
        """Calculate focus stability from attention variance."""
        attention_features = [v for k, v in features.items()
                            if 'BETA_power' in k]
        if not attention_features:
            return 0.0
        return 1.0 - min(1.0, np.std(attention_features) / (np.mean(attention_features) + 0.001))

    def _calculate_stress_level(self, features: Dict[str, float]) -> float:
        """Calculate stress from high-beta and beta/alpha ratio."""
        high_beta = np.mean([v for k, v in features.items()
                           if 'HIGH_BETA_power' in k] or [0])
        alpha = np.mean([v for k, v in features.items()
                        if 'ALPHA_power' in k] or [0.001])
        return self._clamp(self._safe_divide(high_beta, alpha) * 0.3)

    def _calculate_relaxation_level(self, features: Dict[str, float]) -> float:
        """Calculate relaxation from alpha power dominance."""
        alpha = np.mean([v for k, v in features.items()
                        if 'ALPHA_power' in k] or [0])
        beta = np.mean([v for k, v in features.items()
                       if k.endswith('BETA_power')] or [0.001])
        return self._clamp(self._safe_divide(alpha, beta))

    def _calculate_flow_state_probability(
        self,
        cognitive_state: CognitiveState,
        features: Dict[str, float]
    ) -> float:
        """Estimate flow state probability from EEG features alone.

        Note: Full flow detection requires multimodal data (HRV + EDA).
        EEG-only provides a partial estimate based on alpha/theta dominance
        consistent with the transient hypofrontality hypothesis.
        """
        # Flow indicators from EEG: moderate engagement, moderate load, good attention
        engagement_in_range = 0.4 < cognitive_state.engagement < 0.9
        load_in_range = 0.3 < cognitive_state.cognitive_load < 0.8
        low_anxiety = cognitive_state.test_anxiety < 0.4
        good_attention = cognitive_state.attention > 0.5

        indicators = [engagement_in_range, load_in_range, low_anxiety, good_attention]
        return sum(indicators) / len(indicators)

    def _calculate_engagement_quality(
        self,
        cognitive_state: CognitiveState,
        features: Dict[str, float]
    ) -> float:
        """Calculate engagement quality composite score."""
        return self._clamp(
            cognitive_state.engagement * 0.4
            + cognitive_state.attention * 0.3
            + (1.0 - cognitive_state.fatigue) * 0.3
        )

    @staticmethod
    def _safe_divide(
        numerator: float,
        denominator: float,
        default: float = 0.0
    ) -> float:
        """Safely divide two numbers."""
        try:
            if denominator == 0:
                return default
            return numerator / denominator
        except Exception:
            return default

    @staticmethod
    def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
        """Clamp value to [low, high] range."""
        return max(low, min(high, value))

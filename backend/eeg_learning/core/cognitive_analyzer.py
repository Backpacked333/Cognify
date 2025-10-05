import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler

from eeg_learning.core.cognitive_state import CognitiveState
from eeg_learning.data.models import BrainwaveType, EEGReading
from eeg_learning.utils.signal_processing import SignalProcessor

logger = logging.getLogger(__name__)


@dataclass
class CognitiveMetrics:
    """Detailed cognitive metrics"""

    attention_score: float
    focus_stability: float
    cognitive_load: float
    mental_fatigue: float
    stress_level: float
    relaxation_level: float
    flow_state_probability: float
    engagement_quality: float
    timestamp: datetime


class CognitiveAnalyzer:
    """Advanced cognitive state analysis"""

    def __init__(
        self,
        sampling_rate: float = 250.0,
        window_size: int = 1000,
        baseline_duration: int = 2000,
    ):
        self.sampling_rate = sampling_rate
        self.window_size = window_size
        self.baseline_duration = baseline_duration
        self.signal_processor = SignalProcessor()
        self.scaler = StandardScaler()
        self.baseline_metrics: Optional[Dict[str, float]] = None

    async def analyze_cognitive_state(
        self, readings: List[EEGReading], return_detailed: bool = False
    ) -> Tuple[CognitiveState, Optional[CognitiveMetrics]]:
        """
        Perform comprehensive cognitive state analysis

        Args:
            readings: List of EEG readings
            return_detailed: Whether to return detailed metrics

        Returns:
            Tuple of (CognitiveState, Optional[CognitiveMetrics])
        """
        try:
            # Extract features
            features = self._extract_features(readings)

            # Calculate basic cognitive state
            cognitive_state = self._calculate_cognitive_state(features)

            # Calculate detailed metrics if requested
            detailed_metrics = None
            if return_detailed:
                detailed_metrics = self._calculate_detailed_metrics(
                    features, cognitive_state
                )

            return cognitive_state, detailed_metrics

        except Exception as e:
            logger.error(f"Cognitive analysis failed: {e}", exc_info=True)
            return CognitiveState(), None

    def _extract_features(self, readings: List[EEGReading]) -> Dict[str, float]:
        """Extract relevant features from EEG readings"""
        features = {}

        # Get channel data
        channel_data = {
            channel: np.array([r.channels[channel] for r in readings])
            for channel in readings[0].channels.keys()
        }

        # Calculate band powers for each channel
        for channel, data in channel_data.items():
            for band in BrainwaveType:
                power = self.signal_processor.calculate_band_power(
                    data, band.freq_range
                )
                features[f"{channel}_{band.name}_power"] = power

        # Calculate cross-channel coherence
        channels = list(channel_data.keys())
        for i in range(len(channels)):
            for j in range(i + 1, len(channels)):
                ch1, ch2 = channels[i], channels[j]
                coherence = self.signal_processor.compute_coherence(
                    channel_data[ch1], channel_data[ch2]
                )
                features[f"{ch1}_{ch2}_coherence"] = coherence

        # Calculate complexity measures
        for channel, data in channel_data.items():
            features[f"{channel}_entropy"] = self._calculate_entropy(data)
            features[f"{channel}_complexity"] = self._calculate_complexity(data)

        return features

    def _calculate_cognitive_state(self, features: Dict[str, float]) -> CognitiveState:
        """Calculate core cognitive state metrics"""
        state = CognitiveState()

        # Calculate attention (beta/theta ratio in frontal channels)
        frontal_beta = features.get("Fz_BETA_power", 0)
        frontal_theta = features.get("Fz_THETA_power", 0)
        state.attention = self._safe_divide(frontal_beta, frontal_theta)

        # Calculate engagement (beta/(alpha + theta) in central channels)
        central_beta = features.get("Cz_BETA_power", 0)
        central_alpha = features.get("Cz_ALPHA_power", 0)
        central_theta = features.get("Cz_THETA_power", 0)
        state.engagement = self._safe_divide(
            central_beta, central_alpha + central_theta
        )

        # Calculate cognitive load (theta/alpha ratio)
        parietal_theta = features.get("Pz_THETA_power", 0)
        parietal_alpha = features.get("Pz_ALPHA_power", 0)
        state.cognitive_load = self._safe_divide(parietal_theta, parietal_alpha)

        # Calculate fatigue (delta/beta ratio)
        delta_power = features.get("Fz_DELTA_power", 0)
        beta_power = features.get("Fz_BETA_power", 0)
        state.fatigue = self._safe_divide(delta_power, beta_power)

        return state

    def _calculate_detailed_metrics(
        self, features: Dict[str, float], cognitive_state: CognitiveState
    ) -> CognitiveMetrics:
        """Calculate detailed cognitive metrics"""
        # Calculate focus stability
        focus_stability = self._calculate_focus_stability(features)

        # Calculate stress level
        stress_level = self._calculate_stress_level(features)

        # Calculate relaxation level
        relaxation_level = self._calculate_relaxation_level(features)

        # Calculate flow state probability
        flow_state_prob = self._calculate_flow_state_probability(
            cognitive_state, features
        )

        # Calculate engagement quality
        engagement_quality = self._calculate_engagement_quality(
            cognitive_state, features
        )

        return CognitiveMetrics(
            attention_score=cognitive_state.attention,
            focus_stability=focus_stability,
            cognitive_load=cognitive_state.cognitive_load,
            mental_fatigue=cognitive_state.fatigue,
            stress_level=stress_level,
            relaxation_level=relaxation_level,
            flow_state_probability=flow_state_prob,
            engagement_quality=engagement_quality,
            timestamp=datetime.now(),
        )

    def _calculate_entropy(self, data: np.ndarray) -> float:
        """Calculate Shannon entropy of the signal"""
        try:
            hist, _ = np.histogram(data, bins="auto", density=True)
            hist = hist[hist > 0]
            return float(-np.sum(hist * np.log2(hist)))
        except Exception:
            return 0.0

    def _calculate_complexity(self, data: np.ndarray) -> float:
        """Calculate Lempel-Ziv complexity of the signal"""
        try:
            # Binarize the signal
            median = np.median(data)
            binary = np.where(data > median, 1, 0)

            # Calculate complexity
            return len(
                set(
                    "".join(map(str, binary[i : i + 3])) for i in range(len(binary) - 2)
                )
            ) / (len(data) - 2)
        except Exception:
            return 0.0

    def _calculate_focus_stability(self, features: Dict[str, float]) -> float:
        """Calculate focus stability from signal variance"""
        beta_std = features.get("Fz_BETA_std", 0.0)
        beta_power = features.get("Fz_BETA_power", 1.0)

        if beta_power == 0:
            return 0.5

        stability = 1.0 - min(beta_std / (beta_power + 1e-6), 1.0)
        return max(min(stability, 1.0), 0.0)

    def _calculate_stress_level(self, features: Dict[str, float]) -> float:
        """Calculate stress level from high beta and muscle tension indicators"""
        beta_power = features.get("Fz_BETA_power", 0.0)
        alpha_power = features.get("Fz_ALPHA_power", 1.0)

        alpha_suppression = 1.0 - min(alpha_power / (beta_power + 1e-6), 1.0)

        stress = alpha_suppression
        return max(min(stress, 1.0), 0.0)

    def _calculate_relaxation_level(self, features: Dict[str, float]) -> float:
        """Calculate relaxation from alpha wave dominance"""
        alpha_power = features.get("Pz_ALPHA_power", 0.0)
        beta_power = features.get("Pz_BETA_power", 1.0)

        if beta_power == 0:
            return 0.5

        relaxation = alpha_power / (alpha_power + beta_power + 1e-6)
        return max(min(relaxation, 1.0), 0.0)

    def _calculate_flow_state_probability(
        self, cognitive_state: CognitiveState, features: Dict[str, float]
    ) -> float:
        """Calculate probability of being in flow state"""
        high_engagement = cognitive_state.engagement > 0.7
        moderate_load = 0.3 < cognitive_state.cognitive_load < 0.7
        low_fatigue = cognitive_state.fatigue < 0.3

        theta_power = features.get("Fz_THETA_power", 0.0)
        alpha_power = features.get("Fz_ALPHA_power", 1.0)
        theta_alpha_ratio = theta_power / (alpha_power + 1e-6)
        optimal_ratio = 0.5 < theta_alpha_ratio < 1.5

        flow_indicators = sum(
            [high_engagement, moderate_load, low_fatigue, optimal_ratio]
        )

        return flow_indicators / 4.0

    def _calculate_engagement_quality(
        self, cognitive_state: CognitiveState, features: Dict[str, float]
    ) -> float:
        """Calculate quality of engagement (sustainable vs stressed)"""
        if cognitive_state.engagement < 0.3:
            return 0.0

        stress_level = self._calculate_stress_level(features)
        relaxation_level = self._calculate_relaxation_level(features)

        quality = (
            cognitive_state.engagement
            * (1.0 - stress_level)
            * (0.5 + 0.5 * relaxation_level)
        )

        return max(min(quality, 1.0), 0.0)

    @staticmethod
    def _safe_divide(
        numerator: float, denominator: float, default: float = 0.0
    ) -> float:
        """Safely divide two numbers"""
        try:
            if denominator == 0:
                return default
            return numerator / denominator
        except Exception:
            return default

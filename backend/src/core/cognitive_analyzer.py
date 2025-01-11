from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler
import logging
from dataclasses import dataclass
from datetime import datetime

from ..data.models import BrainwaveType, EEGReading
from ..utils.signal_processing import SignalProcessor
from .cognitive_state import CognitiveState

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
        baseline_duration: int = 2000
    ):
        self.sampling_rate = sampling_rate
        self.window_size = window_size
        self.baseline_duration = baseline_duration
        self.signal_processor = SignalProcessor(sampling_rate=sampling_rate)
        self.scaler = StandardScaler()
        self.baseline_metrics: Optional[Dict[str, float]] = None
        
    async def analyze_cognitive_state(
        self,
        readings: List[EEGReading],
        return_detailed: bool = False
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
                    features,
                    cognitive_state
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
                    data,
                    band.freq_range
                )
                features[f"{channel}_{band.name}_power"] = power
        
        # Calculate cross-channel coherence
        channels = list(channel_data.keys())
        for i in range(len(channels)):
            for j in range(i + 1, len(channels)):
                ch1, ch2 = channels[i], channels[j]
                coherence = self.signal_processor.compute_coherence(
                    channel_data[ch1],
                    channel_data[ch2]
                )
                features[f"{ch1}_{ch2}_coherence"] = coherence
        
        # Calculate complexity measures
        for channel, data in channel_data.items():
            features[f"{channel}_entropy"] = self._calculate_entropy(data)
            features[f"{channel}_complexity"] = self._calculate_complexity(data)
        
        return features
    
    def _calculate_cognitive_state(
        self,
        features: Dict[str, float]
    ) -> CognitiveState:
        """Calculate core cognitive state metrics"""
        state = CognitiveState()
        
        # Calculate attention (beta/theta ratio in frontal channels)
        frontal_beta = features.get('Fz_BETA_power', 0)
        frontal_theta = features.get('Fz_THETA_power', 0)
        state.attention = self._safe_divide(frontal_beta, frontal_theta)
        
        # Calculate engagement (beta/(alpha + theta) in central channels)
        central_beta = features.get('Cz_BETA_power', 0)
        central_alpha = features.get('Cz_ALPHA_power', 0)
        central_theta = features.get('Cz_THETA_power', 0)
        state.engagement = self._safe_divide(
            central_beta,
            central_alpha + central_theta
        )
        
        # Calculate cognitive load (theta/alpha ratio)
        parietal_theta = features.get('Pz_THETA_power', 0)
        parietal_alpha = features.get('Pz_ALPHA_power', 0)
        state.cognitive_load = self._safe_divide(parietal_theta, parietal_alpha)
        
        # Calculate fatigue (delta/beta ratio)
        delta_power = features.get('Fz_DELTA_power', 0)
        beta_power = features.get('Fz_BETA_power', 0)
        state.fatigue = self._safe_divide(delta_power, beta_power)
        
        return state
    
    def _calculate_detailed_metrics(
        self,
        features: Dict[str, float],
        cognitive_state: CognitiveState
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
            cognitive_state,
            features
        )
        
        # Calculate engagement quality
        engagement_quality = self._calculate_engagement_quality(
            cognitive_state,
            features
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
            timestamp=datetime.now()
        )
    
    def _calculate_entropy(self, data: np.ndarray) -> float:
        """Calculate Shannon entropy of the signal"""
        try:
            hist, _ = np.histogram(data, bins='auto', density=True)
            hist = hist[hist > 0]
            return -np.sum(hist * np.log2(hist))
        except Exception:
            return 0.0
    
    def _calculate_complexity(self, data: np.ndarray) -> float:
        """Calculate Lempel-Ziv complexity of the signal"""
        try:
            # Binarize the signal
            median = np.median(data)
            binary = np.where(data > median, 1, 0)
            
            # Calculate complexity
            return len(set(
                ''.join(map(str, binary[i:i+3]))
                for i in range(len(binary)-2)
            )) / (len(data) - 2)
        except Exception:
            return 0.0
    
    @staticmethod
    def _safe_divide(
        numerator: float,
        denominator: float,
        default: float = 0.0
    ) -> float:
        """Safely divide two numbers"""
        try:
            if denominator == 0:
                return default
            return numerator / denominator
        except Exception:
            return default 
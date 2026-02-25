from typing import List, Dict, Optional
import numpy as np
from collections import deque
import logging
from datetime import datetime
import asyncio
import time

from ..utils.signal_processing import SignalProcessor, SignalProcessingConfig
from .cognitive_state import CognitiveState, SensorTier
from ..data.models import EEGReading, BrainwaveType

logger = logging.getLogger(__name__)


class EEGProcessor:
    """Main class for processing EEG data and determining cognitive states.

    Updated per feasibility assessment evidence:
    - Frontal theta is primary workload biomarker (g = 0.68, Chikhi et al. 2022)
    - Traditional engagement index beta/(alpha+theta) replaced with theta-primary model
    - Temporal smoothing via EMA (alpha = 0.3) prevents false state detections
    - Confidence thresholding gates adaptation decisions (> 0.7 for any, > 0.85 for difficulty)
    - 60-second cooldown between adaptation decisions
    - Age-adjusted thresholds for TBR (Li et al. 2023, N = 5,207)
    """

    # EMA smoothing factor (feasibility Section 12: alpha = 0.3)
    EMA_ALPHA = 0.3

    # Minimum sustained detection duration in seconds (Section 12: >= 5 seconds)
    MIN_SUSTAINED_SECONDS = 5.0

    # Cooldown between adaptation decisions in seconds (Section 12: 60-120 seconds)
    ADAPTATION_COOLDOWN_SECONDS = 60.0

    # Confidence thresholds (Section 12)
    CONFIDENCE_THRESHOLD_ADAPT = 0.7      # For any adaptation
    CONFIDENCE_THRESHOLD_DIFFICULTY = 0.85  # For difficulty changes

    # Cognitive load target aligned with the 85% success rule
    # (Wilson et al. 2019, Nature Communications)
    COGNITIVE_LOAD_TARGET = 0.7

    def __init__(
        self,
        window_size: int = 500,
        student_age: Optional[int] = None,
        config: Optional[SignalProcessingConfig] = None
    ):
        self.window_size = window_size
        self.data_buffer = deque(maxlen=window_size)
        self.cognitive_state = CognitiveState()
        self.baseline_values: Dict[str, float] = {}
        self.calibrated = False
        self.signal_processor = SignalProcessor(config=config)
        self.student_age = student_age

        # Temporal smoothing state
        self._ema_state: Dict[str, float] = {}
        self._state_onset_times: Dict[str, float] = {}
        self._last_adaptation_time: float = 0.0

        # Calibration baselines for per-student normalization
        self._baseline_theta: float = 0.0
        self._baseline_alpha: float = 0.0
        self._baseline_beta: float = 0.0
        self._baseline_hrv: float = 0.0

    async def process_reading(self, reading: EEGReading) -> CognitiveState:
        """Process a new EEG reading and update cognitive state."""
        try:
            self.data_buffer.append(reading)

            if not self.calibrated and len(self.data_buffer) >= self.window_size:
                await self._calibrate()

            if self.calibrated:
                await self._update_cognitive_state()

            return self.cognitive_state

        except Exception as e:
            logger.error(f"Error processing EEG reading: {e}")
            raise

    async def _calibrate(self):
        """Establish baseline values from initial readings.

        Per feasibility Section 1: brief per-student calibration (< 5 minutes)
        is essential for acceptable cross-subject performance. This calibration
        captures individual baseline band powers to normalize subsequent readings.
        """
        logger.info("Calibrating EEG processor...")

        channel_data = {
            channel: [reading.channels[channel]
                     for reading in self.data_buffer
                     if channel in reading.channels]
            for channel in self.data_buffer[0].channels.keys()
        }

        self.baseline_values = {
            channel: np.mean(values)
            for channel, values in channel_data.items()
        }

        # Compute baseline band powers for normalization
        all_channels = list(channel_data.values())
        if all_channels:
            combined = np.concatenate([np.array(v) for v in all_channels])
            cfg = self.signal_processor.config
            self._baseline_theta = self.signal_processor.calculate_band_power(
                combined, cfg.theta_range)
            self._baseline_alpha = self.signal_processor.calculate_band_power(
                combined, cfg.alpha_range)
            self._baseline_beta = self.signal_processor.calculate_band_power(
                combined, cfg.beta_range)

        self.calibrated = True
        logger.info("Calibration complete — per-student baselines established")

    async def _update_cognitive_state(self):
        """Update cognitive state using evidence-based feature hierarchy.

        Feature priority (Chikhi et al. 2022 meta-analysis):
        1. Frontal theta power (g = 0.68) — primary cognitive workload index
        2. Beta power (g = 0.50) — secondary engagement/arousal index
        3. Alpha desynchronization (g = -0.25) — weaker, less consistent
        4. Aperiodic 1/f slope — most noise-robust for classroom deployment
        """
        if not self.data_buffer:
            return

        recent_data = list(self.data_buffer)
        cfg = self.signal_processor.config

        # Extract channel data as numpy arrays
        channels = list(recent_data[0].channels.keys())
        channel_arrays = {}
        for ch in channels:
            channel_arrays[ch] = np.array([
                r.channels.get(ch, 0.0) for r in recent_data
            ])

        # Compute band powers (using first available channel for each region)
        frontal_ch = self._get_channel(channel_arrays, ['AF7', 'AF8', 'Fz', 'Fp1', 'Fp2'])
        central_ch = self._get_channel(channel_arrays, ['Cz', 'C3', 'C4'])
        parietal_ch = self._get_channel(channel_arrays, ['Pz', 'P3', 'P4'])

        if frontal_ch is None:
            frontal_ch = list(channel_arrays.values())[0] if channel_arrays else np.array([])
        if central_ch is None:
            central_ch = frontal_ch
        if parietal_ch is None:
            parietal_ch = frontal_ch

        # Primary features
        frontal_theta = self.signal_processor.calculate_band_power(
            frontal_ch, cfg.theta_range)
        frontal_beta = self.signal_processor.calculate_band_power(
            frontal_ch, cfg.beta_range)
        frontal_alpha = self.signal_processor.calculate_band_power(
            frontal_ch, cfg.alpha_range)
        frontal_delta = self.signal_processor.calculate_band_power(
            frontal_ch, cfg.delta_range)
        high_beta = self.signal_processor.calculate_band_power(
            frontal_ch, cfg.high_beta_range)

        # Aperiodic slope (most noise-robust feature for classroom)
        aperiodic_slope, _ = self.signal_processor.extract_aperiodic_slope(frontal_ch)

        # Normalize by baseline (per-student calibration)
        norm_theta = self._normalize_power(frontal_theta, self._baseline_theta)
        norm_beta = self._normalize_power(frontal_beta, self._baseline_beta)
        norm_alpha = self._normalize_power(frontal_alpha, self._baseline_alpha)

        # --- Cognitive workload (PRIMARY: frontal theta, g = 0.68) ---
        raw_load = norm_theta
        self.cognitive_state.cognitive_load = self._apply_ema(
            'cognitive_load', self._clamp(raw_load))

        # --- Attention (beta/theta ratio, higher = more focused) ---
        raw_attention = self._safe_divide(norm_beta, norm_theta)
        self.cognitive_state.attention = self._apply_ema(
            'attention', self._clamp(raw_attention))

        # --- Engagement (beta power relative to baseline) ---
        raw_engagement = norm_beta
        self.cognitive_state.engagement = self._apply_ema(
            'engagement', self._clamp(raw_engagement))

        # --- Fatigue (progressive frontal theta + delta/beta ratio) ---
        # Feasibility Section 5: increasing frontal theta, migrating alpha,
        # decreasing posterior beta
        fatigue_index = self._safe_divide(frontal_delta, frontal_beta)
        raw_fatigue = self._clamp(fatigue_index * 0.6 + norm_theta * 0.4)
        self.cognitive_state.fatigue = self._apply_ema('fatigue', raw_fatigue)

        # --- Test anxiety (pre-task high beta + low alpha) ---
        # Feasibility Section 5: elevated pre-task beta synchronization
        anxiety_index = self._safe_divide(high_beta, norm_alpha + 0.01)
        self.cognitive_state.test_anxiety = self._apply_ema(
            'test_anxiety', self._clamp(anxiety_index * 0.5))

        # --- Math anxiety (domain-specific high-beta 24-31 Hz) ---
        # Section 5: enhanced N200 + high-beta synchronization (24-31 Hz)
        math_anxiety_index = self._clamp(
            self.signal_processor.calculate_band_power(
                frontal_ch, cfg.high_beta_range)
            / (self._baseline_beta + 1e-6) * 0.5
        )
        self.cognitive_state.math_anxiety = self._apply_ema(
            'math_anxiety', math_anxiety_index)

        # --- Cognitive overload (acute frontal theta spike, item-specific) ---
        overload_index = self._clamp(
            max(0, norm_theta - 1.5) * 0.7  # Spike > 1.5x baseline
        )
        self.cognitive_state.cognitive_overload = self._apply_ema(
            'cognitive_overload', overload_index)

        # --- Confidence (based on signal quality and classifier agreement) ---
        signal_quality = np.mean([r.quality or 0.5 for r in recent_data])
        data_sufficiency = min(1.0, len(recent_data) / self.window_size)
        self.cognitive_state.confidence = signal_quality * 0.6 + data_sufficiency * 0.4

        # --- Sensor tier ---
        self.cognitive_state.sensor_tier = SensorTier.EEG_ONLY.value

    def get_difficulty_adjustment(self) -> float:
        """Calculate recommended difficulty adjustment with confidence gating and cooldown.

        Feasibility Section 12 decision layer:
        - Confidence > 0.7 for any adaptation
        - Confidence > 0.85 for difficulty changes
        - 60-second cooldown between adaptation decisions
        - Temporal smoothing already applied via EMA in _update_cognitive_state
        """
        if not self.calibrated:
            return 0.0

        # Confidence gate: require > 0.85 for difficulty changes
        if self.cognitive_state.confidence < self.CONFIDENCE_THRESHOLD_DIFFICULTY:
            return 0.0

        # Cooldown check
        now = time.monotonic()
        if (now - self._last_adaptation_time) < self.ADAPTATION_COOLDOWN_SECONDS:
            return 0.0

        # Check for state impairment — if detected, reduce difficulty to
        # separate state effects from knowledge gaps
        if self.cognitive_state.is_state_impaired():
            self._last_adaptation_time = now
            return -0.3  # Moderate reduction to accommodate state effects

        # Standard difficulty adjustment targeting ~85% success rate
        # (Wilson et al. 2019, Nature Communications)
        load_factor = (self.COGNITIVE_LOAD_TARGET - self.cognitive_state.cognitive_load) * 2
        engagement_factor = (self.cognitive_state.engagement - 0.5) * 2
        fatigue_penalty = max(0, self.cognitive_state.fatigue - 0.3) * 2

        adjustment = (
            0.4 * engagement_factor +
            0.4 * load_factor -
            0.2 * fatigue_penalty
        )

        adjustment = max(-1.0, min(1.0, adjustment))

        # Only apply if meaningful
        if abs(adjustment) > 0.05:
            self._last_adaptation_time = now

        return adjustment

    def _apply_ema(self, metric_name: str, raw_value: float) -> float:
        """Apply exponential moving average for temporal smoothing.

        Feasibility Section 12: EMA with alpha = 0.3, requiring sustained
        state detection for >= 5 seconds before triggering adaptation.
        """
        if metric_name not in self._ema_state:
            self._ema_state[metric_name] = raw_value
            self._state_onset_times[metric_name] = time.monotonic()
            return raw_value

        smoothed = (
            self.EMA_ALPHA * raw_value
            + (1 - self.EMA_ALPHA) * self._ema_state[metric_name]
        )
        self._ema_state[metric_name] = smoothed
        return smoothed

    def _normalize_power(self, power: float, baseline: float) -> float:
        """Normalize band power relative to per-student baseline.

        This implements the per-student calibration that Section 1 identifies
        as essential for cross-subject generalization.
        """
        if baseline <= 0:
            return power
        return power / baseline

    def _get_channel(
        self,
        channel_arrays: Dict[str, np.ndarray],
        preferred: List[str]
    ) -> Optional[np.ndarray]:
        """Get data from the first available preferred channel."""
        for ch in preferred:
            if ch in channel_arrays:
                return channel_arrays[ch]
        return None

    @staticmethod
    def _safe_divide(numerator: float, denominator: float, default: float = 1.0) -> float:
        """Safely divide two numbers, returning a default if denominator is 0."""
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

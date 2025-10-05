import asyncio
import logging
from collections import deque
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np

from eeg_learning.core.cognitive_state import CognitiveState
from eeg_learning.data.models import BrainwaveType, EEGReading
from eeg_learning.utils.exceptions import ProcessingError
from eeg_learning.utils.signal_processing import SignalProcessor

logger = logging.getLogger(__name__)


class EEGProcessor:
    """Main class for processing EEG data and determining cognitive states"""

    def __init__(self, window_size: int = 500):
        self.window_size = window_size
        self.data_buffer = deque(maxlen=window_size)
        self.cognitive_state = CognitiveState()
        self.baseline_values: Dict[str, float] = {}
        self.calibrated = False
        self.signal_processor = SignalProcessor()
        self.primary_channel = "Fz"

    async def process_reading(self, reading: EEGReading) -> CognitiveState:
        """Process a new EEG reading and update cognitive state"""
        if reading is None:
            raise ProcessingError("Cannot process None reading")

        try:
            self.data_buffer.append(reading)

            if not self.calibrated and len(self.data_buffer) >= self.window_size:
                await self._calibrate()

            if self.calibrated:
                await self._update_cognitive_state()

            return self.cognitive_state

        except ProcessingError:
            raise
        except Exception as e:
            logger.error(f"Error processing EEG reading: {e}")
            raise ProcessingError(f"Failed to process reading: {e}")

    async def _calibrate(self):
        """Establish baseline values from initial readings"""
        logger.info("Calibrating EEG processor...")

        channel_data = {
            channel: [
                reading.channels[channel]
                for reading in self.data_buffer
                if channel in reading.channels
            ]
            for channel in self.data_buffer[0].channels.keys()
        }

        self.baseline_values = {
            channel: np.mean(values) for channel, values in channel_data.items()
        }

        self.calibrated = True
        logger.info("Calibration complete")

    async def _update_cognitive_state(self):
        """Update cognitive state based on recent readings"""
        if not self.data_buffer:
            return

        channel_data = self._extract_channel_data(self.primary_channel)

        # Calculate cognitive metrics using signal processor
        beta_power = self.signal_processor.calculate_band_power(
            channel_data, BrainwaveType.BETA.freq_range
        )
        theta_power = self.signal_processor.calculate_band_power(
            channel_data, BrainwaveType.THETA.freq_range
        )
        alpha_power = self.signal_processor.calculate_band_power(
            channel_data, BrainwaveType.ALPHA.freq_range
        )

        # Update cognitive state metrics
        self.cognitive_state.attention = self._safe_divide(beta_power, theta_power)
        self.cognitive_state.engagement = self._safe_divide(
            beta_power, alpha_power + theta_power
        )
        self.cognitive_state.cognitive_load = self._safe_divide(
            theta_power, alpha_power
        )

        # Calculate fatigue based on delta/beta ratio
        delta_power = self.signal_processor.calculate_band_power(
            channel_data, BrainwaveType.DELTA.freq_range
        )
        self.cognitive_state.fatigue = self._safe_divide(delta_power, beta_power)

    def _extract_channel_data(self, channel: str) -> np.ndarray:
        """Extract numeric data for a specific channel from the reading buffer"""
        data = []
        for reading in self.data_buffer:
            if channel in reading.channels:
                data.append(reading.channels[channel])
            else:
                if self.data_buffer and channel in self.data_buffer[0].channels:
                    data.append(0.0)

        return np.array(data)

    @staticmethod
    def _safe_divide(
        numerator: float, denominator: float, default: float = 1.0
    ) -> float:
        """Safely divide two numbers, returning a default if denominator is 0"""
        try:
            if denominator == 0:
                return default
            return numerator / denominator
        except Exception:
            return default

    def get_difficulty_adjustment(self) -> float:
        """Calculate recommended difficulty adjustment"""
        if not self.calibrated:
            return 0.0

        engagement_factor = (self.cognitive_state.engagement - 0.5) * 2
        load_factor = (0.7 - self.cognitive_state.cognitive_load) * 2
        fatigue_penalty = max(0, self.cognitive_state.fatigue - 0.3) * 2

        adjustment = 0.4 * engagement_factor + 0.4 * load_factor - 0.2 * fatigue_penalty

        return max(-1.0, min(1.0, adjustment))

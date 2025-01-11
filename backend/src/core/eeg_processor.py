from typing import List, Dict, Optional
import numpy as np
from collections import deque
import logging
from datetime import datetime
import asyncio

from ..utils.signal_processing import SignalProcessor
from .cognitive_state import CognitiveState
from ..data.models import EEGReading, BrainwaveType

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
        
    async def process_reading(self, reading: EEGReading) -> CognitiveState:
        """Process a new EEG reading and update cognitive state"""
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
        """Establish baseline values from initial readings"""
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
        
        self.calibrated = True
        logger.info("Calibration complete")
    
    async def _update_cognitive_state(self):
        """Update cognitive state based on recent readings"""
        if not self.data_buffer:
            return
        
        recent_data = list(self.data_buffer)
        
        # Calculate cognitive metrics using signal processor
        beta_power = self.signal_processor.calculate_band_power(
            recent_data, 
            BrainwaveType.BETA
        )
        theta_power = self.signal_processor.calculate_band_power(
            recent_data, 
            BrainwaveType.THETA
        )
        alpha_power = self.signal_processor.calculate_band_power(
            recent_data, 
            BrainwaveType.ALPHA
        )
        
        # Update cognitive state metrics
        self.cognitive_state.attention = self._safe_divide(beta_power, theta_power)
        self.cognitive_state.engagement = self._safe_divide(
            beta_power, 
            alpha_power + theta_power
        )
        self.cognitive_state.cognitive_load = self._safe_divide(
            theta_power,
            alpha_power
        )
        
        # Calculate fatigue based on delta/beta ratio
        delta_power = self.signal_processor.calculate_band_power(
            recent_data, 
            BrainwaveType.DELTA
        )
        self.cognitive_state.fatigue = self._safe_divide(delta_power, beta_power)
    
    @staticmethod
    def _safe_divide(numerator: float, denominator: float, default: float = 1.0) -> float:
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
        
        adjustment = (
            0.4 * engagement_factor +
            0.4 * load_factor -
            0.2 * fatigue_penalty
        )
        
        return max(-1.0, min(1.0, adjustment))
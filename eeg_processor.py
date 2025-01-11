from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional
import numpy as np
from collections import deque
import logging
from datetime import datetime
import asyncio

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BrainwaveType(Enum):
    """Different types of brainwaves and their frequency ranges"""
    DELTA = (0.5, 4)    # Deep sleep
    THETA = (4, 8)      # Drowsiness/meditation
    ALPHA = (8, 13)     # Relaxed awareness
    BETA = (13, 30)     # Active thinking
    GAMMA = (30, 100)   # High-level cognitive processing

@dataclass
class EEGReading:
    """Represents a single EEG reading with timestamp and channel data"""
    timestamp: datetime
    channels: Dict[str, float]
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)

class CognitiveState:
    """Represents the current cognitive state of the student"""
    def __init__(self):
        self.attention: float = 0.0
        self.engagement: float = 0.0
        self.cognitive_load: float = 0.0
        self.fatigue: float = 0.0
        
    def to_dict(self) -> Dict[str, float]:
        return {
            'attention': self.attention,
            'engagement': self.engagement,
            'cognitive_load': self.cognitive_load,
            'fatigue': self.fatigue
        }

class EEGProcessor:
    """Main class for processing EEG data and determining cognitive states"""
    
    def __init__(self, window_size: int = 500):
        self.window_size = window_size
        self.data_buffer = deque(maxlen=window_size)
        self.cognitive_state = CognitiveState()
        self.baseline_values: Dict[str, float] = {}
        self.calibrated = False
        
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
        
        # Calculate baseline values for each channel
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
        
        # Get the most recent window of data
        recent_data = list(self.data_buffer)
        
        # Calculate attention based on beta/theta ratio
        beta_power = self._calculate_band_power(recent_data, BrainwaveType.BETA)
        theta_power = self._calculate_band_power(recent_data, BrainwaveType.THETA)
        self.cognitive_state.attention = self._safe_divide(beta_power, theta_power)
        
        # Calculate engagement based on beta/(alpha + theta) ratio
        alpha_power = self._calculate_band_power(recent_data, BrainwaveType.ALPHA)
        self.cognitive_state.engagement = self._safe_divide(
            beta_power, 
            alpha_power + theta_power
        )
        
        # Calculate cognitive load based on theta/alpha ratio
        self.cognitive_state.cognitive_load = self._safe_divide(
            theta_power,
            alpha_power
        )
        
        # Calculate fatigue based on delta/beta ratio
        delta_power = self._calculate_band_power(recent_data, BrainwaveType.DELTA)
        self.cognitive_state.fatigue = self._safe_divide(delta_power, beta_power)
    
    def _calculate_band_power(self, readings: List[EEGReading], band: BrainwaveType) -> float:
        """Calculate the power in a specific frequency band"""
        # This is a simplified calculation - in practice you'd use proper signal processing
        try:
            # Extract relevant channel data for the band
            channel_data = np.array([
                reading.channels.get('Fz', 0)  # Using Fz channel as example
                for reading in readings
            ])
            
            # Apply bandpass filter (simplified)
            freq_min, freq_max = band.value
            filtered_data = self._bandpass_filter(channel_data, freq_min, freq_max)
            
            # Calculate power (simplified)
            return np.mean(filtered_data ** 2)
            
        except Exception as e:
            logger.error(f"Error calculating band power: {e}")
            return 0.0
    
    def _bandpass_filter(self, data: np.ndarray, freq_min: float, freq_max: float) -> np.ndarray:
        """Simple bandpass filter implementation"""
        # In practice, you'd use proper digital signal processing libraries
        # This is a placeholder implementation
        return data  # Return unfiltered data for now
    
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
        """
        Calculate the recommended difficulty adjustment based on cognitive state
        Returns a value between -1 (decrease difficulty) and 1 (increase difficulty)
        """
        if not self.calibrated:
            return 0.0
            
        # Consider multiple factors for difficulty adjustment
        engagement_factor = (self.cognitive_state.engagement - 0.5) * 2
        load_factor = (0.7 - self.cognitive_state.cognitive_load) * 2
        fatigue_penalty = max(0, self.cognitive_state.fatigue - 0.3) * 2
        
        # Combine factors with weights
        adjustment = (
            0.4 * engagement_factor +
            0.4 * load_factor -
            0.2 * fatigue_penalty
        )
        
        # Clamp the result between -1 and 1
        return max(-1.0, min(1.0, adjustment))

async def main():
    """Example usage of the EEG processor"""
    processor = EEGProcessor()
    
    # Simulate some EEG readings
    for i in range(600):
        # Create simulated reading
        reading = EEGReading(
            timestamp=datetime.now(),
            channels={
                'Fz': np.sin(i/10) + np.random.normal(0, 0.1),
                'Cz': np.cos(i/10) + np.random.normal(0, 0.1),
                'Pz': np.sin(i/15) + np.random.normal(0, 0.1)
            }
        )
        
        # Process the reading
        cognitive_state = await processor.process_reading(reading)
        
        # Every 100 readings, print the state and recommended difficulty adjustment
        if i % 100 == 0:
            logger.info(f"Cognitive State: {cognitive_state.to_dict()}")
            adjustment = processor.get_difficulty_adjustment()
            logger.info(f"Recommended difficulty adjustment: {adjustment:.2f}")
            
        # Simulate processing time
        await asyncio.sleep(0.01)

if __name__ == "__main__":
    asyncio.run(main()) 
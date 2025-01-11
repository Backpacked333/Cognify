from typing import List, Dict, Optional
import numpy as np
from ..data.models import BrainwaveType, EEGReading
from ..utils.signal_processing import SignalProcessor

class BrainwaveAnalyzer:
    """Analyzes brainwave patterns and extracts relevant features"""
    
    def __init__(self, sampling_rate: float = 250.0):
        self.signal_processor = SignalProcessor(sampling_rate=sampling_rate)
        
    def analyze_brainwaves(
        self,
        readings: List[EEGReading],
        channels: Optional[List[str]] = None
    ) -> Dict[BrainwaveType, float]:
        """
        Analyze brainwave patterns in the given readings
        
        Args:
            readings: List of EEG readings to analyze
            channels: Optional list of channels to analyze
            
        Returns:
            Dictionary mapping brainwave types to their relative powers
        """
        if not readings:
            return {wave_type: 0.0 for wave_type in BrainwaveType}
            
        channels = channels or list(readings[0].channels.keys())
        powers = {}
        
        for wave_type in BrainwaveType:
            wave_power = 0.0
            for channel in channels:
                channel_data = np.array([
                    reading.channels.get(channel, 0.0) 
                    for reading in readings
                ])
                wave_power += self.signal_processor.calculate_band_power(
                    channel_data,
                    wave_type.freq_range
                )
            powers[wave_type] = wave_power / len(channels)
            
        return powers 
import asyncio
import logging
from pathlib import Path
from datetime import datetime
import numpy as np
import mne
from mne.time_frequency import psd_welch
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from typing import Dict, List, Optional
import pandas as pd

from backend.device.device_manager import DeviceManager
from backend.core.eeg_processor import EEGProcessor
from backend.utils.logging_config import setup_logging
from eeg_learning.data.models import EEGReading, BrainwaveType
from eeg_learning.monitoring.real_time_analyzer import RealTimeAnalyzer
from eeg_learning.monitoring.visualization import BrainActivityVisualizer
from eeg_learning.data.cache import RedisCache

class RealTimeMonitor:
    def __init__(
        self,
        buffer_duration: float = 30.0,  # 30 seconds of data
        sampling_rate: float = 250.0,
        cache_enabled: bool = True
    ):
        self.buffer_duration = buffer_duration
        self.sampling_rate = sampling_rate
        self.buffer_size = int(buffer_duration * sampling_rate)
        self.analyzer = RealTimeAnalyzer(sampling_rate=sampling_rate)
        self.visualizer = BrainActivityVisualizer()
        self.cache = RedisCache() if cache_enabled else None
        
        # Initialize data buffers
        self.eeg_buffer = pd.DataFrame()
        self.cognitive_states = []
        self.spectral_data = {}
        
        # Setup visualization
        self.setup_plots()
        
    def setup_plots(self):
        """Initialize visualization plots"""
        self.fig = plt.figure(figsize=(15, 10))
        gs = self.fig.add_gridspec(3, 2)
        
        # Raw EEG signals
        self.ax_raw = self.fig.add_subplot(gs[0, :])
        self.ax_raw.set_title('Raw EEG Signals')
        
        # Spectral power
        self.ax_spectral = self.fig.add_subplot(gs[1, 0])
        self.ax_spectral.set_title('Spectral Power')
        
        # Cognitive metrics
        self.ax_cognitive = self.fig.add_subplot(gs[1, 1])
        self.ax_cognitive.set_title('Cognitive Metrics')
        
        # Brain map
        self.ax_brain = self.fig.add_subplot(gs[2, :])
        self.ax_brain.set_title('Brain Activity Map')
        
        plt.tight_layout()
        
    async def start_monitoring(self):
        """Start real-time EEG monitoring"""
        device_manager = DeviceManager()
        eeg_processor = EEGProcessor()
        
        try:
            device = await device_manager.connect_device("mock")
            logger.info("Connected to EEG device")
            
            async for reading in device.stream():
                # Process EEG reading
                cognitive_state = await eeg_processor.process_reading(reading)
                
                # Update data buffers
                await self.update_buffers(reading, cognitive_state)
                
                # Analyze spectral data
                await self.analyze_spectral_data()
                
                # Update visualization
                self.update_plots()
                
                # Cache data if enabled
                if self.cache:
                    await self.cache.store_reading(reading)
                    await self.cache.store_cognitive_state(cognitive_state)
                
        except Exception as e:
            logger.error(f"Monitoring error: {e}", exc_info=True)
        finally:
            await device_manager.disconnect_device()
            
    async def update_buffers(self, reading: EEGReading, cognitive_state):
        """Update data buffers with new readings"""
        # Update EEG buffer
        new_data = pd.DataFrame({
            'timestamp': [reading.timestamp],
            **reading.channels
        })
        self.eeg_buffer = pd.concat([self.eeg_buffer, new_data]).tail(self.buffer_size)
        
        # Update cognitive states
        self.cognitive_states.append({
            'timestamp': reading.timestamp,
            **cognitive_state.to_dict()
        })
        self.cognitive_states = self.cognitive_states[-self.buffer_size:]
        
    async def analyze_spectral_data(self):
        """Analyze spectral components of EEG data"""
        if len(self.eeg_buffer) < self.sampling_rate:  # Need at least 1 second of data
            return
            
        for channel in self.eeg_buffer.columns[1:]:  # Skip timestamp column
            data = self.eeg_buffer[channel].values
            freqs, psd = self.analyzer.compute_psd(data)
            
            # Store spectral data
            self.spectral_data[channel] = {
                'freqs': freqs,
                'psd': psd,
                'band_powers': self.analyzer.compute_band_powers(psd, freqs)
            }
            
    def update_plots(self):
        """Update all visualization plots"""
        self.visualizer.plot_raw_eeg(
            self.ax_raw,
            self.eeg_buffer,
            self.sampling_rate
        )
        
        self.visualizer.plot_spectral_power(
            self.ax_spectral,
            self.spectral_data
        )
        
        self.visualizer.plot_cognitive_metrics(
            self.ax_cognitive,
            self.cognitive_states
        )
        
        self.visualizer.plot_brain_map(
            self.ax_brain,
            self.spectral_data
        )
        
        plt.draw()
        plt.pause(0.01)

async def main():
    # Setup logging
    setup_logging(Path("logs"), level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Create and start monitor
    monitor = RealTimeMonitor()
    await monitor.start_monitoring()

if __name__ == "__main__":
    asyncio.run(main()) 
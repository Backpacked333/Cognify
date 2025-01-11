from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, Optional
import asyncio
from ..data.models import EEGReading
from datetime import datetime

class DeviceInterface(ABC):
    """Abstract base class for EEG device interfaces"""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection with the device"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the device"""
        pass
    
    @abstractmethod
    async def stream(self) -> AsyncIterator[EEGReading]:
        """Stream EEG readings from the device"""
        pass
    
    @abstractmethod
    async def get_device_info(self) -> Dict[str, str]:
        """Get device information"""
        pass
    
    @abstractmethod
    async def check_signal_quality(self) -> Dict[str, float]:
        """Check signal quality for each channel"""
        pass

class MockEEGDevice(DeviceInterface):
    """Mock EEG device for testing and development"""
    
    def __init__(self, sampling_rate: float = 250.0):
        self.sampling_rate = sampling_rate
        self.connected = False
        self.channels = ['Fz', 'Cz', 'Pz']
        
    async def connect(self) -> bool:
        self.connected = True
        return True
        
    async def disconnect(self) -> None:
        self.connected = False
        
    async def stream(self) -> AsyncIterator[EEGReading]:
        """Generate mock EEG readings"""
        import numpy as np
        
        if not self.connected:
            raise RuntimeError("Device not connected")
            
        while self.connected:
            # Generate mock data
            channels = {
                channel: np.sin(datetime.now().timestamp() * 2 * np.pi) + np.random.normal(0, 0.1)
                for channel in self.channels
            }
            
            reading = EEGReading(
                id=None,  # Will be auto-generated
                timestamp=datetime.now(),
                channels=channels,
                quality=0.95
            )
            
            yield reading
            await asyncio.sleep(1 / self.sampling_rate)
            
    async def get_device_info(self) -> Dict[str, str]:
        return {
            'name': 'Mock EEG Device',
            'manufacturer': 'Test Corp',
            'model': 'Mock-2000',
            'serial_number': 'MOCK-123',
            'firmware_version': '1.0.0'
        }
        
    async def check_signal_quality(self) -> Dict[str, float]:
        return {channel: 0.95 for channel in self.channels} 
from typing import Dict, Optional, Type
from .device_interface import DeviceInterface, MockEEGDevice
import logging

logger = logging.getLogger(__name__)

class DeviceManager:
    """Manages EEG device connections and interfaces"""
    
    def __init__(self):
        self.available_devices: Dict[str, Type[DeviceInterface]] = {
            'mock': MockEEGDevice
        }
        self.active_device: Optional[DeviceInterface] = None
        
    async def connect_device(self, device_type: str, **kwargs) -> DeviceInterface:
        """
        Connect to a specific type of EEG device
        
        Args:
            device_type: Type of device to connect to
            **kwargs: Additional device-specific parameters
            
        Returns:
            Connected device interface
        """
        if device_type not in self.available_devices:
            raise ValueError(f"Unsupported device type: {device_type}")
            
        if self.active_device:
            await self.disconnect_device()
            
        device_class = self.available_devices[device_type]
        device = device_class(**kwargs)
        
        try:
            connected = await device.connect()
            if not connected:
                raise RuntimeError(f"Failed to connect to {device_type} device")
                
            self.active_device = device
            logger.info(f"Successfully connected to {device_type} device")
            return device
            
        except Exception as e:
            logger.error(f"Error connecting to device: {e}")
            raise
            
    async def disconnect_device(self) -> None:
        """Disconnect the currently active device"""
        if self.active_device:
            try:
                await self.active_device.disconnect()
                logger.info("Device disconnected successfully")
            except Exception as e:
                logger.error(f"Error disconnecting device: {e}")
            finally:
                self.active_device = None 
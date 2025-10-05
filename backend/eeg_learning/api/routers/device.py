from typing import Dict

from fastapi import APIRouter, Depends, HTTPException

from eeg_learning.api.dependencies import (get_current_user,
                                           get_device_manager,
                                           get_eeg_processor)
from eeg_learning.core.eeg_processor import EEGProcessor
from eeg_learning.device.device_manager import DeviceManager

router = APIRouter(tags=["device"])


@router.post("/connect/{device_type}")
async def connect_device(
    device_type: str,
    device_manager: DeviceManager = Depends(get_device_manager),
    current_user: dict = Depends(get_current_user),
) -> Dict[str, str]:
    """Connect to an EEG device"""
    try:
        device = await device_manager.connect_device(device_type)
        return {
            "status": "connected",
            "device_type": device_type,
            "message": f"Successfully connected to {device_type} device",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_device_status(
    device_manager: DeviceManager = Depends(get_device_manager),
) -> Dict:
    """Get current device connection status"""
    if device_manager.active_device is None:
        return {"connected": False, "device_info": None, "signal_quality": None}

    try:
        device_info = await device_manager.active_device.get_device_info()
        signal_quality = await device_manager.active_device.check_signal_quality()

        return {
            "connected": True,
            "device_info": device_info,
            "signal_quality": signal_quality,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/disconnect")
async def disconnect_device(
    device_manager: DeviceManager = Depends(get_device_manager),
    current_user: dict = Depends(get_current_user),
) -> Dict[str, str]:
    """Disconnect from current EEG device"""
    try:
        await device_manager.disconnect_device()
        return {
            "status": "disconnected",
            "message": "Successfully disconnected from device",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/signal-quality")
async def get_signal_quality(
    device_manager: DeviceManager = Depends(get_device_manager),
) -> Dict:
    """Get signal quality metrics for all channels"""
    if device_manager.active_device is None:
        raise HTTPException(status_code=400, detail="No device connected")

    try:
        signal_quality = await device_manager.active_device.check_signal_quality()
        return {"quality": signal_quality}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

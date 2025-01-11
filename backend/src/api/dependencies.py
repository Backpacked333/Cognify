"""
API dependencies module.
Provides dependency injection for database, device management, and EEG processing.
"""
from typing import AsyncGenerator, Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from core.config import Settings, get_settings
from core.eeg_processor import EEGProcessor
from device.device_manager import DeviceManager
from data.database import AsyncDatabase
from data.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_db(
    settings: Settings = Depends(get_settings)
) -> AsyncGenerator[AsyncDatabase, None]:
    """
    Database dependency that ensures proper connection management.
    
    Args:
        settings: Application settings
        
    Yields:
        AsyncDatabase: Database connection
    """
    db = AsyncDatabase(settings.database_url)
    try:
        await db.connect()
        yield db
    finally:
        await db.disconnect()

def get_device_manager(
    settings: Settings = Depends(get_settings)
) -> DeviceManager:
    """
    Device manager dependency.
    
    Args:
        settings: Application settings
        
    Returns:
        DeviceManager: Configured device manager instance
    """
    return DeviceManager(settings=settings)

def get_eeg_processor(
    settings: Settings = Depends(get_settings)
) -> EEGProcessor:
    """
    EEG processor dependency.
    
    Args:
        settings: Application settings
        
    Returns:
        EEGProcessor: Configured EEG processor instance
    """
    return EEGProcessor(settings=settings)

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncDatabase = Depends(get_db)
) -> User:
    """
    Get current authenticated user.
    
    Args:
        token: JWT token
        db: Database connection
        
    Returns:
        User: Current user
        
    Raises:
        HTTPException: If authentication fails
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        user = await db.get_user_by_token(token)
        if user is None:
            raise credentials_exception
        return user
    except Exception as e:
        raise credentials_exception from e

async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)]
) -> User:
    """
    Get current active user.
    
    Args:
        current_user: Authenticated user
        
    Returns:
        User: Active user
        
    Raises:
        HTTPException: If user is inactive
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user 
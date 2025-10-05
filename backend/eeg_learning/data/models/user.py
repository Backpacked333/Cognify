"""
User-related database models.
"""
from sqlalchemy import JSON, Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .base import Base


class User(Base):
    """User model for database."""

    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

    # Relationships
    sessions = relationship("Session", back_populates="user")
    device_preferences = relationship("DevicePreference", back_populates="user")


class DevicePreference(Base):
    """User device preferences."""

    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    device_type = Column(String, nullable=False)
    settings = Column(JSON, nullable=False, default={})

    # Relationships
    user = relationship("User", back_populates="device_preferences")

"""
Session-related database models for storing EEG data and test results.
"""
from sqlalchemy import (JSON, Column, DateTime, Float, ForeignKey, Integer,
                        String)
from sqlalchemy.orm import relationship

from .base import Base


class Session(Base):
    """EEG recording session model."""

    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    device_type = Column(String, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    session_metadata = Column(JSON, nullable=False, default={})

    # Relationships
    user = relationship("User", back_populates="sessions")
    readings = relationship("EEGReading", back_populates="session")
    cognitive_states = relationship("CognitiveState", back_populates="session")


class EEGReading(Base):
    """Individual EEG reading model."""

    session_id = Column(Integer, ForeignKey("session.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    channel_data = Column(JSON, nullable=False)  # Store channel readings
    signal_quality = Column(Float)

    # Relationships
    session = relationship("Session", back_populates="readings")


class CognitiveState(Base):
    """Cognitive state measurements model."""

    session_id = Column(Integer, ForeignKey("session.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    attention = Column(Float, nullable=False)
    engagement = Column(Float, nullable=False)
    cognitive_load = Column(Float, nullable=False)
    fatigue = Column(Float, nullable=False)

    # Relationships
    session = relationship("Session", back_populates="cognitive_states")

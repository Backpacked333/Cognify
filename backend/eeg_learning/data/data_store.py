import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from eeg_learning.data.models import (Base, EEGReading, Student, TestQuestion,
                                      TestSession)
from eeg_learning.utils.exceptions import StorageError

logger = logging.getLogger(__name__)


class DataStore:
    """Handles data persistence and retrieval"""

    def __init__(self, database_url: str):
        self.engine = create_async_engine(database_url, echo=True)
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def initialize(self):
        """Initialize database tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def store_eeg_reading(self, reading: EEGReading) -> None:
        """Store an EEG reading in the database"""
        async with self.async_session() as session:
            try:
                session.add(reading)
                await session.commit()
            except Exception as e:
                await session.rollback()
                raise StorageError(f"Failed to store EEG reading: {e}")

    async def store_test_session(self, session: TestSession) -> None:
        """Store a test session with its results"""
        async with self.async_session() as session:
            try:
                session.add(session)
                await session.commit()
            except Exception as e:
                await session.rollback()
                raise StorageError(f"Failed to store test session: {e}")

    async def get_student_sessions(
        self,
        student_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[TestSession]:
        """Retrieve test sessions for a student within date range"""
        async with self.async_session() as session:
            try:
                query = select(TestSession).where(TestSession.student_id == student_id)

                if start_date:
                    query = query.where(TestSession.start_time >= start_date)
                if end_date:
                    query = query.where(TestSession.end_time <= end_date)

                result = await session.execute(query)
                return result.scalars().all()

            except Exception as e:
                raise StorageError(f"Failed to retrieve student sessions: {e}")

    async def get_student_progress(self, student_id: str) -> Dict[str, Any]:
        """Calculate student progress metrics"""
        async with self.async_session() as session:
            try:
                # Get all completed sessions
                query = select(TestSession).where(
                    TestSession.student_id == student_id,
                    TestSession.end_time.isnot(None),
                )
                result = await session.execute(query)
                sessions = result.scalars().all()

                # Calculate metrics
                total_sessions = len(sessions)
                avg_score = (
                    sum(s.final_score or 0 for s in sessions) / total_sessions
                    if total_sessions
                    else 0
                )
                avg_difficulty = (
                    sum(
                        sum(
                            state.get("cognitive_load", 0)
                            for state in s.cognitive_states
                        )
                        / len(s.cognitive_states)
                        for s in sessions
                        if s.cognitive_states
                    )
                    / total_sessions
                    if total_sessions
                    else 0
                )

                return {
                    "total_sessions": total_sessions,
                    "average_score": avg_score,
                    "average_difficulty": avg_difficulty,
                    "last_session_date": max(s.end_time for s in sessions)
                    if sessions
                    else None,
                }

            except Exception as e:
                raise StorageError(f"Failed to calculate student progress: {e}")

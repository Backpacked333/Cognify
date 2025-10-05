"""
Database connection and session management.
Provides async database connection handling with SQLAlchemy.
"""
import logging
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import (AsyncEngine, AsyncSession,
                                    async_sessionmaker, create_async_engine)
from sqlalchemy.pool import NullPool

from eeg_learning.data.models.base import Base

logger = logging.getLogger(__name__)


class AsyncDatabase:
    """Async database connection manager"""

    def __init__(self, database_url: str, echo: bool = False):
        self.database_url = database_url
        self.echo = echo
        self.engine: Optional[AsyncEngine] = None
        self.session_factory: Optional[async_sessionmaker[AsyncSession]] = None

    async def connect(self) -> None:
        """Initialize database connection"""
        if self.engine is not None:
            logger.warning("Database already connected")
            return

        self.engine = create_async_engine(
            self.database_url,
            echo=self.echo,
            poolclass=NullPool,
        )

        self.session_factory = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

        logger.info("Database connected successfully")

    async def disconnect(self) -> None:
        """Close database connection"""
        if self.engine is None:
            logger.warning("Database not connected")
            return

        await self.engine.dispose()
        self.engine = None
        self.session_factory = None

        logger.info("Database disconnected")

    async def create_tables(self) -> None:
        """Create all database tables"""
        if self.engine is None:
            raise RuntimeError("Database not connected")

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        logger.info("Database tables created")

    async def drop_tables(self) -> None:
        """Drop all database tables"""
        if self.engine is None:
            raise RuntimeError("Database not connected")

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

        logger.info("Database tables dropped")

    def get_session(self) -> AsyncSession:
        """Get a new database session"""
        if self.session_factory is None:
            raise RuntimeError("Database not connected")

        return self.session_factory()

    async def get_user_by_token(self, token: str):
        """Get user by JWT token - placeholder implementation"""
        from jose import JWTError, jwt

        from eeg_learning.core.config import get_settings

        settings = get_settings()

        try:
            payload = jwt.decode(
                token, settings.secret_key, algorithms=[settings.algorithm]
            )
            user_id = payload.get("user_id")
            username = payload.get("sub")

            if username is None or user_id is None:
                return None

            return {"user_id": user_id, "username": username, "is_active": True}
        except JWTError:
            return None


async def get_db_session(database_url: str) -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get database session.

    Args:
        database_url: Database connection URL

    Yields:
        AsyncSession: Database session
    """
    db = AsyncDatabase(database_url)
    await db.connect()

    try:
        async with db.get_session() as session:
            yield session
    finally:
        await db.disconnect()

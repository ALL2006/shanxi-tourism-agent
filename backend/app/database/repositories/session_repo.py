"""
仓储层 - Session仓储
封装会话数据访问逻辑
"""
from datetime import datetime, timedelta
from typing import List, Optional
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import Session as SessionModel


class SessionRepository:
    """会话仓储"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        user_id: Optional[str] = None,
        user_type: str = "tourist",
        expires_hours: int = 24
    ) -> SessionModel:
        """
        创建新会话

        Args:
            user_id: 用户ID
            user_type: 用户类型
            expires_hours: 过期时间（小时）

        Returns:
            SessionModel: 创建的会话模型
        """
        session_id = str(uuid4())
        expires_at = datetime.now() + timedelta(hours=expires_hours)

        session = SessionModel(
            id=session_id,
            user_id=user_id,
            user_type=user_type,
            expires_at=expires_at
        )

        self.db.add(session)
        await self.db.flush()
        return session

    async def get_by_id(self, session_id: str) -> Optional[SessionModel]:
        """根据ID获取会话"""
        result = await self.db.execute(
            select(SessionModel).where(SessionModel.id == session_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: str, limit: int = 10) -> List[SessionModel]:
        """获取用户的所有会话"""
        result = await self.db.execute(
            select(SessionModel)
            .where(SessionModel.user_id == user_id)
            .order_by(SessionModel.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update(self, session_id: str, **kwargs) -> Optional[SessionModel]:
        """更新会话"""
        session = await self.get_by_id(session_id)
        if session:
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            session.updated_at = datetime.now()
            await self.db.flush()
        return session

    async def delete(self, session_id: str) -> bool:
        """删除会话"""
        session = await self.get_by_id(session_id)
        if session:
            await self.db.delete(session)
            await self.db.flush()
            return True
        return False

    async def is_expired(self, session_id: str) -> bool:
        """检查会话是否过期"""
        session = await self.get_by_id(session_id)
        if not session:
            return True
        if session.expires_at and session.expires_at < datetime.now():
            return True
        return False

    async def clean_expired(self, older_than_hours: int = 48) -> int:
        """
        清理过期会话

        Args:
            older_than_hours: 清理多少小时前的过期会话

        Returns:
            int: 删除的数量
        """
        cutoff_time = datetime.now() - timedelta(hours=older_than_hours)

        result = await self.db.execute(
            select(SessionModel).where(
                SessionModel.expires_at < cutoff_time
            )
        )
        expired_sessions = result.scalars().all()

        count = 0
        for session in expired_sessions:
            await self.db.delete(session)
            count += 1

        await self.db.flush()
        return count

    async def extend(self, session_id: str, hours: int = 24) -> Optional[SessionModel]:
        """延长会话有效期"""
        session = await self.get_by_id(session_id)
        if session:
            session.expires_at = datetime.now() + timedelta(hours=hours)
            session.updated_at = datetime.now()
            await self.db.flush()
        return session

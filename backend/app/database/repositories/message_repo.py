"""
仓储层 - Message仓储
封装消息数据访问逻辑
"""
from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import Message as MessageModel


class MessageRepository:
    """消息仓储"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[dict] = None
    ) -> MessageModel:
        """
        创建新消息

        Args:
            session_id: 会话ID
            role: 角色（user, assistant, system）
            content: 消息内容
            metadata: 元数据

        Returns:
            MessageModel: 创建的消息模型
        """
        message = MessageModel(
            id=str(uuid4()),
            session_id=session_id,
            role=role,
            content=content,
            metadata=metadata or {}
        )

        self.db.add(message)
        await self.db.flush()
        return message

    async def get_by_id(self, message_id: str) -> Optional[MessageModel]:
        """根据ID获取消息"""
        result = await self.db.execute(
            select(MessageModel).where(MessageModel.id == message_id)
        )
        return result.scalar_one_or_none()

    async def get_by_session(
        self,
        session_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> List[MessageModel]:
        """获取会话的所有消息"""
        result = await self.db.execute(
            select(MessageModel)
            .where(MessageModel.session_id == session_id)
            .order_by(MessageModel.created_at.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_history_dict(
        self,
        session_id: str,
        limit: int = 20
    ) -> List[dict]:
        """
        获取会话历史（字典格式，用于LLM）

        Args:
            session_id: 会话ID
            limit: 最大返回数量

        Returns:
            List[dict]: 历史消息列表 [{"role": "user", "content": "..."}, ...]
        """
        messages = await self.get_by_session(session_id, limit=limit)

        # 取最近的limit条消息
        if len(messages) > limit:
            messages = messages[-limit:]

        return [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

    async def delete_by_session(self, session_id: str) -> int:
        """删除会话的所有消息"""
        result = await self.db.execute(
            delete(MessageModel).where(MessageModel.session_id == session_id)
        )
        count = result.rowcount
        await self.db.flush()
        return count

    async def delete(self, message_id: str) -> bool:
        """删除单条消息"""
        result = await self.db.execute(
            delete(MessageModel).where(MessageModel.id == message_id)
        )
        count = result.rowcount
        await self.db.flush()
        return count > 0

    async def count_by_session(self, session_id: str) -> int:
        """统计会话的消息数量"""
        from sqlalchemy import func

        result = await self.db.execute(
            select(func.count(MessageModel.id))
            .where(MessageModel.session_id == session_id)
        )
        return result.scalar() or 0

    async def get_last_message(
        self,
        session_id: str,
        role: Optional[str] = None
    ) -> Optional[MessageModel]:
        """
        获取会话的最后一条消息

        Args:
            session_id: 会话ID
            role: 可选的角色过滤

        Returns:
            MessageModel: 最后一条消息
        """
        query = (
            select(MessageModel)
            .where(MessageModel.session_id == session_id)
            .order_by(MessageModel.created_at.desc())
        )

        if role:
            query = query.where(MessageModel.role == role)

        result = await self.db.limit(1)
        return result.scalar_one_or_none()

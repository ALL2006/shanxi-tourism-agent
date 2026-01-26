"""
会话历史管理器
支持数据库持久化存储
"""
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class SessionMessage:
    """会话消息"""

    def __init__(
        self,
        role: str,  # "user" 或 "assistant"
        content: str,
        timestamp: Optional[datetime] = None
    ):
        self.role = role
        self.content = content
        self.timestamp = timestamp or datetime.now()

    def to_dict(self) -> dict:
        """转换为字典格式（用于LLM API）"""
        return {
            "role": self.role,
            "content": self.content
        }


class SessionHistory:
    """会话历史"""

    def __init__(
        self,
        session_id: str,
        max_messages: int = 20,
        max_hours: int = 24
    ):
        self.session_id = session_id
        self.messages: List[SessionMessage] = []
        self.max_messages = max_messages  # 最大保留消息数
        self.max_hours = max_hours  # 最大保留时长（小时）
        self.created_at = datetime.now()
        self.last_updated = datetime.now()

    def add_message(self, role: str, content: str) -> None:
        """添加消息到历史"""
        message = SessionMessage(role, content)
        self.messages.append(message)
        self.last_updated = datetime.now()

        # 超过最大消息数时，删除最旧的消息（保留system消息如果存在）
        if len(self.messages) > self.max_messages:
            # 检查第一条是否是system消息
            if self.messages and self.messages[0].role == "system":
                # 保留system消息，删除第二条
                if len(self.messages) > 1:
                    self.messages.pop(1)
            else:
                self.messages.pop(0)

    def get_history(self, include_system: bool = False) -> List[dict]:
        """获取历史记录（用于LLM API）"""
        history = []

        for msg in self.messages:
            # 默认不包含system消息（因为会在prompt中单独设置）
            if not include_system and msg.role == "system":
                continue
            history.append(msg.to_dict())

        return history

    def get_llm_history(self) -> List[dict]:
        """获取用于LLM的格式化历史"""
        return self.get_history(include_system=False)

    def clear_old_messages(self) -> None:
        """清理过期的消息"""
        now = datetime.now()
        cutoff_time = now.timestamp() - (self.max_hours * 3600)

        # 保留最近的消息
        self.messages = [
            m for m in self.messages
            if m.timestamp.timestamp() > cutoff_time
        ]

    def is_expired(self) -> bool:
        """检查会话是否过期"""
        now = datetime.now()
        hours_since_update = (now - self.last_updated).total_seconds() / 3600
        return hours_since_update > self.max_hours

    def clear(self) -> None:
        """清空会话历史"""
        self.messages.clear()
        self.last_updated = datetime.now()


class SessionManager:
    """
    会话管理器（支持数据库持久化）

    管理多个会话的历史记录，支持内存缓存和数据库存储
    """

    def __init__(
        self,
        max_sessions: int = 1000,
        max_messages_per_session: int = 20,
        max_session_hours: int = 24,
        cleanup_interval: int = 300,  # 清理间隔（秒）
        use_database: bool = True  # 是否使用数据库
    ):
        self.sessions: Dict[str, SessionHistory] = {}
        self.max_sessions = max_sessions
        self.max_messages = max_messages_per_session
        self.max_hours = max_session_hours
        self.cleanup_interval = cleanup_interval
        self.use_database = use_database
        self._cleanup_task = None
        self._db = None  # 数据库会话

    async def _get_db(self):
        """获取数据库连接"""
        if not self.use_database:
            return None
        try:
            from app.database.database import async_session_maker
            return async_session_maker()
        except ImportError:
            logger.warning("Database not available, using memory-only mode")
            self.use_database = False
            return None

    async def start_cleanup_task(self):
        """启动定期清理任务"""
        async def cleanup():
            while True:
                await asyncio.sleep(self.cleanup_interval)
                await self.cleanup_expired()

        self._cleanup_task = asyncio.create_task(cleanup())

    def stop_cleanup_task(self):
        """停止清理任务"""
        if self._cleanup_task:
            self._cleanup_task.cancel()

    async def get_or_create_session(
        self,
        session_id: str,
        user_id: Optional[str] = None,
        user_type: str = "tourist"
    ) -> SessionHistory:
        """获取或创建会话（从数据库加载或创建新会话）"""
        # 检查内存缓存
        if session_id in self.sessions:
            return self.sessions[session_id]

        # 尝试从数据库加载
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import SessionRepository
                    repo = SessionRepository(db)

                    # 检查会话是否存在且未过期
                    session_model = await repo.get_by_id(session_id)
                    if session_model and not await repo.is_expired(session_id):
                        # 加载历史消息
                        from app.database.repositories import MessageRepository
                        msg_repo = MessageRepository(db)
                        messages = await msg_repo.get_history_dict(session_id, limit=self.max_messages)

                        # 创建内存会话对象
                        history = SessionHistory(
                            session_id=session_id,
                            max_messages=self.max_messages,
                            max_hours=self.max_hours
                        )
                        for msg in messages:
                            history.add_message(msg["role"], msg["content"])

                        self.sessions[session_id] = history
                        await db.close()
                        return history
                except Exception as e:
                    logger.error(f"Failed to load session from database: {e}")
                finally:
                    await db.close()

        # 会话数超限时，删除最旧的会话
        if len(self.sessions) >= self.max_sessions:
            oldest_id = min(
                self.sessions.keys(),
                key=lambda sid: self.sessions[sid].created_at
            )
            del self.sessions[oldest_id]

        # 创建新会话
        history = SessionHistory(
            session_id=session_id,
            max_messages=self.max_messages,
            max_hours=self.max_hours
        )
        self.sessions[session_id] = history

        # 保存到数据库
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import SessionRepository
                    repo = SessionRepository(db)
                    await repo.create(
                        user_id=user_id,
                        user_type=user_type,
                        expires_hours=self.max_hours
                    )
                    await db.commit()
                except Exception as e:
                    logger.error(f"Failed to save session to database: {e}")
                finally:
                    await db.close()

        return history

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> None:
        """添加消息到会话（同时保存到数据库）"""
        # 添加到内存
        session = await self.get_or_create_session(session_id)
        session.add_message(role, content)

        # 保存到数据库
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import MessageRepository
                    msg_repo = MessageRepository(db)
                    await msg_repo.create(
                        session_id=session_id,
                        role=role,
                        content=content
                    )
                    await db.commit()
                except Exception as e:
                    logger.error(f"Failed to save message to database: {e}")
                finally:
                    await db.close()

    async def get_history(self, session_id: str) -> List[dict]:
        """获取会话历史"""
        session = await self.get_or_create_session(session_id)
        session.clear_old_messages()  # 清理过期消息

        return session.get_llm_history()

    async def clear_session(self, session_id: str) -> bool:
        """清空指定会话"""
        # 清空内存
        if session_id in self.sessions:
            self.sessions[session_id].clear()

        # 清空数据库
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import MessageRepository
                    msg_repo = MessageRepository(db)
                    await msg_repo.delete_by_session(session_id)
                    await db.commit()
                except Exception as e:
                    logger.error(f"Failed to clear session from database: {e}")
                finally:
                    await db.close()

        return True

    async def delete_session(self, session_id: str) -> bool:
        """删除指定会话"""
        # 删除内存
        deleted = False
        if session_id in self.sessions:
            del self.sessions[session_id]
            deleted = True

        # 删除数据库
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import SessionRepository, MessageRepository
                    session_repo = SessionRepository(db)
                    msg_repo = MessageRepository(db)

                    await msg_repo.delete_by_session(session_id)
                    await session_repo.delete(session_id)
                    await db.commit()
                    deleted = True
                except Exception as e:
                    logger.error(f"Failed to delete session from database: {e}")
                finally:
                    await db.close()

        return deleted

    async def cleanup_expired(self) -> int:
        """清理所有过期的会话"""
        count = 0

        # 清理内存
        expired_ids = [
            sid for sid, session in self.sessions.items()
            if session.is_expired()
        ]

        for sid in expired_ids:
            del self.sessions[sid]
            count += 1

        # 清理数据库
        if self.use_database:
            db = await self._get_db()
            if db:
                try:
                    from app.database.repositories import SessionRepository
                    repo = SessionRepository(db)
                    db_count = await repo.clean_expired(older_than_hours=48)
                    count += db_count
                    await db.commit()
                except Exception as e:
                    logger.error(f"Failed to cleanup database sessions: {e}")
                finally:
                    await db.close()

        return count

    def get_session_count(self) -> int:
        """获取当前会话数"""
        return len(self.sessions)

    async def get_session_info(self, session_id: str) -> Optional[dict]:
        """获取会话信息"""
        if session_id not in self.sessions:
            # 尝试从数据库加载
            if self.use_database:
                db = await self._get_db()
                if db:
                    try:
                        from app.database.repositories import SessionRepository, MessageRepository
                        session_repo = SessionRepository(db)
                        msg_repo = MessageRepository(db)

                        session_model = await session_repo.get_by_id(session_id)
                        if session_model:
                            msg_count = await msg_repo.count_by_session(session_id)
                            return {
                                "session_id": session_model.id,
                                "user_id": session_model.user_id,
                                "user_type": session_model.user_type,
                                "message_count": msg_count,
                                "created_at": session_model.created_at.isoformat(),
                                "updated_at": session_model.updated_at.isoformat(),
                                "is_expired": await session_repo.is_expired(session_id)
                            }
                    except Exception as e:
                        logger.error(f"Failed to get session info from database: {e}")
                    finally:
                        await db.close()
            return None

        session = self.sessions[session_id]
        return {
            "session_id": session.session_id,
            "message_count": len(session.messages),
            "created_at": session.created_at.isoformat(),
            "last_updated": session.last_updated.isoformat(),
            "is_expired": session.is_expired()
        }


# 全局会话管理器实例
_global_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """获取全局会话管理器实例"""
    global _global_session_manager
    if _global_session_manager is None:
        _global_session_manager = SessionManager()
    return _global_session_manager


def reset_session_manager():
    """重置全局会话管理器（主要用于测试）"""
    global _global_session_manager
    if _global_session_manager:
        _global_session_manager.stop_cleanup_task()
    _global_session_manager = None

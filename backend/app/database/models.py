"""
数据库模型定义
使用SQLAlchemy ORM定义所有数据表模型
"""
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, Integer, Float, JSON, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class Session(Base):
    """会话表"""
    __tablename__ = "sessions"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, nullable=True, index=True)  # 用户ID（可选，支持匿名会话）
    user_type = Column(String, default="tourist")  # tourist, enterprise, government
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)  # 会话过期时间
    session_metadata = Column(JSON, nullable=True)  # 会话元数据

    def __repr__(self):
        return f"<Session(id={self.id}, user_type={self.user_type})>"


class Message(Base):
    """消息表"""
    __tablename__ = "messages"

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    role = Column(String, nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    message_metadata = Column(JSON, nullable=True)  # 消息元数据（tokens, model等）

    # 索引
    __table_args__ = (
        Index('idx_session_created', 'session_id', 'created_at'),
    )

    def __repr__(self):
        return f"<Message(id={self.id}, session_id={self.session_id}, role={self.role})>"


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=True, index=True)
    email = Column(String, unique=True, nullable=True, index=True)
    phone = Column(String, unique=True, nullable=True)
    user_type = Column(String, default="tourist")  # tourist, enterprise, government, admin
    preferences = Column(JSON, nullable=True)  # 用户偏好设置
    profile = Column(JSON, nullable=True)  # 用户资料
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, user_type={self.user_type})>"


class KnowledgeDocument(Base):
    """知识文档表（关系数据库补充，向量数据库已有）"""
    __tablename__ = "knowledge_documents"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=True)
    content = Column(Text, nullable=False)
    category = Column(String, nullable=True, index=True)  # 景点、美食、文化等
    tags = Column(JSON, nullable=True)  # 标签列表
    source = Column(String, nullable=True)  # 数据来源
    document_metadata = Column(JSON, nullable=True)  # 额外元数据
    vector_db_id = Column(String, nullable=True)  # 向量数据库中的ID
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    created_by = Column(String, nullable=True)  # 创建者用户ID
    is_active = Column(Boolean, default=True, nullable=False)

    # 索引
    __table_args__ = (
        Index('idx_category_active', 'category', 'is_active'),
    )

    def __repr__(self):
        return f"<KnowledgeDocument(id={self.id}, title={self.title}, category={self.category})>"


class InteractionLog(Base):
    """交互日志表（用于分析和学习）"""
    __tablename__ = "interaction_logs"

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, nullable=False, index=True)
    user_id = Column(String, nullable=True, index=True)
    event_type = Column(String, nullable=False)  # query, recommendation, booking, etc.
    event_data = Column(JSON, nullable=True)  # 事件详细数据
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # 索引
    __table_args__ = (
        Index('idx_session_event', 'session_id', 'event_type'),
        Index('idx_user_event', 'user_id', 'event_type'),
    )

    def __repr__(self):
        return f"<InteractionLog(id={self.id}, event_type={self.event_type})>"


class Feedback(Base):
    """用户反馈表"""
    __tablename__ = "feedback"

    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, nullable=True, index=True)
    message_id = Column(String, nullable=True, index=True)  # 关联的消息ID
    user_id = Column(String, nullable=True, index=True)
    rating = Column(Integer, nullable=True)  # 1-5星评分
    feedback_type = Column(String, nullable=True)  # thumbs_up, thumbs_down, detailed
    content = Column(Text, nullable=True)  # 反馈内容
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Feedback(id={self.id}, rating={self.rating})>"

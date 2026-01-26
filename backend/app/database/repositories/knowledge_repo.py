"""
仓储层 - KnowledgeDocument仓储
封装知识文档数据访问逻辑
"""
from typing import List, Optional
from uuid import uuid4

from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import KnowledgeDocument


class KnowledgeDocumentRepository:
    """知识文档仓储"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        content: str,
        title: Optional[str] = None,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source: Optional[str] = None,
        metadata: Optional[dict] = None,
        vector_db_id: Optional[str] = None,
        created_by: Optional[str] = None
    ) -> KnowledgeDocument:
        """
        创建知识文档

        Args:
            content: 文档内容
            title: 标题
            category: 分类
            tags: 标签列表
            source: 数据来源
            metadata: 额外元数据
            vector_db_id: 向量数据库ID
            created_by: 创建者ID

        Returns:
            KnowledgeDocument: 创建的文档模型
        """
        doc = KnowledgeDocument(
            id=str(uuid4()),
            title=title,
            content=content,
            category=category,
            tags=tags or [],
            source=source,
            metadata=metadata or {},
            vector_db_id=vector_db_id,
            created_by=created_by
        )

        self.db.add(doc)
        await self.db.flush()
        return doc

    async def get_by_id(self, doc_id: str) -> Optional[KnowledgeDocument]:
        """根据ID获取文档"""
        result = await self.db.execute(
            select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        )
        return result.scalar_one_or_none()

    async def get_by_category(
        self,
        category: str,
        active_only: bool = True,
        limit: int = 100
    ) -> List[KnowledgeDocument]:
        """根据分类获取文档"""
        query = select(KnowledgeDocument).where(KnowledgeDocument.category == category)

        if active_only:
            query = query.where(KnowledgeDocument.is_active == True)

        query = query.limit(limit)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def search(
        self,
        keyword: str,
        category: Optional[str] = None,
        limit: int = 20
    ) -> List[KnowledgeDocument]:
        """
        搜索文档（关键词搜索）

        Args:
            keyword: 关键词
            category: 分类过滤
            limit: 返回数量限制

        Returns:
            List[KnowledgeDocument]: 匹配的文档列表
        """
        query = select(KnowledgeDocument).where(
            KnowledgeDocument.content.contains(keyword)
        )

        if category:
            query = query.where(KnowledgeDocument.category == category)

        query = query.where(KnowledgeDocument.is_active == True)
        query = query.limit(limit)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update(
        self,
        doc_id: str,
        **kwargs
    ) -> Optional[KnowledgeDocument]:
        """更新文档"""
        doc = await self.get_by_id(doc_id)
        if doc:
            for key, value in kwargs.items():
                if hasattr(doc, key):
                    setattr(doc, key, value)
            await self.db.flush()
        return doc

    async def delete(self, doc_id: str) -> bool:
        """删除文档（软删除）"""
        doc = await self.get_by_id(doc_id)
        if doc:
            doc.is_active = False
            await self.db.flush()
            return True
        return False

    async def hard_delete(self, doc_id: str) -> bool:
        """永久删除文档"""
        result = await self.db.execute(
            delete(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        )
        count = result.rowcount
        await self.db.flush()
        return count > 0

    async def get_categories(self) -> List[str]:
        """获取所有分类"""
        result = await self.db.execute(
            select(KnowledgeDocument.category)
            .where(KnowledgeDocument.is_active == True)
            .distinct()
        )
        return [row[0] for row in result.all() if row[0]]

    async def count_by_category(self) -> dict:
        """统计各分类的文档数量"""
        result = await self.db.execute(
            select(
                KnowledgeDocument.category,
                func.count(KnowledgeDocument.id)
            )
            .where(KnowledgeDocument.is_active == True)
            .group_by(KnowledgeDocument.category)
        )

        return {row[0]: row[1] for row in result.all() if row[0]}

    async def get_all(
        self,
        active_only: bool = True,
        limit: int = 100,
        offset: int = 0
    ) -> List[KnowledgeDocument]:
        """获取所有文档"""
        query = select(KnowledgeDocument)

        if active_only:
            query = query.where(KnowledgeDocument.is_active == True)

        query = query.order_by(KnowledgeDocument.created_at.desc())
        query = query.offset(offset).limit(limit)

        result = await self.db.execute(query)
        return list(result.scalars().all())

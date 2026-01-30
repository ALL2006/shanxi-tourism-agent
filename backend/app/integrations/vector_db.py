"""
向量数据库客户端
支持Chroma、FAISS等多种向量数据库
"""
import os
import logging
from typing import List, Dict, Optional, Any
from pathlib import Path

# ========== HuggingFace 连接配置 ==========
# 方案1: 使用国内镜像站点（推荐）
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# 方案2: 禁用SSL验证（如果镜像方案仍然失败）
# 取消下面注释可禁用SSL验证（不推荐用于生产环境）
# import ssl
# ssl._create_default_https_context = ssl._create_unverified_context

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np

from app.config.settings import settings

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """文本嵌入模型"""

    def __init__(self, model_name: str = None):
        """
        初始化嵌入模型

        Args:
            model_name: 模型名称，默认使用配置中的模型
        """
        self.model_name = model_name or settings.EMBEDDING_MODEL_NAME
        logger.info(f"[RAG] Loading embedding model: {self.model_name}")

        # 使用sentence-transformers（支持中文）
        self.model = SentenceTransformer(self.model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        logger.info(f"[RAG] Embedding dimension: {self.dimension}")

    def encode(self, texts: List[str]) -> np.ndarray:
        """
        将文本编码为向量

        Args:
            texts: 文本列表

        Returns:
            np.ndarray: 向量数组
        """
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False
        )
        return embeddings

    def encode_single(self, text: str) -> np.ndarray:
        """
        编码单条文本

        Args:
            text: 文本

        Returns:
            np.ndarray: 向量
        """
        return self.model.encode(text, convert_to_numpy=True)


class VectorDBClient:
    """向量数据库客户端"""

    def __init__(
        self,
        collection_name: str = "tourism_knowledge",
        persist_directory: str = None
    ):
        """
        初始化向量数据库客户端

        Args:
            collection_name: 集合名称
            persist_directory: 持久化目录
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory or settings.VECTOR_DB_PATH

        # 确保目录存在
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)

        # 初始化嵌入模型
        self.embedding_model = EmbeddingModel()

        # 初始化Chroma客户端
        logger.info(f"[RAG] Initializing Chroma DB at {self.persist_directory}")
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # 获取或创建集合
        self.collection = self._get_or_create_collection()
        logger.info(f"[RAG] Collection '{collection_name}' ready")

    def _get_or_create_collection(self):
        """获取或创建集合"""
        try:
            # 尝试获取现有集合
            collection = self.client.get_collection(name=self.collection_name)
            logger.info(f"[RAG] Loaded existing collection: {collection.count()} documents")
            return collection
        except Exception:
            # 创建新集合
            logger.info(f"[RAG] Creating new collection: {self.collection_name}")
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "山西旅游知识库"}
            )
            return collection

    def add_documents(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]] = None,
        ids: List[str] = None
    ) -> Dict[str, Any]:
        """
        添加文档到向量数据库

        Args:
            documents: 文档文本列表
            metadatas: 元数据列表
            ids: 文档ID列表

        Returns:
            Dict: 添加结果
        """
        if not documents:
            logger.warning("[RAG] No documents to add")
            return {"added": 0}

        # 生成嵌入向量
        embeddings = self.embedding_model.encode(documents)

        # 生成ID（如果未提供）
        if ids is None:
            existing_count = self.collection.count()
            ids = [f"doc_{existing_count + i}" for i in range(len(documents))]

        # 添加到集合
        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas or [{}] * len(documents),
            ids=ids
        )

        logger.info(f"[RAG] Added {len(documents)} documents to collection")
        return {
            "added": len(documents),
            "total_count": self.collection.count()
        }

    def search(
        self,
        query: str,
        n_results: int = 5,
        where: Dict[str, Any] = None,
        where_document: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        向量检索

        Args:
            query: 查询文本
            n_results: 返回结果数量
            where: 元数据过滤条件
            where_document: 文档内容过滤条件

        Returns:
            List[Dict]: 检索结果列表
        """
        # 生成查询向量
        query_embedding = self.embedding_model.encode_single(query)

        # 执行检索
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results,
            where=where,
            where_document=where_document
        )

        # 格式化结果
        formatted_results = []
        if results and results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                formatted_results.append({
                    "id": results['ids'][0][i] if results['ids'] else "",
                    "document": doc,
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if 'distances' in results else 0
                })

        logger.info(f"[RAG] Search found {len(formatted_results)} results for query: {query[:50]}...")
        return formatted_results

    def delete(self, ids: List[str] = None, where: Dict[str, Any] = None):
        """
        删除文档

        Args:
            ids: 文档ID列表
            where: 元数据过滤条件
        """
        self.collection.delete(ids=ids, where=where)
        logger.info(f"[RAG] Deleted documents")

    def update(
        self,
        ids: List[str],
        documents: List[str] = None,
        metadatas: List[Dict[str, Any]] = None
    ):
        """
        更新文档

        Args:
            ids: 文档ID列表
            documents: 新文档内容
            metadatas: 新元数据
        """
        if documents:
            embeddings = self.embedding_model.encode(documents)
            self.collection.update(
                ids=ids,
                documents=documents,
                embeddings=embeddings.tolist(),
                metadatas=metadatas
            )
        elif metadatas:
            self.collection.update(ids=ids, metadatas=metadatas)

        logger.info(f"[RAG] Updated {len(ids)} documents")

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        获取集合统计信息

        Returns:
            Dict: 统计信息
        """
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "document_count": count,
            "persist_directory": self.persist_directory
        }

    def reset_collection(self):
        """重置集合（删除所有数据）"""
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"description": "山西旅游知识库"}
        )
        logger.warning(f"[RAG] Collection '{self.collection_name}' has been reset")


# 全局向量数据库实例
_vector_db_client: Optional[VectorDBClient] = None


def get_vector_db(collection_name: str = "tourism_knowledge") -> VectorDBClient:
    """
    获取向量数据库客户端单例

    Args:
        collection_name: 集合名称

    Returns:
        VectorDBClient: 向量数据库客户端
    """
    global _vector_db_client

    if _vector_db_client is None or _vector_db_client.collection_name != collection_name:
        _vector_db_client = VectorDBClient(collection_name=collection_name)

    return _vector_db_client

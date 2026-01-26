"""
知识库管理API
提供知识库的增删改查功能
"""
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services.rag_service import get_rag_service, initialize_knowledge_base
from app.integrations.vector_db import get_vector_db

router = APIRouter(prefix="/knowledge", tags=["知识库管理"])


# ========== 请求/响应模型 ==========

class AddDocumentsRequest(BaseModel):
    """添加文档请求"""
    documents: List[str] = Field(..., description="文档内容列表")
    metadatas: Optional[List[Dict[str, Any]]] = Field(None, description="元数据列表")
    ids: Optional[List[str]] = Field(None, description="文档ID列表")


class AddDocumentsResponse(BaseModel):
    """添加文档响应"""
    success: bool
    added: int
    total_count: int
    message: str


class SearchRequest(BaseModel):
    """检索请求"""
    query: str = Field(..., description="检索查询")
    n_results: int = Field(5, description="返回结果数量", ge=1, le=20)
    where: Optional[Dict[str, Any]] = Field(None, description="元数据过滤条件")


class DeleteRequest(BaseModel):
    """删除请求"""
    ids: Optional[List[str]] = Field(None, description="文档ID列表")
    where: Optional[Dict[str, Any]] = Field(None, description="元数据过滤条件")


class UpdateRequest(BaseModel):
    """更新请求"""
    ids: List[str] = Field(..., description="文档ID列表")
    documents: Optional[List[str]] = Field(None, description="新文档内容")
    metadatas: Optional[List[Dict[str, Any]]] = Field(None, description="新元数据")


# ========== API端点 ==========


@router.post("/init", response_model=Dict[str, Any])
async def initialize_knowledge():
    """
    初始化知识库

    加载预设的山西旅游知识到向量数据库
    """
    try:
        await initialize_knowledge_base()
        return {
            "success": True,
            "message": "知识库初始化成功"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"初始化失败: {str(e)}")


@router.get("/stats", response_model=Dict[str, Any])
async def get_knowledge_stats():
    """
    获取知识库统计信息

    Returns:
        {
            "collection_name": "tourism_knowledge",
            "document_count": 150,
            "persist_directory": "data/vector_db"
        }
    """
    try:
        rag = get_rag_service()
        stats = await rag.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")


@router.post("/add", response_model=AddDocumentsResponse)
async def add_documents(request: AddDocumentsRequest):
    """
    添加文档到知识库

    Args:
        request: 包含documents、metadatas、ids的请求

    Returns:
        添加结果统计
    """
    try:
        rag = get_rag_service()
        result = await rag.add_knowledge(
            documents=request.documents,
            metadatas=request.metadatas,
            ids=request.ids
        )

        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])

        return AddDocumentsResponse(
            success=True,
            added=result.get("added", 0),
            total_count=result.get("total_count", 0),
            message=f"成功添加 {result.get('added', 0)} 个文档"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加文档失败: {str(e)}")


@router.post("/search", response_model=List[Dict[str, Any]])
async def search_knowledge(request: SearchRequest):
    """
    检索知识库（仅检索，不生成）

    Args:
        request: 包含query、n_results、where的请求

    Returns:
        检索结果列表
    """
    try:
        rag = get_rag_service()
        results = await rag.search_only(
            query=request.query,
            n_results=request.n_results,
            where=request.where
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@router.delete("/delete", response_model=Dict[str, Any])
async def delete_documents(request: DeleteRequest):
    """
    删除文档

    Args:
        request: 包含ids或where的请求

    Returns:
        删除结果
    """
    try:
        rag = get_rag_service()
        result = await rag.delete_knowledge(
            ids=request.ids,
            where=request.where
        )

        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error"))

        return {"success": True, "message": "文档删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {str(e)}")


@router.put("/update", response_model=Dict[str, Any])
async def update_documents(request: UpdateRequest):
    """
    更新文档

    Args:
        request: 包含ids、documents、metadatas的请求

    Returns:
        更新结果
    """
    try:
        vector_db = get_vector_db()
        vector_db.update(
            ids=request.ids,
            documents=request.documents,
            metadatas=request.metadatas
        )

        return {
            "success": True,
            "message": f"成功更新 {len(request.ids)} 个文档"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")


@router.post("/reset", response_model=Dict[str, Any])
async def reset_knowledge_base():
    """
    重置知识库（删除所有数据）

    ⚠️ 警告：此操作不可逆！
    """
    try:
        vector_db = get_vector_db()
        vector_db.reset_collection()

        return {
            "success": True,
            "message": "知识库已重置"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重置失败: {str(e)}")


@router.get("/categories", response_model=List[str])
async def get_knowledge_categories():
    """
    获取知识库分类列表

    Returns:
        分类列表，如：["景点", "美食", "文化", "城市"]
    """
    try:
        # 通过元数据查询获取所有分类
        vector_db = get_vector_db()

        # 检索所有文档获取分类
        # 注意：这里简化处理，实际可以根据需要优化
        results = vector_db.search(
            query="旅游",
            n_results=100  # 获取足够多的样本
        )

        categories = set()
        for doc in results:
            category = doc.get("metadata", {}).get("category")
            if category:
                categories.add(category)

        return sorted(list(categories))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取分类失败: {str(e)}")

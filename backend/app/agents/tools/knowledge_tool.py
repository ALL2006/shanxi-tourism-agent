"""
知识图谱查询工具
查询山西旅游知识图谱，获取实体之间的关系
"""
import logging
from typing import List, Optional
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class KnowledgeToolInput(ToolInput):
    """知识图谱工具输入"""
    entity: str = Field(..., description="实体名称，如：五台山、平遥古城")
    query_type: str = Field("neighbors", description="查询类型：neighbors, path, related")
    relation_types: Optional[List[str]] = Field(None, description="关系类型筛选")
    depth: int = Field(1, description="查询深度", ge=1, le=3)


class KnowledgeTool(BaseTool):
    """知识图谱查询工具"""

    name = "knowledge_tool"
    description = "查询山西旅游知识图谱，获取景点、城市、美食等实体之间的关系"
    category = "knowledge"
    version = "1.0.0"

    def __init__(self):
        super().__init__()
        self._kg_service = None
        self._init_kg_service()

    def _init_kg_service(self):
        """初始化知识图谱服务"""
        try:
            from app.services.knowledge_graph_service import get_knowledge_graph_service
            self._kg_service = get_knowledge_graph_service()
            self.logger.info("知识图谱服务初始化成功")
        except ImportError:
            self.logger.warning("知识图谱服务不可用")

    async def execute(self, input_data: KnowledgeToolInput) -> ToolOutput:
        """执行知识图谱查询"""
        start_time = time.time()

        try:
            if not self._kg_service:
                return ToolOutput(
                    success=False,
                    error="知识图谱服务不可用",
                    execution_time=time.time() - start_time
                )

            # 查找实体ID
            entity_id = await self._find_entity_id(input_data.entity)
            if not entity_id:
                return ToolOutput(
                    success=False,
                    error=f"实体 '{input_data.entity}' 未找到",
                    execution_time=time.time() - start_time
                )

            # 根据查询类型执行查询
            if input_data.query_type == "neighbors":
                result = self._kg_service.find_neighbors(
                    entity_id,
                    depth=input_data.depth
                )
            elif input_data.query_type == "related":
                result = self._kg_service.get_related_knowledge(
                    entity_id,
                    input_data.relation_types or []
                )
            else:
                entity = self._kg_service.get_entity(entity_id)
                result = [entity] if entity else []

            return ToolOutput(
                success=True,
                data={
                    "entity": input_data.entity,
                    "query_type": input_data.query_type,
                    "result": result,
                    "count": len(result) if isinstance(result, list) else 1
                },
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"知识图谱查询失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    async def _find_entity_id(self, entity_name: str) -> Optional[str]:
        """根据名称查找实体ID"""
        if not self._kg_service:
            return None

        # 在所有实体中搜索
        all_entities = self._kg_service._entities
        for entity_id, entity in all_entities.items():
            if entity_name in entity.get("attributes", {}).get("name", ""):
                return entity_id
            if entity_name in entity_id:
                return entity_id

        return None

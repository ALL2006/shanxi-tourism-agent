"""
RAG (检索增强生成) 服务
结合向量检索和大语言模型生成高质量回复
"""
import logging
from typing import List, Dict, Optional, Any
from pathlib import Path

from app.integrations.vector_db import get_vector_db
from app.integrations.llm_client import LLMClient, create_llm_client
from app.config.settings import settings

logger = logging.getLogger(__name__)

# 山西旅游实体关键词列表（用于知识图谱实体提取）
SHANXI_ENTITIES = [
    # 城市
    "太原", "大同", "平遥", "晋中", "忻州", "临汾", "运城",
    "晋城", "长治", "朔州", "阳泉", "吕梁",
    # 景点
    "五台山", "平遥古城", "云冈石窟", "晋祠", "乔家大院",
    "壶口瀑布", "悬空寺", "山西博物院", "双塔寺", "蒙山大佛",
    "日升昌", "王家大院", "佛光寺", "华严寺", "九龙壁",
    "鹳雀楼", "关帝庙", "永乐宫", "皇城相府", "太行大峡谷",
    # 美食
    "刀削面", "平遥牛肉", "老陈醋", "头脑", "过油肉",
    "碗托", "太谷饼", "莜面栳栳栳",
    # 文化
    "晋商", "佛教", "关公", "尧"
]


class RAGService:
    """RAG检索增强生成服务"""

    def __init__(
        self,
        collection_name: str = "tourism_knowledge",
        llm_provider: str = None,
        llm_api_key: str = None
    ):
        """
        初始化RAG服务

        Args:
            collection_name: 向量数据库集合名称
            llm_provider: LLM服务提供商
            llm_api_key: LLM API密钥
        """
        self.collection_name = collection_name
        self.vector_db = get_vector_db(collection_name)
        self.llm_client = create_llm_client(
            provider=llm_provider or settings.LLM_PROVIDER,
            api_key=llm_api_key or settings.LLM_API_KEY
        )

        # ========== 阶段二：集成知识图谱 ==========
        self.knowledge_graph = None
        if settings.KNOWLEDGE_GRAPH_ENABLED:
            try:
                from app.services.knowledge_graph_service import get_knowledge_graph_service
                self.knowledge_graph = get_knowledge_graph_service()
                logger.info("[RAG] 知识图谱已集成")
            except ImportError:
                logger.warning("[RAG] 知识图谱服务不可用")

        logger.info("[RAG] RAG Service initialized")

    def _build_rag_prompt(
        self,
        query: str,
        context_docs: List[Dict[str, Any]],
        kg_context: str = ""
    ) -> str:
        """
        构建RAG提示词（支持知识图谱上下文）

        Args:
            query: 用户查询
            context_docs: 检索到的上下文文档
            kg_context: 知识图谱上下文

        Returns:
            str: 构建好的提示词
        """
        # 提取上下文内容
        context_text = ""
        for i, doc in enumerate(context_docs, 1):
            metadata = doc.get("metadata", {})
            source = metadata.get("source", "未知来源")
            content = doc.get("document", "")

            context_text += f"\n【参考资料{i}】（来源：{source}）\n{content}\n"

        # 构建完整提示词
        prompt = f"""你是山西文旅智能助手，请根据以下参考资料回答用户问题。

{context_text}
{kg_context}

【用户问题】
{query}

【回答要求】
1. 必须基于参考资料回答，不要编造信息
2. 如果参考资料中没有相关信息，明确告知用户
3. 引用具体来源时标注【参考资料X】
4. 回答要准确、详细、有条理
5. 适当展开相关内容，提供实用建议

请回答："""

        return prompt

    def _query_knowledge_graph(self, question: str) -> str:
        """
        从知识图谱查询相关上下文

        Args:
            question: 用户问题

        Returns:
            str: 知识图谱上下文字符串
        """
        if not self.knowledge_graph:
            return ""

        # 提取问题中的实体
        entities = self._extract_entities(question)

        if not entities:
            return ""

        # 查询相关知识
        context_parts = []
        for entity in entities[:3]:  # 最多处理3个实体
            try:
                # 查找邻居节点
                neighbors = self.knowledge_graph.find_neighbors(entity, depth=2)

                if neighbors:
                    entity_name = neighbors[0].get("attributes", {}).get("name", entity) if neighbors else entity
                    related_info = []

                    for neighbor in neighbors[:5]:  # 最多5个相关实体
                        attrs = neighbor.get("attributes", {})
                        name = attrs.get("name", "")
                        desc = attrs.get("description", "")

                        if name:
                            info_text = f"- {name}"
                            if desc:
                                info_text += f": {desc[:50]}"  # 限制描述长度
                            related_info.append(info_text)

                    if related_info:
                        context_parts.append(f"\n【{entity_name}相关信息】\n" + "\n".join(related_info))

            except Exception as e:
                logger.debug(f"[KG] 查询实体 '{entity}' 失败: {e}")

        return "\n".join(context_parts) if context_parts else ""

    def _extract_entities(self, question: str) -> List[str]:
        """
        从问题中提取实体名称

        Args:
            question: 用户问题

        Returns:
            List[str]: 提取到的实体列表
        """
        entities = []
        for entity in SHANXI_ENTITIES:
            if entity in question:
                entities.append(entity)
        return entities

    async def query(
        self,
        question: str,
        n_results: int = 3,
        search_filters: Dict[str, Any] = None,
        temperature: float = 0.7,
        use_knowledge_graph: bool = True
    ) -> Dict[str, Any]:
        """
        RAG查询：检索 + 生成（可选知识图谱增强）

        Args:
            question: 用户问题
            n_results: 检索结果数量
            search_filters: 检索过滤条件
            temperature: LLM温度参数
            use_knowledge_graph: 是否使用知识图谱增强

        Returns:
            Dict: RAG查询结果
        """
        try:
            # 步骤1：向量检索
            logger.info(f"[RAG] Querying vector database: {question[:50]}...")
            search_results = self.vector_db.search(
                query=question,
                n_results=n_results,
                where=search_filters
            )

            if not search_results:
                # 没有检索结果，使用基础LLM回复
                logger.warning(f"[RAG] No relevant documents found, using LLM directly")
                response = await self.llm_client.chat(
                    message=question,
                    temperature=temperature
                )
                return {
                    "answer": response.get("reply", ""),
                    "sources": [],
                    "fallback": True,
                    "usage": response.get("usage", {})
                }

            # 步骤2：知识图谱上下文检索（阶段二新增）
            kg_context = ""
            if use_knowledge_graph and self.knowledge_graph:
                try:
                    kg_context = self._query_knowledge_graph(question)
                    if kg_context:
                        logger.info(f"[RAG] 知识图谱上下文已添加")
                except Exception as e:
                    logger.warning(f"[RAG] 知识图谱查询失败: {e}")

            # 步骤3：构建RAG提示词（包含知识图谱上下文）
            rag_prompt = self._build_rag_prompt(question, search_results, kg_context)

            # 步骤4：LLM生成回答
            logger.info(f"[RAG] Generating answer with LLM...")
            response = await self.llm_client.chat(
                message=rag_prompt,
                system_prompt="你是一个专业的旅游助手，擅长基于提供的资料回答问题。",
                temperature=temperature,
                max_tokens=2000
            )

            # 步骤5：格式化返回结果
            sources = [
                {
                    "id": doc.get("id"),
                    "source": doc.get("metadata", {}).get("source", "未知"),
                    "relevance": 1 - doc.get("distance", 0)  # 转换为相似度
                }
                for doc in search_results
            ]

            return {
                "answer": response.get("reply", ""),
                "sources": sources,
                "context_used": len(search_results),
                "fallback": False,
                "usage": response.get("usage", {})
            }

        except Exception as e:
            logger.error(f"[RAG] Query failed: {str(e)}")
            # 降级：直接使用LLM
            response = await self.llm_client.chat(message=question)
            return {
                "answer": response.get("reply", ""),
                "sources": [],
                "error": str(e),
                "fallback": True
            }

    async def add_knowledge(
        self,
        documents: List[str],
        metadatas: List[Dict[str, Any]] = None,
        ids: List[str] = None
    ) -> Dict[str, Any]:
        """
        添加知识到向量数据库

        Args:
            documents: 文档列表
            metadatas: 元数据列表
            ids: 文档ID列表

        Returns:
            Dict: 添加结果
        """
        try:
            result = self.vector_db.add_documents(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"[RAG] Added {result.get('added', 0)} documents")
            return result
        except Exception as e:
            logger.error(f"[RAG] Failed to add knowledge: {str(e)}")
            return {"error": str(e), "added": 0}

    async def delete_knowledge(
        self,
        ids: List[str] = None,
        where: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        删除知识

        Args:
            ids: 文档ID列表
            where: 过滤条件

        Returns:
            Dict: 删除结果
        """
        try:
            self.vector_db.delete(ids=ids, where=where)
            return {"success": True}
        except Exception as e:
            logger.error(f"[RAG] Failed to delete knowledge: {str(e)}")
            return {"success": False, "error": str(e)}

    async def get_stats(self) -> Dict[str, Any]:
        """
        获取知识库统计信息

        Returns:
            Dict: 统计信息
        """
        return self.vector_db.get_collection_stats()

    async def search_only(
        self,
        query: str,
        n_results: int = 5,
        where: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        仅检索，不生成

        Args:
            query: 查询文本
            n_results: 返回结果数量
            where: 过滤条件

        Returns:
            List[Dict]: 检索结果
        """
        return self.vector_db.search(
            query=query,
            n_results=n_results,
            where=where
        )


class TourismKnowledgeInitializer:
    """旅游知识库初始化器"""

    def __init__(self, rag_service: RAGService):
        """
        初始化知识库初始化器

        Args:
            rag_service: RAG服务实例
        """
        self.rag_service = rag_service

    async def initialize_from_data(self, data_path: str = None):
        """
        从数据文件初始化知识库

        Args:
            data_path: 数据文件路径
        """
        # 山西旅游知识库
        knowledge_base = [
            {
                "document": """五台山是中国四大佛教名山之首，世界文化景观遗产。位于山西省忻州市五台县，由五座山峰组成，峰顶平坦如台，故名五台山。五台山现存寺院47座，其中佛光寺和南禅寺是中国现存最早的木结构建筑。五台山是文殊菩萨的道场，佛教文化底蕴深厚，每年吸引大量信众和游客前来朝拜游览。最佳旅游季节为夏季（6-9月），气候凉爽宜人。""",
                "metadata": {
                    "category": "景点",
                    "city": "忻州",
                    "type": "5A景区",
                    "tags": ["佛教", "文化遗产", "自然景观"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """平遥古城是世界文化遗产，国家5A级旅游景区。始建于西周宣王时期，距今已有2700多年历史。平遥古城完整保存了明清时期的县城基本风貌，是中国古代城市在明清时期的杰出范例。主要景点包括：平遥古城墙（周长6.4公里）、日升昌票号（中国第一家票号）、平遥县衙署、城隍庙、文庙等。平遥牛肉、长龙面是当地特色美食。建议游览时间1-2天，可住在古城内民俗客栈体验古城夜晚风情。""",
                "metadata": {
                    "category": "景点",
                    "city": "晋中",
                    "type": "5A景区",
                    "tags": ["古城", "文化遗产", "历史"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """云冈石窟是世界文化遗产，与敦煌莫高窟、洛阳龙门石窟、天水麦积山石窟并称中国四大石窟。位于山西省大同市武周山南麓，始建于北魏时期（公元460年），现存主要洞窟45个，造像51000余尊。云冈石窟以其宏大的规模、精湛的雕刻艺术和丰富的文化内涵闻名于世，代表了中国5世纪佛教艺术的最高成就。主要洞窟包括昙曜五窟（第16-20窟）、音乐窟（第12窟）等。建议游览时间半天，可与大同市区其他景点（华严寺、善化寺、九龙壁）一同游览。""",
                "metadata": {
                    "category": "景点",
                    "city": "大同",
                    "type": "5A景区",
                    "tags": ["石窟", "文化遗产", "佛教艺术"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """山西刀削面是山西最著名的面食，与北京的打卤面、山东的伊府面、河南的鱼焙面、四川的担担面并称为中国五大面食。刀削面选用优质面粉，面团要硬，用特制的弧形削刀，一手托面，一手持刀，将面片一片片削入沸水锅中。煮熟后配以各种臊子（肉炸酱、西红柿鸡蛋、酸菜等）。刀削面口感劲道，外滑内筋，越嚼越香。太原的"认一力"、"老太原"，大同的"东方削面"都是知名刀削面餐厅。""",
                "metadata": {
                    "category": "美食",
                    "type": "面食",
                    "tags": ["刀削面", "特色美食"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """平遥牛肉是山西平遥县的传统名吃，国家地理标志保护产品。选用优质黄牛，采用独特的腌制和煮制工艺，肉质鲜嫩、色泽红润、味道醇香。相传平遥牛肉的制作技艺源于清代，已有200多年历史。平遥牛肉营养丰富，蛋白质含量高，脂肪含量低，是理想的健康食品。知名品牌包括"冠云"、"云青"等。平遥牛肉可作为旅行纪念品带走，也适合在古城内餐厅品尝。""",
                "metadata": {
                    "category": "美食",
                    "city": "晋中",
                    "type": "特产",
                    "tags": ["平遥牛肉", "特产"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """山西老陈醋是中国四大名醋之首，国家地理标志保护产品。以山西特有的优质高粱为主要原料，经过蒸、酵、熏、淋、陈五道工序精心酿制而成。山西老陈醋色泽紫黑、酸味醇厚、回味绵长，素有"天下第一醋"的美誉。知名品牌包括"东湖"、"宁化府"、"水塔"等。山西老陈醋不仅是调味佳品，还具有一定的保健功效，如促进消化、降低血压等。游客可以购买小瓶装作为特产带回家。""",
                "metadata": {
                    "category": "美食",
                    "type": "特产",
                    "tags": ["老陈醋", "特产"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """晋商文化是山西商人在明清两代（约14世纪末至20世纪初）创造的商业文化。晋商是中国历史上三大商帮之一（与徽商、潮商齐名），经营范围覆盖全国，甚至远及俄罗斯、日本、蒙古等国。晋商的主要成就包括：1）创办票号（中国最早的银行机构），如平遥日升昌票号；2）开辟万里茶路；3）诚信为本的经营理念。晋商代表人物有乔致庸（乔家大院主人）、雷履泰（日升昌创始人）等。晋商文化是了解山西历史文化的重要组成部分，游客可参观乔家大院、王家大院、日升昌票号等景点深入了解。""",
                "metadata": {
                    "category": "文化",
                    "type": "历史文化",
                    "tags": ["晋商", "历史文化"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """太原是山西省省会，地处山西省中部，是一座拥有2500多年建城史的历史文化名城。太原别称"龙城"，历史上曾是多个朝代的都城或陪都。主要景点包括：晋祠（中国现存最早的皇家祭祀园林）、山西博物院（了解山西历史文化最佳场所）、双塔寺（太原标志性建筑）、蒙山大佛（世界上最早的大型石刻佛像之一）、太原古县城（2021年重建开放）。太原交通便利，是山西旅游的重要中转站。美食推荐：刀削面、过油肉、头脑（太原特色早点）。""",
                "metadata": {
                    "category": "城市",
                    "city": "太原",
                    "type": "省会",
                    "tags": ["城市", "历史文化"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """乔家大院是国家5A级旅游景区，位于山西省晋中市祁县，是清代晋商代表人物乔致庸的宅邸。乔家大院始建于清乾隆年间，占地8724平方米，由6个大院、20个小院、313间房屋组成，布局严谨、设计精巧、建筑精美，被誉为"北方民居建筑的一颗明珠"。电影《大红灯笼高高挂》和电视剧《乔家大院》曾在此取景。主要看点：1）精美的砖雕、木雕、石雕；2）乔家商业史展览；3）晋商文化展示。建议游览时间2-3小时。""",
                "metadata": {
                    "category": "景点",
                    "city": "晋中",
                    "type": "5A景区",
                    "tags": ["民居", "晋商文化"],
                    "source": "山西旅游知识库"
                }
            },
            {
                "document": """壶口瀑布是中国第二大瀑布，世界上最大的黄色瀑布。位于山西省临汾市吉县与陕西省延安市宜川县交界处，黄河至此河床由300多米宽突然收缩到50多米，河水倾泻而下，形成壮观瀑布。壶口瀑布宽达30-50米，落差约20米，水势汹涌、涛声如雷，场面极为壮观。最佳观赏季节为春秋两季（4-5月、9-10月），水量适中；夏季水量大但含沙量高；冬季会形成冰瀑奇观。两岸都可观赏，山西侧可下到河床近距离感受瀑布气势。注意事项：注意安全，不要越过警戒线；水汽大，注意保护相机等电子设备。""",
                "metadata": {
                    "category": "景点",
                    "city": "临汾",
                    "type": "自然景观",
                    "tags": ["瀑布", "自然景观"],
                    "source": "山西旅游知识库"
                }
            }
        ]

        # 分批添加
        documents = [item["document"] for item in knowledge_base]
        metadatas = [item["metadata"] for item in knowledge_base]

        result = await self.rag_service.add_knowledge(
            documents=documents,
            metadatas=metadatas
        )

        logger.info(f"[RAG] Knowledge base initialized: {result}")
        return result


# 全局RAG服务实例
_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """获取RAG服务单例"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service


async def initialize_knowledge_base():
    """初始化知识库（应用启动时调用）"""
    rag = get_rag_service()
    stats = await rag.get_stats()

    # 如果知识库为空，则初始化
    if stats.get("document_count", 0) == 0:
        logger.info("[RAG] Initializing knowledge base...")
        initializer = TourismKnowledgeInitializer(rag)
        await initializer.initialize_from_data()
    else:
        logger.info(f"[RAG] Knowledge base already has {stats['document_count']} documents")

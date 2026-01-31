"""
WebSocket API路由

提供实时数据推送功能
"""
import json
import logging
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.config.settings import settings
from app.services.realtime_service import get_realtime_service


logger = logging.getLogger(__name__)
router = APIRouter()


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        """接受新连接"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket连接已建立，当前连接数: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """断开连接"""
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket连接已断开，当前连接数: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """广播消息给所有连接"""
        if not self.active_connections:
            return

        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                disconnected.add(connection)

        # 清理断开的连接
        for conn in disconnected:
            self.disconnect(conn)

    async def send_personal(self, message: dict, websocket: WebSocket):
        """发送消息给特定连接"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"发送个人消息失败: {e}")
            self.disconnect(websocket)


# 全局连接管理器
manager = ConnectionManager()


@router.websocket("/ws/dashboard")
async def dashboard_websocket(websocket: WebSocket):
    """
    政府决策指挥舱WebSocket端点

    推送实时仪表板数据，包括：
    - 客流量数据
    - 收入数据
    - 预警信息
    - 热力图数据
    - 城市数据

    消息格式：
    {
        "type": "dashboard_update",
        "timestamp": "2025-01-26T14:30:00",
        "data": {...}
    }
    """
    if not settings.WEBSOCKET_ENABLED:
        await websocket.close(code=1000, reason="WebSocket服务未启用")
        return

    # 检查最大连接数
    if len(manager.active_connections) >= settings.WEBSOCKET_MAX_CONNECTIONS:
        await websocket.close(code=1013, reason="服务器连接数已满")
        logger.warning("WebSocket连接数已达上限")
        return

    await manager.connect(websocket)

    try:
        # 发送欢迎消息
        from datetime import datetime
        await manager.send_personal({
            "type": "connected",
            "message": "WebSocket连接已建立",
            "timestamp": datetime.now().isoformat(),
            "config": {
                "update_interval": settings.WEBSOCKET_UPDATE_INTERVAL,
            }
        }, websocket)

        # 获取实时数据服务
        realtime_service = get_realtime_service()

        # 流式推送数据
        async for data in realtime_service.stream_dashboard_data():
            # 构造消息
            message = {
                "type": "dashboard_update",
                "timestamp": data["timestamp"],
                "data": data
            }

            # 发送消息
            await manager.send_personal(message, websocket)

    except WebSocketDisconnect:
        logger.info("WebSocket客户端主动断开连接")
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        try:
            await websocket.close(code=1011, reason=str(e))
        except:
            pass
    finally:
        manager.disconnect(websocket)


@router.websocket("/ws/heatmap")
async def heatmap_websocket(websocket: WebSocket):
    """
    3D热力图WebSocket端点

    推送实时热力图数据

    消息格式：
    {
        "type": "heatmap_update",
        "timestamp": "2025-01-26T14:30:00",
        "data": {
            "points": [...],
            "time_index": 123
        }
    }
    """
    if not settings.WEBSOCKET_ENABLED:
        await websocket.close(code=1000, reason="WebSocket服务未启用")
        return

    if len(manager.active_connections) >= settings.WEBSOCKET_MAX_CONNECTIONS:
        await websocket.close(code=1013, reason="服务器连接数已满")
        return

    await manager.connect(websocket)

    try:
        await manager.send_personal({
            "type": "connected",
            "message": "热力图WebSocket连接已建立",
            "config": {
                "update_interval": settings.WEBSOCKET_UPDATE_INTERVAL,
            }
        }, websocket)

        realtime_service = get_realtime_service()

        # 推送热力图数据
        async for dashboard_data in realtime_service.stream_dashboard_data():
            heatmap_data = dashboard_data.get("heatmapData", [])

            message = {
                "type": "heatmap_update",
                "timestamp": dashboard_data["timestamp"],
                "data": {
                    "points": heatmap_data,
                    "totalVisitors": dashboard_data["totalVisitors"],
                }
            }

            await manager.send_personal(message, websocket)

    except WebSocketDisconnect:
        logger.info("热力图WebSocket客户端断开连接")
    except Exception as e:
        logger.error(f"热力图WebSocket错误: {e}")
    finally:
        manager.disconnect(websocket)


@router.get("/ws/stats")
async def get_websocket_stats():
    """
    获取WebSocket连接统计信息

    Returns:
        dict: 连接统计
    """
    return {
        "active_connections": len(manager.active_connections),
        "max_connections": settings.WEBSOCKET_MAX_CONNECTIONS,
        "update_interval": settings.WEBSOCKET_UPDATE_INTERVAL,
        "heartbeat_interval": settings.WEBSOCKET_HEARTBEAT_INTERVAL,
        "enabled": settings.WEBSOCKET_ENABLED,
    }

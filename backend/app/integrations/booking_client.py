"""
酒店预订API客户端 - Mock实现
用于演示和开发环境
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import date, datetime
from app.config.settings import settings

logger = logging.getLogger(__name__)


class MockBookingClient:
    """
    模拟酒店预订客户端

    采用Mock数据方式，适合演示/竞赛项目使用。
    如需接入真实API，可替换为真实API调用。
    """

    def __init__(self):
        self.timeout = 10.0
        # 初始化模拟酒店数据
        self._mock_hotels = self._init_mock_hotels()

    def _init_mock_hotels(self) -> List[Dict[str, Any]]:
        """初始化模拟酒店数据 - 山西主要景点附近酒店"""

        # 太原酒店数据
        taiyuan_hotels = [
            {
                "id": "ty_001",
                "name": "太原并州饭店",
                "city": "太原",
                "district": "迎泽区",
                "address": "迎泽大街219号",
                "lat": 37.87,
                "lon": 112.55,
                "star_rating": 4,
                "hotel_type": "高档型",
                "description": "太原老牌四星级酒店，地理位置优越，交通便利",
                "price_per_night": 388,
                "price_range": "300-500元/晚",
                "amenities": ["免费WiFi", "停车场", "餐厅", "会议室", "健身房"],
                "room_types": [
                    {"type": "标准间", "price": 388, "area": "30㎡"},
                    {"type": "大床房", "price": 428, "area": "32㎡"},
                    {"type": "套房", "price": 688, "area": "55㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.5,
                "review_count": 1234,
                "cleanliness": 4.6,
                "service": 4.4,
                "location_score": 4.8,
                "image_url": "/pictures/hotels/ty_001.jpg",
                "images": [
                    "/pictures/hotels/ty_001.jpg",
                ],
                "phone": "0351-8828888",
                "tags": ["商务", "交通便利", "老牌酒店"],
                "recommendation": "交通便利，适合商务出行和城市观光"
            },
            {
                "id": "ty_002",
                "name": "太原迎泽宾馆",
                "city": "太原",
                "district": "迎泽区",
                "address": "迎泽大街189号",
                "lat": 37.86,
                "lon": 112.54,
                "star_rating": 5,
                "hotel_type": "豪华型",
                "description": "山西国宾馆，接待过众多国内外政要",
                "price_per_night": 688,
                "price_range": "600-900元/晚",
                "amenities": ["免费WiFi", "停车场", "中西餐厅", "会议室", "健身房", "游泳池"],
                "room_types": [
                    {"type": "豪华标间", "price": 688, "area": "35㎡"},
                    {"type": "行政大床房", "price": 888, "area": "40㎡"},
                    {"type": "总统套房", "price": 2888, "area": "120㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.8,
                "review_count": 856,
                "cleanliness": 4.9,
                "service": 4.8,
                "location_score": 5.0,
                "image_url": "/pictures/hotels/ty_002.jpg",
                "phone": "0351-8826666",
                "tags": ["国宾馆", "豪华", "历史底蕴"],
                "recommendation": "山西顶级酒店，体验尊贵服务"
            },
            {
                "id": "ty_003",
                "name": "太原锦江宾馆",
                "city": "太原",
                "district": "杏花岭区",
                "address": "府西街20号",
                "lat": 37.88,
                "lon": 112.56,
                "star_rating": 3,
                "hotel_type": "经济型",
                "description": "干净整洁，价格实惠，交通便利",
                "price_per_night": 198,
                "price_range": "150-250元/晚",
                "amenities": ["免费WiFi", "停车场", "餐厅"],
                "room_types": [
                    {"type": "标准间", "price": 198, "area": "25㎡"},
                    {"type": "大床房", "price": 228, "area": "25㎡"},
                    {"type": "家庭房", "price": 298, "area": "35㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.2,
                "review_count": 2341,
                "cleanliness": 4.3,
                "service": 4.1,
                "location_score": 4.5,
                "image_url": "/pictures/hotels/ty_003.jpg",
                "phone": "0351-3088888",
                "tags": ["经济实惠", "性价比高"],
                "recommendation": "价格实惠，适合预算有限的游客"
            },
        ]

        # 平遥古城酒店数据
        pingyao_hotels = [
            {
                "id": "py_001",
                "name": "平遥云锦成民俗客栈",
                "city": "晋中",
                "district": "平遥古城",
                "address": "平遥古城内衙门街89号",
                "lat": 37.20,
                "lon": 112.18,
                "distance_to_attraction": 0.1,
                "star_rating": 4,
                "hotel_type": "民俗客栈",
                "description": "位于平遥古城内的明清四合院客栈，体验晋商文化",
                "price_per_night": 468,
                "price_range": "400-600元/晚",
                "amenities": ["免费WiFi", "中式早餐", "庭院", "茶室", "文化体验"],
                "room_types": [
                    {"type": "土炕房", "price": 468, "area": "25㎡"},
                    {"type": "标间", "price": 398, "area": "28㎡"},
                    {"type": "家庭房", "price": 588, "area": "40㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.8,
                "review_count": 892,
                "cleanliness": 4.7,
                "service": 4.9,
                "location_score": 5.0,
                "image_url": "/pictures/hotels/py_001.jpg",
                "phone": "0354-5681234",
                "tags": ["民俗客栈", "古城内", "文化体验", "四合院"],
                "recommendation": "住在古城内，感受明清建筑魅力，夜游古城"
            },
            {
                "id": "py_002",
                "name": "平遥天元奎客栈",
                "city": "晋中",
                "district": "平遥古城",
                "address": "平遥古城内西南街头",
                "lat": 37.20,
                "lon": 112.19,
                "distance_to_attraction": 0.2,
                "star_rating": 4,
                "hotel_type": "民俗客栈",
                "description": "百年老字号客栈，保留传统建筑风格",
                "price_per_night": 398,
                "price_range": "350-500元/晚",
                "amenities": ["免费WiFi", "中式早餐", "庭院", "古建筑体验"],
                "room_types": [
                    {"type": "土炕房", "price": 398, "area": "22㎡"},
                    {"type": "标间", "price": 348, "area": "25㎡"},
                    {"type": "豪华套房", "price": 688, "area": "45㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.7,
                "review_count": 654,
                "cleanliness": 4.6,
                "service": 4.8,
                "location_score": 5.0,
                "image_url": "/pictures/hotels/py_002.jpg",
                "phone": "0354-5685678",
                "tags": ["百年老店", "古建筑", "文化体验"],
                "recommendation": "百年老字号，体验传统晋商文化"
            },
            {
                "id": "py_003",
                "name": "平遥古城宾馆",
                "city": "晋中",
                "district": "平遥古城",
                "address": "平遥古城内西大街",
                "lat": 37.20,
                "lon": 112.18,
                "distance_to_attraction": 0.05,
                "star_rating": 3,
                "hotel_type": "经济型",
                "description": "古城内经济型客栈，干净实惠",
                "price_per_night": 268,
                "price_range": "200-350元/晚",
                "amenities": ["免费WiFi", "公共浴室", "庭院"],
                "room_types": [
                    {"type": "土炕房", "price": 268, "area": "20㎡"},
                    {"type": "标间", "price": 298, "area": "22㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.3,
                "review_count": 1123,
                "cleanliness": 4.2,
                "service": 4.4,
                "location_score": 5.0,
                "image_url": "/pictures/hotels/py_003.jpg",
                "phone": "0354-5683456",
                "tags": ["经济实惠", "古城内"],
                "recommendation": "古城内最经济实惠的选择"
            },
        ]

        # 五台山酒店数据
        wutai_hotels = [
            {
                "id": "wt_001",
                "name": "五台山万豪酒店",
                "city": "忻州",
                "district": "五台山景区",
                "address": "五台山风景名胜区台怀镇",
                "lat": 39.03,
                "lon": 113.58,
                "distance_to_attraction": 0.5,
                "star_rating": 5,
                "hotel_type": "豪华型",
                "description": "五台山景区内高端酒店，礼佛祈福的理想之选",
                "price_per_night": 888,
                "price_range": "800-1200元/晚",
                "amenities": ["免费WiFi", "停车场", "中西餐厅", "Spa", "禅修室"],
                "room_types": [
                    {"type": "豪华山景房", "price": 888, "area": "40㎡"},
                    {"type": "行政套房", "price": 1588, "area": "65㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.7,
                "review_count": 456,
                "cleanliness": 4.8,
                "service": 4.7,
                "location_score": 5.0,
                "image_url": "/pictures/hotels/wt_001.jpg",
                "phone": "0350-6543210",
                "tags": ["高端", "礼佛", "山景", "安静"],
                "recommendation": "位于景区内，礼佛方便，环境清幽"
            },
            {
                "id": "wt_002",
                "name": "五台山银帮酒店",
                "city": "忻州",
                "district": "五台山景区",
                "address": "五台山台怀镇杨柏峪村",
                "lat": 39.02,
                "lon": 113.57,
                "distance_to_attraction": 1.0,
                "star_rating": 4,
                "hotel_type": "高档型",
                "description": "佛教文化主题酒店，环境雅致",
                "price_per_night": 568,
                "price_range": "500-700元/晚",
                "amenities": ["免费WiFi", "停车场", "素食餐厅", "佛堂", "禅修室"],
                "room_types": [
                    {"type": "标准间", "price": 568, "area": "30㎡"},
                    {"type": "大床房", "price": 628, "area": "32㎡"},
                    {"type": "套房", "price": 988, "area": "50㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.6,
                "review_count": 678,
                "cleanliness": 4.7,
                "service": 4.6,
                "location_score": 4.8,
                "image_url": "/pictures/hotels/wt_002.jpg",
                "phone": "0350-6549876",
                "tags": ["佛教文化", "素食", "禅修"],
                "recommendation": "佛教文化主题酒店，适合礼佛修行"
            },
            {
                "id": "wt_003",
                "name": "五台山农家院",
                "city": "忻州",
                "district": "五台山景区",
                "address": "五台山台怀镇",
                "lat": 39.03,
                "lon": 113.58,
                "distance_to_attraction": 0.8,
                "star_rating": 2,
                "hotel_type": "经济型",
                "description": "当地农家院，体验淳朴民风",
                "price_per_night": 168,
                "price_range": "100-200元/晚",
                "amenities": ["公共浴室", "农家菜", "院子"],
                "room_types": [
                    {"type": "土炕房", "price": 168, "area": "15㎡"},
                    {"type": "标间", "price": 198, "area": "18㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.0,
                "review_count": 234,
                "cleanliness": 3.9,
                "service": 4.1,
                "location_score": 4.5,
                "image_url": "/pictures/hotels/wt_003.jpg",
                "phone": "0350-6541234",
                "tags": ["农家院", "经济实惠", "体验当地生活"],
                "recommendation": "最经济实惠的选择，体验当地农家生活"
            },
        ]

        # 大同酒店数据
        datong_hotels = [
            {
                "id": "dt_001",
                "name": "大同云冈建国宾馆",
                "city": "大同",
                "district": "云冈区",
                "address": "云冈路1号",
                "lat": 40.08,
                "lon": 113.15,
                "distance_to_attraction": 8.0,
                "star_rating": 4,
                "hotel_type": "高档型",
                "description": "近云冈石窟，方便游览石窟奇观",
                "price_per_night": 428,
                "price_range": "400-500元/晚",
                "amenities": ["免费WiFi", "停车场", "餐厅", "接送服务"],
                "room_types": [
                    {"type": "标准间", "price": 428, "area": "32㎡"},
                    {"type": "大床房", "price": 468, "area": "32㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.5,
                "review_count": 678,
                "cleanliness": 4.6,
                "service": 4.4,
                "location_score": 4.7,
                "image_url": "/pictures/hotels/dt_001.jpg",
                "phone": "0352-5208888",
                "tags": ["商务", "近景区", "性价比高"],
                "recommendation": "距离云冈石窟近，方便游览"
            },
            {
                "id": "dt_002",
                "name": "大同宾馆",
                "city": "大同",
                "district": "城区",
                "address": "迎宾街16号",
                "lat": 40.09,
                "lon": 113.30,
                "distance_to_attraction": 20.0,
                "star_rating": 4,
                "hotel_type": "高档型",
                "description": "大同市中心老牌酒店，交通便利",
                "price_per_night": 368,
                "price_range": "350-450元/晚",
                "amenities": ["免费WiFi", "停车场", "餐厅", "会议室"],
                "room_types": [
                    {"type": "标准间", "price": 368, "area": "30㎡"},
                    {"type": "大床房", "price": 398, "area": "32㎡"},
                    {"type": "套房", "price": 688, "area": "55㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.4,
                "review_count": 987,
                "cleanliness": 4.5,
                "service": 4.3,
                "location_score": 4.6,
                "image_url": "/pictures/hotels/dt_002.jpg",
                "phone": "0352-5206666",
                "tags": ["市中心", "老牌酒店", "交通便利"],
                "recommendation": "市中心位置，购物吃饭方便"
            },
            {
                "id": "dt_003",
                "name": "大同如家快捷酒店",
                "city": "大同",
                "district": "城区",
                "address": "迎宾西路",
                "lat": 40.08,
                "lon": 113.29,
                "distance_to_attraction": 18.0,
                "star_rating": 2,
                "hotel_type": "经济型",
                "description": "经济型连锁酒店，干净实惠",
                "price_per_night": 168,
                "price_range": "150-200元/晚",
                "amenities": ["免费WiFi", "停车场", "早餐"],
                "room_types": [
                    {"type": "标准间", "price": 168, "area": "20㎡"},
                    {"type": "大床房", "price": 188, "area": "20㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "rating": 4.1,
                "review_count": 1543,
                "cleanliness": 4.2,
                "service": 4.0,
                "location_score": 4.3,
                "image_url": "/pictures/hotels/dt_003.jpg",
                "phone": "0352-5201234",
                "tags": ["连锁酒店", "经济实惠"],
                "recommendation": "经济实惠的选择，连锁品质保证"
            },
        ]

        # 合并所有酒店数据
        all_hotels = (
            taiyuan_hotels +
            pingyao_hotels +
            wutai_hotels +
            datong_hotels
        )

        return all_hotels

    async def search_hotels(
        self,
        city: Optional[str] = None,
        check_in: Optional[date] = None,
        check_out: Optional[date] = None,
        guests: int = 2,
        price_min: Optional[int] = None,
        price_max: Optional[int] = None,
        hotel_type: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        搜索酒店

        Args:
            city: 城市名称
            check_in: 入住日期
            check_out: 退房日期
            guests: 客人数
            price_min: 最低价格
            price_max: 最高价格
            hotel_type: 酒店类型
            limit: 返回数量限制

        Returns:
            酒店列表
        """
        try:
            hotels = self._mock_hotels.copy()

            # 城市筛选
            if city:
                city_map = {
                    "太原": "太原",
                    "晋中": "晋中",
                    "忻州": "忻州",
                    "大同": "大同",
                    "平遥": "晋中",
                    "五台山": "忻州"
                }
                filter_city = city_map.get(city, city)
                hotels = [h for h in hotels if h["city"] == filter_city]

            # 价格筛选
            if price_min is not None:
                hotels = [h for h in hotels if h["price_per_night"] >= price_min]
            if price_max is not None:
                hotels = [h for h in hotels if h["price_per_night"] <= price_max]

            # 酒店类型筛选
            if hotel_type:
                hotels = [h for h in hotels if h["hotel_type"] == hotel_type]

            # 按评分排序
            hotels.sort(key=lambda x: x["rating"], reverse=True)

            return hotels[:limit]

        except Exception as e:
            logger.error(f"Error searching hotels: {e}")
            return []

    async def get_hotel_detail(self, hotel_id: str) -> Optional[Dict[str, Any]]:
        """
        获取酒店详情

        Args:
            hotel_id: 酒店ID

        Returns:
            酒店详情
        """
        for hotel in self._mock_hotels:
            if hotel["id"] == hotel_id:
                # 添加一些额外的详情信息
                detail = hotel.copy()
                detail.update({
                    "nearby_attractions": self._get_nearby_attractions(hotel),
                    "policies": self._get_hotel_policies(),
                    "reviews": self._get_sample_reviews(hotel_id)
                })
                return detail
        return None

    def _get_nearby_attractions(self, hotel: Dict) -> List[Dict]:
        """获取附近景点"""
        # 根据城市返回附近景点
        city_attractions = {
            "太原": [
                {"name": "晋祠", "distance": "15km", "driving_time": "20分钟"},
                {"name": "山西博物院", "distance": "5km", "driving_time": "10分钟"},
                {"name": "双塔寺", "distance": "3km", "driving_time": "8分钟"}
            ],
            "晋中": [
                {"name": "平遥古城", "distance": "0.1km", "driving_time": "步行1分钟"},
                {"name": "乔家大院", "distance": "30km", "driving_time": "40分钟"},
                {"name": "王家大院", "distance": "40km", "driving_time": "50分钟"}
            ],
            "忻州": [
                {"name": "五台山", "distance": "0.5km", "driving_time": "步行10分钟"},
                {"name": "黛螺顶", "distance": "1km", "driving_time": "步行15分钟"},
                {"name": "塔院寺", "distance": "0.8km", "driving_time": "步行12分钟"}
            ],
            "大同": [
                {"name": "云冈石窟", "distance": "8km", "driving_time": "15分钟"},
                {"name": "悬空寺", "distance": "80km", "driving_time": "1.5小时"},
                {"name": "华严寺", "distance": "5km", "driving_time": "10分钟"}
            ]
        }
        return city_attractions.get(hotel["city"], [])

    def _get_hotel_policies(self) -> Dict:
        """获取酒店政策"""
        return {
            "check_in_policy": "14:00后入住，凭身份证办理",
            "check_out_policy": "12:00前退房，超时加收费用",
            "cancellation_policy": "入住前18:00前可免费取消",
            "payment_policy": "支持在线支付、到店付现金",
            "child_policy": "儿童1.2米以下不占床位免费",
            "pet_policy": "部分房型可携带宠物，需提前咨询"
        }

    def _get_sample_reviews(self, hotel_id: str) -> List[Dict]:
        """获取示例评论"""
        return [
            {
                "user": "游客A",
                "rating": 5,
                "date": "2025-01-20",
                "content": "位置很好，离景点很近，服务态度也很好"
            },
            {
                "user": "游客B",
                "rating": 4,
                "date": "2025-01-18",
                "content": "房间干净整洁，设施齐全，性价比不错"
            },
            {
                "user": "游客C",
                "rating": 5,
                "date": "2025-01-15",
                "content": "非常满意的住宿体验，下次还会再来"
            }
        ]

    async def check_availability(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guests: int = 2
    ) -> Dict[str, Any]:
        """
        检查酒店可用性

        Args:
            hotel_id: 酒店ID
            check_in: 入住日期
            check_out: 退房日期
            guests: 客人数

        Returns:
            可用性信息
        """
        hotel = await self.get_hotel_detail(hotel_id)
        if not hotel:
            return {"available": False, "message": "酒店不存在"}

        # 模拟可用性检查（实际应该查询数据库）
        nights = (check_out - check_in).days
        if nights <= 0:
            return {"available": False, "message": "退房日期必须晚于入住日期"}

        # 计算总价格
        total_price_base = hotel["price_per_night"] * nights

        # 模拟房态（随机返回可用房型）
        import random
        available_rooms = []
        for room in hotel["room_types"]:
            if random.random() > 0.1:  # 90%概率有房
                available_rooms.append({
                    **room,
                    "available": True,
                    "total_price": room["price"] * nights
                })

        return {
            "available": len(available_rooms) > 0,
            "hotel_id": hotel_id,
            "hotel_name": hotel["name"],
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "nights": nights,
            "available_rooms": available_rooms,
            "message": "有房" if available_rooms else "暂无空房"
        }

    async def create_booking(
        self,
        hotel_id: str,
        check_in: date,
        check_out: date,
        guest_name: str,
        guest_phone: str,
        room_type: str,
        guests: int = 2,
        special_requests: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        创建预订（模拟）

        Args:
            hotel_id: 酒店ID
            check_in: 入住日期
            check_out: 退房日期
            guest_name: 客人姓名
            guest_phone: 客人电话
            room_type: 房型
            guests: 客人数
            special_requests: 特殊要求

        Returns:
            预订结果
        """
        # 检查酒店是否存在
        hotel = await self.get_hotel_detail(hotel_id)
        if not hotel:
            return {
                "success": False,
                "message": "酒店不存在"
            }

        # 检查可用性
        availability = await self.check_availability(
            hotel_id, check_in, check_out, guests
        )

        if not availability["available"]:
            return {
                "success": False,
                "message": "该时段暂无空房"
            }

        # 查找房型价格
        room_price = 0
        for room in hotel["room_types"]:
            if room["type"] == room_type:
                room_price = room["price"]
                break

        if room_price == 0:
            return {
                "success": False,
                "message": "房型不存在"
            }

        # 计算总价格
        nights = (check_out - check_in).days
        total_price = room_price * nights

        # 生成模拟预订号
        import uuid
        booking_id = f"BKG{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:8].upper()}"

        # 返回预订成功信息
        return {
            "success": True,
            "booking_id": booking_id,
            "hotel_name": hotel["name"],
            "hotel_address": hotel["address"],
            "hotel_phone": hotel["phone"],
            "room_type": room_type,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "nights": nights,
            "guest_name": guest_name,
            "guest_phone": guest_phone,
            "total_price": total_price,
            "status": "confirmed",
            "message": "预订成功！",
            "booking_time": datetime.now().isoformat(),
            "special_requests": special_requests
        }


# 创建客户端实例
def create_booking_client():
    """创建酒店预订客户端"""
    return MockBookingClient()

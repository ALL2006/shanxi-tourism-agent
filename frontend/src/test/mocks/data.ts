/**
 * Mock 数据文件
 * 用于测试的模拟数据
 */
import type {
  Attraction,
  Hotel,
  HotelDetail,
  WeatherAlert,
  ChatMessage,
  ChatResponse,
  ItineraryPlan,
  BookingResult,
  AvailabilityResult,
} from '../../types'

// ==================== Mock 景点数据 ====================

export const mockAttractions: Attraction[] = [
  {
    id: 'pingyao',
    name: '平遥古城',
    city: '晋中',
    description: '世界文化遗产，保存完整的明清古建筑群',
    rating: 4.8,
    tags: ['古建筑', '世界遗产', '历史'],
    image_url: 'https://example.com/pingyao.jpg',
  },
  {
    id: 'yungang',
    name: '云冈石窟',
    city: '大同',
    description: '世界文化遗产，中国四大石窟之一',
    rating: 4.9,
    tags: ['石窟', '世界遗产', '佛教'],
    image_url: 'https://example.com/yungang.jpg',
  },
  {
    id: 'jinci',
    name: '晋祠',
    city: '太原',
    description: '中国现存最早的皇家祭祀园林',
    rating: 4.7,
    tags: ['古建筑', '园林', '历史'],
    image_url: 'https://example.com/jinci.jpg',
  },
  {
    id: 'hukou',
    name: '壶口瀑布',
    city: '临汾',
    description: '中国第二大瀑布，黄河上壮观的瀑布群',
    rating: 4.6,
    tags: ['自然风光', '瀑布', '黄河'],
    image_url: 'https://example.com/hukou.jpg',
  },
  {
    id: 'wutai',
    name: '五台山',
    city: '忻州',
    description: '中国四大佛教名山之一，世界文化遗产',
    rating: 4.9,
    tags: ['佛教', '世界遗产', '山地'],
    image_url: 'https://example.com/wutai.jpg',
  },
  {
    id: 'yingxian',
    name: '应县木塔',
    city: '朔州',
    description: '世界上现存最高的木结构楼阁式建筑',
    rating: 4.5,
    tags: ['古建筑', '佛教', '木结构'],
    image_url: 'https://example.com/yingxian.jpg',
  },
]

export const mockAttractionById: Record<string, Attraction> = Object.fromEntries(
  mockAttractions.map((a) => [a.id, a])
)

// ==================== Mock 酒店数据 ====================

export const mockHotels: Hotel[] = [
  {
    id: 'hotel-1',
    name: '平遥古城客栈',
    city: '晋中',
    district: '平遥县',
    address: '平遥古城内南大街88号',
    star_rating: 4,
    hotel_type: '民俗客栈',
    description: '位于平遥古城内，明清风格装修，体验古朴晋商文化',
    price_per_night: 380,
    price_range: '300-500',
    amenities: ['WiFi', '停车场', '早餐', '空调', '暖气'],
    room_types: [
      { type: '标准间', price: 380, area: '25㎡' },
      { type: '大床房', price: 450, area: '30㎡' },
      { type: '家庭房', price: 580, area: '40㎡' },
    ],
    check_in_time: '14:00',
    check_out_time: '12:00',
    rating: 4.7,
    review_count: 256,
    cleanliness: 4.8,
    service: 4.6,
    location_score: 4.9,
    image_url: 'https://example.com/hotel1.jpg',
    phone: '0354-1234567',
    tags: ['古建筑', '文化体验', '市中心'],
    recommendation: '位于古城核心区，出行便利',
  },
  {
    id: 'hotel-2',
    name: '大同云冈大酒店',
    city: '大同',
    district: '矿区',
    address: '云冈区云冈路1号',
    star_rating: 5,
    hotel_type: '商务酒店',
    description: '五星级商务酒店，距云冈石窟仅10分钟车程',
    price_per_night: 680,
    price_range: '500-800',
    amenities: ['WiFi', '停车场', '早餐', '健身房', '游泳池', '会议室'],
    room_types: [
      { type: '豪华房', price: 680, area: '35㎡' },
      { type: '套房', price: 1200, area: '60㎡' },
    ],
    check_in_time: '14:00',
    check_out_time: '12:00',
    rating: 4.8,
    review_count: 189,
    cleanliness: 4.9,
    service: 4.7,
    location_score: 4.5,
    image_url: 'https://example.com/hotel2.jpg',
    phone: '0352-7654321',
    tags: ['商务', '豪华', '近景点'],
  },
  {
    id: 'hotel-3',
    name: '太原晋祠宾馆',
    city: '太原',
    district: '晋源区',
    address: '晋源区晋祠镇',
    star_rating: 4,
    hotel_type: '度假酒店',
    description: '园林式度假酒店，毗邻晋祠景区',
    price_per_night: 480,
    price_range: '400-600',
    amenities: ['WiFi', '停车场', '早餐', '花园'],
    room_types: [
      { type: '园景房', price: 480, area: '30㎡' },
      { type: '别墅', price: 880, area: '80㎡' },
    ],
    check_in_time: '14:00',
    check_out_time: '12:00',
    rating: 4.6,
    review_count: 142,
    cleanliness: 4.7,
    service: 4.5,
    location_score: 4.8,
    image_url: 'https://example.com/hotel3.jpg',
    phone: '0351-9876543',
    tags: ['度假', '园林', '近景点'],
  },
]

export const mockHotelById: Record<string, HotelDetail> = {
  'hotel-1': {
    ...mockHotels[0],
    nearby_attractions: [
      { name: '平遥古城墙', distance: '500m', driving_time: '5分钟' },
      { name: '日升昌票号', distance: '300m', driving_time: '3分钟' },
      { name: '县衙', distance: '600m', driving_time: '6分钟' },
    ],
    policies: {
      check_in_policy: '14:00后入住，凭有效证件办理',
      check_out_policy: '12:00前退房，超时按小时计费',
      cancellation_policy: '入住当日18:00前可免费取消',
      payment_policy: '支持现金、刷卡、移动支付',
    },
    reviews: [
      {
        user: '游客A',
        rating: 5,
        date: '2024-12-01',
        content: '位置很好，就在古城里，晚上很安静',
      },
      {
        user: '游客B',
        rating: 4,
        date: '2024-11-28',
        content: '装修有特色，就是房间有点小',
      },
    ],
  },
  'hotel-2': {
    ...mockHotels[1],
    nearby_attractions: [
      { name: '云冈石窟', distance: '8km', driving_time: '10分钟' },
      { name: '大同博物馆', distance: '5km', driving_time: '8分钟' },
    ],
    policies: {
      check_in_policy: '14:00后入住',
      check_out_policy: '12:00前退房',
      cancellation_policy: '入住前一日18:00前可免费取消',
      payment_policy: '支持现金、刷卡、移动支付',
    },
    reviews: [
      {
        user: '商务旅客',
        rating: 5,
        date: '2024-12-05',
        content: '商务设施齐全，服务专业',
      },
    ],
  },
  'hotel-3': {
    ...mockHotels[2],
    nearby_attractions: [
      { name: '晋祠', distance: '1km', driving_time: '2分钟' },
      { name: '天龙山石窟', distance: '5km', driving_time: '10分钟' },
    ],
    policies: {
      check_in_policy: '14:00后入住',
      check_out_policy: '12:00前退房',
      cancellation_policy: '入住前一日18:00前可免费取消',
      payment_policy: '支持现金、刷卡、移动支付',
    },
    reviews: [
      {
        user: '度假游客',
        rating: 4,
        date: '2024-11-20',
        content: '环境很美，适合放松',
      },
    ],
  },
}

// ==================== Mock 天气预警数据 ====================

export const mockWeatherAlerts: WeatherAlert[] = [
  {
    id: 'alert-1',
    severity: 'warning',
    category: 'weather_severe',
    title: '暴雨黄色预警',
    message: '预计未来24小时内，晋中、阳泉部分地区将有暴雨，局部地区大暴雨',
    affected_cities: ['太原', '晋中', '阳泉'],
    tourism_impact: '山区景区可能关闭，户外活动需注意安全，建议室内参观',
    actionable_advice: [
      '携带雨具，注意防滑',
      '避免前往山区景区',
      '关注景区开放信息',
      '合理安排行程，优先选择室内景点',
    ],
    valid_from: '2025-01-28T08:00:00',
    valid_until: '2025-01-29T08:00:00',
    source: '山西省气象台',
    metadata: {},
  },
  {
    id: 'alert-2',
    severity: 'info',
    category: 'weather_normal',
    title: '天气提示',
    message: '未来三天全省天气晴好，适宜旅游',
    affected_cities: ['全省'],
    tourism_impact: '天气条件良好，适合开展各类旅游活动',
    actionable_advice: [
      '适合户外活动',
      '注意防晒',
      '早晚温差较大，适当增减衣物',
    ],
    valid_from: '2025-01-28T08:00:00',
    valid_until: '2025-01-31T08:00:00',
    source: '山西省气象台',
    metadata: {},
  },
]

export const emptyWeatherAlerts: WeatherAlert[] = []

// ==================== Mock 聊天数据 ====================

export const mockInitialChatMessage: ChatMessage = {
  role: 'assistant',
  content: '您好！我是山西智慧文旅助手。我可以帮您规划行程、推荐景点、提供旅游咨询。请问有什么可以帮您？',
  suggestions: ['推荐山西必游景点', '如何规划三日游', '山西特色美食', '住宿推荐'],
}

export const mockChatMessages: ChatMessage[] = [
  mockInitialChatMessage,
  {
    role: 'user',
    content: '推荐山西必游景点',
  },
  {
    role: 'assistant',
    content: '山西有众多精彩的旅游景点，以下是一些必游景点推荐：\n\n1. 云冈石窟（大同）- 世界文化遗产，中国四大石窟之一\n2. 平遥古城（晋中）- 完整的明清古建筑群，世界文化遗产\n3. 五台山（忻州）- 中国四大佛教名山之一\n4. 壶口瀑布（临汾）- 黄河上壮观的瀑布\n5. 晋祠（太原）- 中国现存最早的皇家祭祀园林',
    suggestions: ['详细介绍云冈石窟', '平遥古城游玩攻略', '五台山住宿推荐'],
  },
]

export const mockChatResponse: ChatResponse = {
  reply: '根据您的需求，我为您推荐以下景点：平遥古城、云冈石窟、五台山等。',
  suggestions: ['详细介绍平遥古城', '云冈石窟游玩攻略', '预订附近酒店'],
  data: {
    attractions: ['pingyao', 'yungang', 'wutai'],
  },
}

// ==================== Mock 行程规划数据 ====================

export const mockItineraryPlan: ItineraryPlan = {
  days: 3,
  overview: '探索山西古建筑文化与自然风光的完美结合之旅',
  plans: [
    {
      day: 1,
      city: '太原',
      route: '太原市区一日游',
      morning: {
        attraction: '晋祠',
        description: '中国现存最早的皇家祭祀园林，有千年历史',
        duration: '2-3小时',
        tips: '建议请导游讲解，了解更多历史故事',
      },
      lunch: {
        restaurant: '太原面食店',
        specialty: '刀削面、猫耳朵、剔尖',
      },
      afternoon: {
        attraction: '山西博物院',
        description: '了解山西五千年历史文化，馆藏丰富',
        duration: '2-3小时',
      },
      dinner: {
        restaurant: '老太原菜馆',
        specialty: '过油肉、莜面栲栳栳、太原头脑',
      },
      accommodation: {
        area: '迎泽区',
        type: '商务酒店',
        price_range: '300-500元/晚',
      },
      transportation: {
        method: '市内公交+打车',
        distance: '约20公里',
        time: '全天',
      },
    },
    {
      day: 2,
      city: '晋中',
      route: '平遥古城一日游',
      morning: {
        attraction: '平遥古城墙',
        description: '中国现存最完整的明清古城墙',
        duration: '1-2小时',
        tips: '可以租自行车环城墙游览',
      },
      lunch: {
        restaurant: '平遥老菜馆',
        specialty: '平遥牛肉、长山药',
      },
      afternoon: {
        attraction: '日升昌票号',
        description: '中国第一家票号，银行业鼻祖',
        duration: '1-2小时',
      },
      dinner: {
        restaurant: '古城客栈',
        specialty: '平遥八碗八碟',
      },
      accommodation: {
        area: '平遥古城内',
        type: '民俗客栈',
        price_range: '300-500元/晚',
      },
      transportation: {
        method: '高铁+景区交通',
        distance: '约100公里',
        time: '约1.5小时',
      },
    },
    {
      day: 3,
      city: '大同',
      route: '云冈石窟一日游',
      morning: {
        attraction: '云冈石窟',
        description: '世界文化遗产，北魏时期石窟艺术宝库',
        duration: '3-4小时',
        tips: '建议租讲解器或请导游',
      },
      lunch: {
        restaurant: '大同饭庄',
        specialty: '大同刀削面、烧麦',
      },
      afternoon: {
        attraction: '华严寺',
        description: '辽金时期建筑，中国古代建筑杰作',
        duration: '2小时',
      },
      dinner: {
        restaurant: '大同老菜馆',
        specialty: '大同羊杂、莜面窝窝',
      },
      accommodation: {
        area: '大同市区',
        type: '商务酒店',
        price_range: '400-600元/晚',
      },
      transportation: {
        method: '高铁+打车',
        distance: '约280公里',
        time: '约2小时',
      },
    },
  ],
  tips: [
    '提前预订热门景点门票，避免排队',
    '穿舒适的步行鞋，景区步行较多',
    '带好身份证件，景区入园需要',
    '注意山西早晚温差，适当增减衣物',
    '尊重当地文化和宗教习俗',
  ],
  budget: {
    tickets: '200-300元',
    accommodation: '900-1500元',
    dining: '300-500元',
    transportation: '100-200元',
  },
}

// 旧格式的行程规划数据（用于测试向后兼容）
export const mockLegacyItineraryPlan = {
  days: 2,
  plans: [
    {
      day: 1,
      city: '太原',
      activities: ['晋祠', '山西博物院'],
    },
    {
      day: 2,
      city: '平遥',
      activities: ['平遥古城', '日升昌票号'],
    },
  ],
}

// ==================== Mock 预订数据 ====================

export const mockBookingResult: BookingResult = {
  success: true,
  booking_id: 'BK2025012800001',
  hotel_name: '平遥古城客栈',
  hotel_address: '平遥古城内南大街88号',
  hotel_phone: '0354-1234567',
  room_type: '标准间',
  check_in: '2025-02-01',
  check_out: '2025-02-03',
  nights: 2,
  guest_name: '张三',
  guest_phone: '13800138000',
  total_price: 760,
  status: 'confirmed',
  message: '预订成功',
  booking_time: '2025-01-28T10:30:00',
  special_requests: '希望安排安静房间',
}

export const mockBookingFailed: BookingResult = {
  success: false,
  message: '预订失败：房间已满',
}

export const mockAvailabilityResult: AvailabilityResult = {
  available: true,
  hotel_id: 'hotel-1',
  hotel_name: '平遥古城客栈',
  check_in: '2025-02-01',
  check_out: '2025-02-03',
  nights: 2,
  available_rooms: [
    { type: '标准间', price: 380, area: '25㎡', available: true, total_price: 760 },
    { type: '大床房', price: 450, area: '30㎡', available: true, total_price: 900 },
  ],
  message: '房间可用',
}

export const mockAvailabilityNotAvailable: AvailabilityResult = {
  available: false,
  hotel_id: 'hotel-1',
  hotel_name: '平遥古城客栈',
  check_in: '2025-02-01',
  check_out: '2025-02-03',
  nights: 2,
  message: '指定日期内无可用房间',
}

// ==================== Mock 推荐数据 ====================

export const mockRecommendedAttractions = [
  {
    id: 'rec-1',
    name: '云冈石窟',
    type: 'attraction',
    city: '大同',
    tags: ['石窟', '世界遗产', '佛教'],
    confidence: 0.95,
    reason: '根据您对历史文化的兴趣推荐',
    rating: 4.9,
    description: '世界文化遗产，中国四大石窟之一',
  },
  {
    id: 'rec-2',
    name: '平遥古城',
    type: 'attraction',
    city: '晋中',
    tags: ['古建筑', '世界遗产', '历史'],
    confidence: 0.92,
    reason: '热门景点，评分极高',
    rating: 4.8,
    description: '世界文化遗产，保存完整的明清古建筑群',
  },
]

export const mockRecommendedHotels = [
  {
    id: 'rec-h1',
    name: '平遥古城客栈',
    type: 'hotel',
    city: '晋中',
    tags: ['民俗客栈', '文化体验'],
    confidence: 0.88,
    reason: '位于景区内，体验独特',
    price_range: '300-500',
    rating: 4.7,
  },
]

export const mockRecommendedFood = [
  {
    id: 'rec-f1',
    name: '平遥牛肉',
    type: 'food',
    city: '晋中',
    tags: ['特色美食', '特产'],
    confidence: 0.90,
    reason: '山西特色美食，值得品尝',
    price: '50-100元',
  },
]

// ==================== Mock 实时信息数据 ====================

export const mockRealtimeInfo = {
  weather: {
    current: {
      city: '太原',
      temperature: 5,
      condition: '晴',
      humidity: 45,
      wind: '东北风3级',
    },
    forecast: [
      { date: '2025-01-29', high: 8, low: -3, condition: '晴' },
      { date: '2025-01-30', high: 6, low: -5, condition: '多云' },
    ],
  },
  alerts: mockWeatherAlerts,
  visitor_stats: {
    total_today: 125000,
    total_yesterday: 118000,
    popular_spots: [
      { name: '平遥古城', visitors: 25000 },
      { name: '云冈石窟', visitors: 18000 },
      { name: '五台山', visitors: 15000 },
    ],
  },
}

"""
生成山西酒店数据（基于真实地区信息）
用于学习演示项目
"""
import json

# 基于真实山西地区生成的酒店数据
cities_hotels = {
    '太原': [
        {'name': '太原湖滨国际大酒店', 'district': '迎泽区', 'price': 580, 'star': 5, 'type': '高档型'},
        {'name': '太原并州饭店', 'district': '杏花岭区', 'price': 420, 'star': 4, 'type': '高档型'},
        {'name': '太原铁道大厦', 'district': '杏花岭区', 'price': 350, 'star': 4, 'type': '舒适型'},
        {'name': '太原金蓉酒店', 'district': '迎泽区', 'price': 280, 'star': 3, 'type': '经济型'},
        {'name': '太原晋祠宾馆', 'district': '晋源区', 'price': 380, 'star': 4, 'type': '舒适型'},
        {'name': '山西大酒店', 'district': '迎泽区', 'price': 450, 'star': 4, 'type': '高档型'},
        {'name': '太原如家快捷火车站店', 'district': '杏花岭区', 'price': 180, 'star': 2, 'type': '经济型'},
        {'name': '太原汉庭酒店亲贤店', 'district': '小店区', 'price': 220, 'star': 3, 'type': '经济型'},
    ],
    '大同': [
        {'name': '大同云冈大酒店', 'district': '城区', 'price': 480, 'star': 4, 'type': '高档型'},
        {'name': '大同魏都酒店', 'district': '城区', 'price': 380, 'star': 4, 'type': '舒适型'},
        {'name': '大同云冈美高酒店', 'district': '矿区', 'price': 520, 'star': 5, 'type': '高档型'},
        {'name': '大同宾馆', 'district': '城区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '大同云冈建国宾馆', 'district': '城区', 'price': 420, 'star': 4, 'type': '高档型'},
        {'name': '悬空寺农家客栈', 'district': '浑源县', 'price': 200, 'star': 2, 'type': '民俗客栈'},
    ],
    '晋中': [
        {'name': '平遥古城客栈', 'district': '平遥县', 'price': 380, 'star': 4, 'type': '民俗客栈'},
        {'name': '平遥一得客栈', 'district': '平遥县', 'price': 320, 'star': 3, 'type': '民俗客栈'},
        {'name': '平遥天元奎客栈', 'district': '平遥县', 'price': 350, 'star': 4, 'type': '民俗客栈'},
        {'name': '晋中榆次君豪国际酒店', 'district': '榆次区', 'price': 420, 'star': 4, 'type': '高档型'},
        {'name': '乔家大院民俗客栈', 'district': '祁县', 'price': 350, 'star': 3, 'type': '民俗客栈'},
        {'name': '王家大院客栈', 'district': '灵石县', 'price': 320, 'star': 3, 'type': '民俗客栈'},
        {'name': '晋中海鑫酒店', 'district': '榆次区', 'price': 280, 'star': 3, 'type': '舒适型'},
        {'name': '晋中田森嘉悦酒店', 'district': '榆次区', 'price': 360, 'star': 4, 'type': '舒适型'},
    ],
    '忻州': [
        {'name': '五台山友谊宾馆', 'district': '五台县', 'price': 450, 'star': 4, 'type': '高档型'},
        {'name': '五台山万豪酒店', 'district': '五台县', 'price': 580, 'star': 5, 'type': '豪华型'},
        {'name': '五台山佛国宾馆', 'district': '五台县', 'price': 380, 'star': 3, 'type': '舒适型'},
        {'name': '五台山金都酒店', 'district': '五台县', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '忻州顿村温泉酒店', 'district': '顿村', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '忻州宾馆', 'district': '忻府区', 'price': 260, 'star': 3, 'type': '经济型'},
        {'name': '芦芽山景区酒店', 'district': '宁武县', 'price': 280, 'star': 3, 'type': '舒适型'},
    ],
    '运城': [
        {'name': '运城金鑫大酒店', 'district': '盐湖区', 'price': 380, 'star': 4, 'type': '高档型'},
        {'name': '运城建国饭店', 'district': '盐湖区', 'price': 320, 'star': 4, 'type': '舒适型'},
        {'name': '关帝家客栈', 'district': '解州镇', 'price': 280, 'star': 3, 'type': '民俗客栈'},
        {'name': '运城诺富特酒店', 'district': '盐湖区', 'price': 450, 'star': 4, 'type': '高档型'},
        {'name': '永乐宫客栈', 'district': '芮城县', 'price': 240, 'star': 3, 'type': '民俗客栈'},
        {'name': '运城空港酒店', 'district': '盐湖区', 'price': 350, 'star': 4, 'type': '舒适型'},
        {'name': '鹳雀楼客栈', 'district': '永济市', 'price': 260, 'star': 3, 'type': '民俗客栈'},
    ],
    '临汾': [
        {'name': '临汾金都花园大酒店', 'district': '尧都区', 'price': 380, 'star': 4, 'type': '高档型'},
        {'name': '临汾悦雅酒店', 'district': '尧都区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '壶口瀑布宾馆', 'district': '吉县', 'price': 350, 'star': 3, 'type': '舒适型'},
        {'name': '临汾宾馆', 'district': '尧都区', 'price': 260, 'star': 3, 'type': '经济型'},
        {'name': '洪洞大槐树客栈', 'district': '洪洞县', 'price': 280, 'star': 3, 'type': '民俗客栈'},
        {'name': '尧庙酒店', 'district': '尧都区', 'price': 300, 'star': 3, 'type': '舒适型'},
    ],
    '晋城': [
        {'name': '晋城金辇大酒店', 'district': '城区', 'price': 420, 'star': 4, 'type': '高档型'},
        {'name': '晋城太阳宾馆', 'district': '城区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '皇城相府客栈', 'district': '北留镇', 'price': 380, 'star': 4, 'type': '民俗客栈'},
        {'name': '晋城兰花大酒店', 'district': '城区', 'price': 350, 'star': 3, 'type': '舒适型'},
        {'name': '珏山客栈', 'district': '泽州县', 'price': 260, 'star': 3, 'type': '民俗客栈'},
        {'name': '晋城高都大酒店', 'district': '城区', 'price': 300, 'star': 3, 'type': '舒适型'},
    ],
    '长治': [
        {'name': '长治金威大酒店', 'district': '城区', 'price': 380, 'star': 4, 'type': '高档型'},
        {'name': '长治宾馆', 'district': '城区', 'price': 300, 'star': 3, 'type': '舒适型'},
        {'name': '太行山大峡谷酒店', 'district': '壶关县', 'price': 420, 'star': 4, 'type': '舒适型'},
        {'name': '长治益东酒店', 'district': '城区', 'price': 350, 'star': 3, 'type': '舒适型'},
        {'name': '通天峡客栈', 'district': '平顺县', 'price': 280, 'star': 3, 'type': '民俗客栈'},
        {'name': '黄崖洞酒店', 'district': '黎城县', 'price': 320, 'star': 3, 'type': '舒适型'},
    ],
    '朔州': [
        {'name': '朔州宾馆', 'district': '朔城区', 'price': 280, 'star': 3, 'type': '舒适型'},
        {'name': '朔州万豪大酒店', 'district': '朔城区', 'price': 350, 'star': 3, 'type': '舒适型'},
        {'name': '应县木塔客栈', 'district': '应县', 'price': 240, 'star': 3, 'type': '民俗客栈'},
        {'name': '朔州迎宾馆', 'district': '朔城区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '崇福寺客栈', 'district': '朔城区', 'price': 220, 'star': 2, 'type': '经济型'},
    ],
    '阳泉': [
        {'name': '阳泉宾馆', 'district': '城区', 'price': 280, 'star': 3, 'type': '舒适型'},
        {'name': '阳泉大酒店', 'district': '城区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '娘子关客栈', 'district': '平定县', 'price': 260, 'star': 3, 'type': '民俗客栈'},
        {'name': '藏山景区酒店', 'district': '盂县', 'price': 300, 'star': 3, 'type': '舒适型'},
        {'name': '阳泉泉美国际酒店', 'district': '城区', 'price': 380, 'star': 4, 'type': '高档型'},
    ],
    '吕梁': [
        {'name': '吕梁宾馆', 'district': '离石区', 'price': 300, 'star': 3, 'type': '舒适型'},
        {'name': '碛口古镇客栈', 'district': '临县', 'price': 350, 'star': 4, 'type': '民俗客栈'},
        {'name': '吕梁金盾宾馆', 'district': '离石区', 'price': 320, 'star': 3, 'type': '舒适型'},
        {'name': '北武当山酒店', 'district': '方山县', 'price': 280, 'star': 3, 'type': '舒适型'},
        {'name': '庞泉沟客栈', 'district': '交城县', 'price': 260, 'star': 3, 'type': '民俗客栈'},
        {'name': '吕梁国际酒店', 'district': '离石区', 'price': 380, 'star': 4, 'type': '高档型'},
    ],
}

# 设施和标签
amenities_pool = ['免费WiFi', '停车场', '餐厅', '24小时热水', '空调', '电视', '独立卫生间', '吹风机', '拖鞋', '洗漱用品']
tags_pool = ['交通便利', '性价比高', '服务周到', '环境优美', '干净卫生', '设施齐全', '地理位置优越', '推荐入住']

hotels = []
for city, hotel_list in cities_hotels.items():
    for h in hotel_list:
        # 生成唯一ID
        hotel_id = f"{city[:2]}{h['district'][:2]}{str(abs(hash(h['name'])))[-4:]}".upper()

        # 根据星级确定评分
        base_rating = 4.2 if h['star'] >= 4 else 3.8 if h['star'] == 3 else 3.5
        rating = min(5.0, base_rating + (abs(hash(h['name'])) % 10) / 20)

        hotels.append({
            'id': hotel_id,
            'name': h['name'],
            'city': city,
            'district': h['district'],
            'address': f"{city}市{h['district']}",
            'star_rating': h['star'],
            'hotel_type': h['type'],
            'description': f"位于{h['district']}的{h['type']}，交通便利，设施齐全，服务周到，是您商务出行和旅游的理想选择。",
            'price_per_night': h['price'],
            'price_range': '200以下' if h['price'] < 200 else '200-400' if h['price'] < 400 else '400-600' if h['price'] < 600 else '600以上',
            'amenities': amenities_pool[:6],
            'room_types': [
                {'type': '标准间', 'price': h['price'], 'area': '25-30平米'},
                {'type': '大床房', 'price': int(h['price'] * 1.2), 'area': '30-35平米'},
                {'type': '豪华套房', 'price': int(h['price'] * 1.8), 'area': '45-55平米'},
            ],
            'check_in_time': '14:00',
            'check_out_time': '12:00',
            'rating': round(rating, 1),
            'review_count': h['star'] * 50 + (abs(hash(h['name'])) % 100),
            'image_url': f'/images/hotels/{hotel_id}.jpg',
            'phone': f"0350-{abs(hash(h['name'])) % 10000000:07d}",
            'tags': tags_pool[:4]
        })

print(f"Generated {len(hotels)} hotels for {len(cities_hotels)} cities in Shanxi")
print("\nSample data:")
print(json.dumps(hotels[:2], indent=2, ensure_ascii=False))

# 统计信息
city_counts = {}
for h in hotels:
    city_counts[h['city']] = city_counts.get(h['city'], 0) + 1

print("\nHotels per city:")
for city, count in sorted(city_counts.items()):
    print(f"  {city}: {count} hotels")

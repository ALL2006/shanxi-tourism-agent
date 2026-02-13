/**
 * 游客端 - 酒店预订组件
 */
import { useState, useMemo } from 'react';
import {
  Card,
  Row,
  Col,
  Image,
  Typography,
  Tag,
  Rate,
  Input,
  Select,
  Button,
  Space,
  Empty,
  Spin,
  message,
  Modal,
  Form,
  DatePicker,
  InputNumber,
  Divider,
  List,
} from 'antd';
import {
  SearchOutlined,
  EnvironmentOutlined,
  PhoneOutlined,
  StarOutlined,
  WifiOutlined,
  CarOutlined,
  ClockCircleOutlined,
  UserOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';
import { useTranslation } from 'react-i18next';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getHotels, getHotelDetail, checkHotelAvailability, bookHotel } from '../../services/touristApi';
import type { Hotel, HotelDetail, BookingParams } from '../../types';
import dayjs from 'dayjs';

const { Title, Text, Paragraph } = Typography;
const { Search } = Input;
const { RangePicker } = DatePicker;

interface FilterState {
  city: string | undefined;
  check_in: string | undefined;
  check_out: string | undefined;
  guests: number;
  price_min: number | undefined;
  price_max: number | undefined;
  hotel_type: string | undefined;
  search: string;
}

export default function TouristHotels() {
  const { t } = useTranslation();
  const [filter, setFilter] = useState<FilterState>({
    city: undefined,
    check_in: undefined,
    check_out: undefined,
    guests: 2,
    price_min: undefined,
    price_max: undefined,
    hotel_type: undefined,
    search: '',
  });
  const [selectedHotel, setSelectedHotel] = useState<HotelDetail | null>(null);
  const [detailModalVisible, setDetailModalVisible] = useState(false);
  const [bookingModalVisible, setBookingModalVisible] = useState(false);
  const [selectedRoomType, setSelectedRoomType] = useState<string>('');
  const [availabilityResult, setAvailabilityResult] = useState<any>(null);
  const [bookingResult, setBookingResult] = useState<any>(null);

  const queryClient = useQueryClient();
  const [form] = Form.useForm();

  // 获取酒店列表
  const {
    data: hotelsData,
    isLoading,
    refetch,
  } = useQuery({
    queryKey: ['hotels', filter.city, filter.check_in, filter.check_out, filter.price_min, filter.price_max, filter.hotel_type],
    queryFn: () =>
      getHotels({
        city: filter.city,
        check_in: filter.check_in,
        check_out: filter.check_out,
        guests: filter.guests,
        price_min: filter.price_min,
        price_max: filter.price_max,
        hotel_type: filter.hotel_type,
        limit: 50,
      }),
    enabled: false,
  });

  // 检查可用性
  const checkAvailabilityMutation = useMutation({
    mutationFn: (params: { hotelId: string; checkIn: string; checkOut: string; guests: number }) =>
      checkHotelAvailability(params.hotelId, {
        check_in: params.checkIn,
        check_out: params.checkOut,
        guests: params.guests,
      }),
    onSuccess: (data) => {
      setAvailabilityResult(data.data);
      if (data.data?.available) {
        setBookingModalVisible(true);
      } else {
        message.warning(data.data?.message || t('tourist.hotels.booking.available'));
      }
    },
    onError: () => {
      message.error(t('tourist.hotels.booking.checkAvailabilityFailed'));
    },
  });

  // 预订酒店
  const bookingMutation = useMutation({
    mutationFn: (params: { hotelId: string; bookingData: BookingParams }) =>
      bookHotel(params.hotelId, params.bookingData),
    onSuccess: (data) => {
      setBookingResult(data.data);
      message.success(t('tourist.hotels.booking.bookingSuccess'));
      setBookingModalVisible(false);
      setDetailModalVisible(false);
      queryClient.invalidateQueries({ queryKey: ['hotels'] });
    },
    onError: () => {
      message.error(t('tourist.hotels.booking.bookingFailed'));
    },
  });

  // 城市选项
  const cityOptions = useMemo(() => [
    { label: t('tourist.attractions.filters.allCities'), value: undefined },
    { label: t('options.cities.taiyuan'), value: '太原' },
    { label: t('options.cities.jinzhong'), value: '晋中' },
    { label: t('options.cities.xinzhou'), value: '忻州' },
    { label: t('options.cities.datong'), value: '大同' },
  ], [t]);

  // 酒店类型选项
  const hotelTypeOptions = [
    { label: t('tourist.hotels.types.all'), value: undefined },
    { label: t('tourist.hotels.types.economy'), value: '经济型' },
    { label: t('tourist.hotels.types.comfort'), value: '舒适型' },
    { label: t('tourist.hotels.types.highEnd'), value: '高档型' },
    { label: t('tourist.hotels.types.luxury'), value: '豪华型' },
    { label: t('tourist.hotels.types.inn'), value: '民俗客栈' },
  ];

  // 价格区间选项
  const priceRangeOptions = [
    { label: t('tourist.hotels.prices.all'), value: undefined },
    { label: t('tourist.hotels.prices.under200'), value: '0-200' },
    { label: t('tourist.hotels.prices.200to400'), value: '200-400' },
    { label: t('tourist.hotels.prices.400to600'), value: '400-600' },
    { label: t('tourist.hotels.prices.above600'), value: '600-' },
  ];

  // 处理搜索
  const handleSearch = () => {
    refetch();
  };

  // 处理价格区间选择
  const handlePriceRangeChange = (value: string | undefined) => {
    if (!value) {
      setFilter({ ...filter, price_min: undefined, price_max: undefined });
    } else {
      const [min, max] = value.split('-');
      setFilter({
        ...filter,
        price_min: min ? parseInt(min) : undefined,
        price_max: max ? parseInt(max) : undefined,
      });
    }
  };

  // 查看酒店详情
  const handleViewDetail = async (hotel: Hotel) => {
    try {
      const detail = await getHotelDetail(hotel.id);
      setSelectedHotel(detail.data);
      setDetailModalVisible(true);
    } catch (error) {
      message.error(t('tourist.hotels.viewDetailFailed'));
    }
  };

  // 预订酒店
  const handleBook = (roomType: string) => {
    if (!selectedHotel || !filter.check_in || !filter.check_out) {
      message.warning(t('tourist.hotels.booking.selectDates'));
      return;
    }

    setSelectedRoomType(roomType);
    checkAvailabilityMutation.mutate({
      hotelId: selectedHotel.id,
      checkIn: filter.check_in,
      checkOut: filter.check_out,
      guests: filter.guests,
    });
  };

  // 提交预订
  const handleBookingSubmit = (values: any) => {
    if (!selectedHotel || !filter.check_in || !filter.check_out) {
      return;
    }

    const bookingData: BookingParams = {
      check_in: filter.check_in,
      check_out: filter.check_out,
      guest_name: values.guest_name,
      guest_phone: values.guest_phone,
      room_type: selectedRoomType,
      guests: filter.guests,
      special_requests: values.special_requests,
    };

    bookingMutation.mutate({
      hotelId: selectedHotel.id,
      bookingData,
    });
  };

  // 过滤酒店
  const getFilteredHotels = () => {
    let hotels = hotelsData?.data || [];

    if (filter.search) {
      const searchLower = filter.search.toLowerCase();
      hotels = hotels.filter(
        (h) =>
          h.name.toLowerCase().includes(searchLower) ||
          h.description.toLowerCase().includes(searchLower) ||
          h.city.toLowerCase().includes(searchLower) ||
          h.address.toLowerCase().includes(searchLower)
      );
    }

    return hotels;
  };

  // 渲染酒店卡片
  const renderHotelCard = (hotel: Hotel) => (
    <Col key={hotel.id} xs={24} sm={12} md={8} lg={6}>
      <Card
        hoverable
        cover={
          <div
            style={{
              height: 180,
              overflow: 'hidden',
              position: 'relative',
            }}
          >
            <Image
              src={hotel.image_url}
              alt={hotel.name}
              preview={false}
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
              fallback="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMIAAADDCAYAAADQvc6UAAABRWlDQ1BJQ0MgUHJvZmlsZQAAKJF9kT1Iw0AcxV9TpVUqDnYQ6hChFgt+Qh/oWQLRqGwb8K0qwwKLoknqMyY9iEP6IY2kqEUQ8yCVwjHwAEBRwCKhgA7jYg7aBAIxADSc/gDQXw7k8P+9d3bAeLxCcvwAAAABJRU5ErkJggg=="
            />
            <div
              style={{
                position: 'absolute',
                bottom: 8,
                left: 8,
                backgroundColor: 'rgba(0,0,0,0.7)',
                color: '#fff',
                padding: '2px 8px',
                borderRadius: 4,
                fontSize: 12,
              }}
            >
              ¥{hotel.price_per_night}{t('tourist.hotels.perNight')}
            </div>
          </div>
        }
        style={{ height: '100%' }}
        bodyStyle={{ padding: 12 }}
      >
        <Title level={5} style={{ marginBottom: 4 }}>
          {hotel.name}
        </Title>
        <Text type="secondary" style={{ fontSize: 12 }}>
          <EnvironmentOutlined /> {hotel.city} · {hotel.district}
        </Text>
        <div style={{ marginTop: 8 }}>
          <Space size={4}>
            <Rate
              disabled
              defaultValue={hotel.rating}
              style={{ fontSize: 12 }}
            />
            <Text type="secondary" style={{ fontSize: 12 }}>
              {hotel.rating}
            </Text>
            <Text type="secondary" style={{ fontSize: 12 }}>
              ({hotel.review_count}{t('tourist.hotels.reviews')})
            </Text>
          </Space>
        </div>
        <div style={{ marginTop: 8 }}>
          <Tag color="blue">{hotel.hotel_type}</Tag>
          {' '.repeat(1)}
          <Tag color="gold">
            <StarOutlined /> {hotel.star_rating}{t('tourist.hotels.rating')}
          </Tag>
        </div>
        <div style={{ marginTop: 8 }}>
          {hotel.tags.slice(0, 3).map((tag) => (
            <Tag key={tag} style={{ fontSize: 11 }}>
              {tag}
            </Tag>
          ))}
        </div>
        <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Text type="danger" style={{ fontSize: 16, fontWeight: 'bold' }}>
            ¥{hotel.price_per_night}
          </Text>
          <Button type="primary" size="small" onClick={() => handleViewDetail(hotel)}>
            {t('tourist.hotels.viewDetail')}
          </Button>
        </div>
      </Card>
    </Col>
  );

  const filteredHotels = getFilteredHotels();

  return (
    <div>
      {/* 筛选栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]} align="middle">
          <Col xs={24} sm={12} md={6}>
            <Select
              placeholder={t('tourist.hotels.filters.city')}
              value={filter.city}
              onChange={(city) => setFilter({ ...filter, city })}
              options={cityOptions}
              style={{ width: '100%' }}
              allowClear
            />
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Select
              placeholder={t('tourist.hotels.filters.type')}
              value={filter.hotel_type}
              onChange={(hotel_type) => setFilter({ ...filter, hotel_type })}
              options={hotelTypeOptions}
              style={{ width: '100%' }}
              allowClear
            />
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Select
              placeholder={t('tourist.hotels.filters.priceRange')}
              onChange={handlePriceRangeChange}
              options={priceRangeOptions}
              style={{ width: '100%' }}
              allowClear
            />
          </Col>
          <Col xs={24} sm={12} md={6}>
            <Search
              placeholder={t('tourist.hotels.filters.search')}
              onSearch={(value) => {
                setFilter({ ...filter, search: value });
                handleSearch();
              }}
              enterButton={<SearchOutlined />}
              allowClear
            />
          </Col>
          <Col xs={24} sm={24} md={24}>
            <Space wrap>
              <RangePicker
                onChange={(dates) => {
                  if (dates && dates[0] && dates[1]) {
                    setFilter({
                      ...filter,
                      check_in: dates[0].format('YYYY-MM-DD'),
                      check_out: dates[1].format('YYYY-MM-DD'),
                    });
                  }
                }}
                placeholder={[t('tourist.hotels.filters.checkIn'), t('tourist.hotels.filters.checkOut')]}
                disabledDate={(current) => current && current < dayjs().startOf('day')}
              />
              <InputNumber
                placeholder={t('tourist.hotels.filters.guests')}
                min={1}
                max={10}
                value={filter.guests}
                onChange={(guests) => setFilter({ ...filter, guests: guests || 2 })}
                style={{ width: 100 }}
              />
              <Button type="primary" onClick={handleSearch}>
                {t('tourist.hotels.search')}
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 酒店列表 */}
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: 40 }}>
          <Spin tip={t('common.loading')} />
        </div>
      ) : filteredHotels.length === 0 ? (
        <Empty description={t('tourist.hotels.noData')} />
      ) : (
        <Row gutter={[16, 16]}>
          {filteredHotels.map((hotel) => renderHotelCard(hotel))}
        </Row>
      )}

      {/* 酒店详情弹窗 */}
      <Modal
        title={selectedHotel?.name}
        open={detailModalVisible}
        onCancel={() => {
          setDetailModalVisible(false);
          setSelectedHotel(null);
        }}
        footer={null}
        width={800}
      >
        {selectedHotel && (
          <div>
            <Image
              src={selectedHotel.image_url}
              alt={selectedHotel.name}
              style={{ width: '100%', height: 300, objectFit: 'cover', marginBottom: 16 }}
              fallback="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMIAAADDCAYAAADQvc6UAAABRWlDQ1BJQ0MgUHJvZmlsZQAAKJF9kT1Iw0AcxV9TpVUqDnYQ6hChFgt+Qh/oWQLRqGwb8K0qwwKLoknqMyY9iEP6IY2kqEUQ8yCVwjHwAEBRwCKhgA7jYg7aBAIxADSc/gDQXw7k8P+9d3bAeLxCcvwAAAABJRU5ErkJggg=="
            />

            <Row gutter={16}>
              <Col span={16}>
                <Title level={5}>{t('tourist.hotels.detail.hotelInfo')}</Title>
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Text><EnvironmentOutlined /> {selectedHotel.address}</Text>
                  <Text><PhoneOutlined /> {selectedHotel.phone}</Text>
                  <Space>
                    <Rate disabled defaultValue={selectedHotel.rating} style={{ fontSize: 14 }} />
                    <Text>{selectedHotel.rating}{t('tourist.hotels.rating')}</Text>
                    <Text type="secondary">({selectedHotel.review_count}{t('tourist.hotels.reviews')})</Text>
                  </Space>
                  <div>
                    {selectedHotel.cleanliness && (
                      <Text style={{ marginRight: 16 }}>{t('tourist.hotels.detail.cleanliness')}: {selectedHotel.cleanliness}</Text>
                    )}
                    {selectedHotel.service && (
                      <Text style={{ marginRight: 16 }}>{t('tourist.hotels.detail.service')}: {selectedHotel.service}</Text>
                    )}
                    {selectedHotel.location_score && (
                      <Text>{t('tourist.hotels.detail.location')}: {selectedHotel.location_score}</Text>
                    )}
                  </div>
                </Space>

                <Divider />

                <Title level={5}>{t('tourist.hotels.detail.roomTypes')}</Title>
                <List
                  dataSource={selectedHotel.room_types}
                  renderItem={(room) => (
                    <List.Item
                      actions={[
                        <Text type="danger" style={{ fontSize: 18, fontWeight: 'bold' }}>
                          ¥{room.price}{t('tourist.hotels.perNight')}
                        </Text>,
                        <Button
                          type="primary"
                          onClick={() => handleBook(room.type)}
                          disabled={!filter.check_in || !filter.check_out}
                        >
                          {t('tourist.hotels.booking.book')}
                        </Button>,
                      ]}
                    >
                      <List.Item.Meta
                        title={room.type}
                        description={`${t('tourist.hotels.detail.area')}: ${room.area} | ${t('tourist.hotels.booking.checkIn')}: ${selectedHotel.check_in_time} | ${t('tourist.hotels.booking.checkOut')}: ${selectedHotel.check_out_time}`}
                      />
                    </List.Item>
                  )}
                />

                <Divider />

                <Title level={5}>{t('tourist.hotels.detail.amenities')}</Title>
                <Space wrap>
                  {selectedHotel.amenities.map((amenity) => (
                    <Tag key={amenity} icon={amenity.includes('WiFi') ? <WifiOutlined /> : amenity.includes('停车') ? <CarOutlined /> : undefined}>
                      {amenity}
                    </Tag>
                  ))}
                </Space>
              </Col>

              <Col span={8}>
                <Card size="small" style={{ marginBottom: 16 }}>
                  <Title level={5}>{t('tourist.hotels.detail.priceInfo')}</Title>
                  <Text type="danger" style={{ fontSize: 24, fontWeight: 'bold' }}>
                    ¥{selectedHotel.price_per_night}
                  </Text>
                  <Text type="secondary">{t('tourist.hotels.perNight')}</Text>
                  <br />
                  <Text type="secondary">{selectedHotel.price_range}</Text>
                </Card>

                {selectedHotel.nearby_attractions && selectedHotel.nearby_attractions.length > 0 && (
                  <Card size="small" style={{ marginBottom: 16 }}>
                    <Title level={5}>{t('tourist.hotels.detail.nearby')}</Title>
                    <List
                      size="small"
                      dataSource={selectedHotel.nearby_attractions}
                      renderItem={(attr) => (
                        <List.Item>
                          <List.Item.Meta
                            title={attr.name}
                            description={`${attr.distance}${attr.driving_time ? ` | ${attr.driving_time}` : ''}`}
                          />
                        </List.Item>
                      )}
                    />
                  </Card>
                )}

                {selectedHotel.reviews && selectedHotel.reviews.length > 0 && (
                  <Card size="small">
                    <Title level={5}>{t('tourist.hotels.detail.userReviews')}</Title>
                    <List
                      size="small"
                      dataSource={selectedHotel.reviews.slice(0, 3)}
                      renderItem={(review) => (
                        <List.Item>
                          <List.Item.Meta
                            title={
                              <Space>
                                <Text>{review.user}</Text>
                                <Rate disabled defaultValue={review.rating} style={{ fontSize: 12 }} />
                              </Space>
                            }
                            description={
                              <>
                                <Text type="secondary" style={{ fontSize: 12 }}>{review.date}</Text>
                                <br />
                                <Text style={{ fontSize: 12 }}>{review.content}</Text>
                              </>
                            }
                          />
                        </List.Item>
                      )}
                    />
                  </Card>
                )}
              </Col>
            </Row>
          </div>
        )}
      </Modal>

      {/* 预订表单弹窗 */}
      <Modal
        title={t('tourist.hotels.booking.title')}
        open={bookingModalVisible}
        onCancel={() => setBookingModalVisible(false)}
        footer={null}
        width={500}
      >
        {availabilityResult && availabilityResult.available && (
          <div>
            <Card size="small" style={{ marginBottom: 16, background: '#f6ffed', borderColor: '#b7eb8f' }}>
              <Space>
                <CheckCircleOutlined style={{ color: '#52c41a', fontSize: 20 }} />
                <Text>{t('tourist.hotels.booking.roomAvailable')}</Text>
              </Space>
              <div style={{ marginTop: 8 }}>
                <Text>{t('tourist.hotels.booking.checkIn')}: {availabilityResult.check_in}</Text>
                <br />
                <Text>{t('tourist.hotels.booking.checkOut')}: {availabilityResult.check_out}</Text>
                <br />
                <Text>{t('tourist.hotels.booking.totalNights', { nights: availabilityResult.nights })}</Text>
              </div>
            </Card>

            <Form
              form={form}
              layout="vertical"
              onFinish={handleBookingSubmit}
              initialValues={{ guests: filter.guests }}
            >
              <Form.Item
                label={t('tourist.hotels.booking.roomType')}
                name="room_type"
                initialValue={selectedRoomType}
              >
                <Input disabled value={selectedRoomType} />
              </Form.Item>

              <Form.Item
                label={t('tourist.hotels.booking.guestName')}
                name="guest_name"
                rules={[{ required: true, message: t('tourist.hotels.booking.guestNameRequired') }]}
              >
                <Input prefix={<UserOutlined />} placeholder={t('tourist.hotels.booking.guestNamePlaceholder')} />
              </Form.Item>

              <Form.Item
                label={t('tourist.hotels.booking.guestPhone')}
                name="guest_phone"
                rules={[
                  { required: true, message: t('tourist.hotels.booking.guestPhoneRequired') },
                  { pattern: /^1[3-9]\d{9}$/, message: t('tourist.hotels.booking.guestPhonePattern') },
                ]}
              >
                <Input prefix={<PhoneOutlined />} placeholder={t('tourist.hotels.booking.guestPhonePlaceholder')} />
              </Form.Item>

              <Form.Item
                label={t('tourist.hotels.booking.specialRequests')}
                name="special_requests"
              >
                <Input.TextArea rows={3} placeholder={t('tourist.hotels.booking.specialRequestsPlaceholder')} />
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  block
                  loading={bookingMutation.isPending}
                >
                  {t('tourist.hotels.booking.confirmBooking')}
                </Button>
              </Form.Item>
            </Form>
          </div>
        )}
      </Modal>

      {/* 预订成功弹窗 */}
      <Modal
        title={t('tourist.hotels.booking.bookingSuccessTitle')}
        open={!!bookingResult}
        onCancel={() => setBookingResult(null)}
        footer={[
          <Button key="close" type="primary" onClick={() => setBookingResult(null)}>
            {t('tourist.hotels.booking.close')}
          </Button>,
        ]}
      >
        {bookingResult && (
          <div>
            <Card style={{ background: '#f6ffed', borderColor: '#b7eb8f', marginBottom: 16 }}>
              <Space direction="vertical" style={{ width: '100%' }}>
                <Text strong style={{ fontSize: 16 }}>{t('tourist.hotels.booking.bookingId')}: {bookingResult.booking_id}</Text>
                <Text type="success">{t('tourist.hotels.booking.bookingSuccessMessage')}</Text>
              </Space>
            </Card>

            <Divider />

            <Space direction="vertical" style={{ width: '100%' }}>
              <Text><EnvironmentOutlined /> {t('tourist.hotels.booking.hotel')}: {bookingResult.hotel_name}</Text>
              <Text>{t('tourist.hotels.booking.address')}: {bookingResult.hotel_address}</Text>
              <Text>{t('tourist.hotels.booking.phone')}: {bookingResult.hotel_phone}</Text>
              <Text>{t('tourist.hotels.booking.roomType')}: {bookingResult.room_type}</Text>
              <Text><ClockCircleOutlined /> {t('tourist.hotels.booking.checkIn')}: {bookingResult.check_in}</Text>
              <Text><ClockCircleOutlined /> {t('tourist.hotels.booking.checkOut')}: {bookingResult.check_out}</Text>
              <Text>{t('tourist.hotels.booking.guestName')}: {bookingResult.guest_name}</Text>
              <Text>{t('tourist.hotels.booking.guestPhone')}: {bookingResult.guest_phone}</Text>
              <Divider />
              <Text type="danger" style={{ fontSize: 18, fontWeight: 'bold' }}>
                {t('tourist.hotels.booking.totalPrice')}: ¥{bookingResult.total_price}
              </Text>
            </Space>

            {bookingResult.special_requests && (
              <>
                <Divider />
                <Text type="secondary">{t('tourist.hotels.booking.specialRequests')}: {bookingResult.special_requests}</Text>
              </>
            )}
          </div>
        )}
      </Modal>
    </div>
  );
}

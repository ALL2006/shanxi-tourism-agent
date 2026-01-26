/**
 * 3D地图查看器组件
 *
 * 展示山西省3D地形、城市标记和景点标注
 */
import { Suspense, useRef, useMemo, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Html, Text, Stars } from '@react-three/drei';
import * as THREE from 'three';
import type { Map3DViewerProps, CityMarker3D, AttractionMarker3D, Point3D } from '../../types/3d';

/**
 * 地形组件 - 使用平面网格模拟地形
 */
function Terrain({ width = 20, depth = 15, segments = 50, color = '#e8e8e8' }) {
  const meshRef = useRef<THREE.Mesh>(null);

  // 生成带有起伏的地形
  const positions = useMemo(() => {
    const pos = [];
    const segmentsX = segments;
    const segmentsZ = Math.floor(segments * (depth / width));

    for (let i = 0; i <= segmentsZ; i++) {
      for (let j = 0; j <= segmentsX; j++) {
        const x = (j / segmentsX - 0.5) * width;
        const z = (i / segmentsZ - 0.5) * depth;

        // 简单的地形起伏（模拟山脉）
        const distFromCenter = Math.sqrt(x * x + z * z);
        const height = Math.max(0, 1 - distFromCenter / 8) * 0.5 +
                      Math.sin(x * 0.5) * Math.cos(z * 0.5) * 0.2;

        pos.push(x, height, z);
      }
    }
    return new Float32Array(pos);
  }, [width, depth, segments]);

  return (
    <mesh ref={meshRef} rotation={[0, 0, 0]} position={[0, -0.5, 0]} receiveShadow>
      <planeGeometry args={[width, depth, segments, Math.floor(segments * (depth / width))]} />
      <meshStandardMaterial
        color={color}
        roughness={0.8}
        metalness={0.1}
        wireframe={false}
      />
    </mesh>
  );
}

/**
 * 城市标记组件
 */
function CityMarker({
  city,
  onClick,
}: {
  city: CityMarker3D;
  onClick?: (city: CityMarker3D) => void;
}) {
  const meshRef = useRef<THREE.Mesh>(null);
  const [hovered, setHovered] = useState(false);

  // 根据客流量计算高度和颜色
  const height = useMemo(() => {
    return Math.max(0.5, Math.min(5, city.visitors / 2000));
  }, [city.visitors]);

  const color = useMemo(() => {
    const ratio = city.visitors / 6000;
    if (ratio > 0.8) return '#d94e5d';
    if (ratio > 0.5) return '#eac736';
    return '#50a3ba';
  }, [city.visitors]);

  useFrame((state) => {
    if (meshRef.current && hovered) {
      meshRef.current.rotation.y = state.clock.elapsedTime;
    }
  });

  return (
    <group position={[city.position.x, city.position.y, city.position.z]}>
      {/* 城市柱体 */}
      <mesh
        ref={meshRef}
        position={[0, height / 2, 0]}
        onClick={(e) => {
          e.stopPropagation();
          onClick?.(city);
        }}
        onPointerOver={(e) => {
          e.stopPropagation();
          setHovered(true);
        }}
        onPointerOut={() => setHovered(false)}
      >
        <cylinderGeometry args={[0.3, 0.3, height, 16]} />
        <meshStandardMaterial
          color={color}
          roughness={0.3}
          metalness={0.6}
          emissive={color}
          emissiveIntensity={hovered ? 0.5 : 0}
        />
      </mesh>

      {/* 城市名称标签 */}
      <Html position={[0, height + 0.5, 0]} center distanceFactor={10}>
        <div
          style={{
            background: hovered ? 'rgba(24, 144, 255, 0.9)' : 'rgba(0, 0, 0, 0.7)',
            color: 'white',
            padding: '4px 8px',
            borderRadius: '4px',
            fontSize: '12px',
            whiteSpace: 'nowrap',
            transition: 'all 0.2s',
          }}
        >
          {city.name}
          <br />
          <span style={{ fontSize: '10px', opacity: 0.8 }}>
            {city.visitors.toLocaleString()}人
          </span>
        </div>
      </Html>
    </group>
  );
}

/**
 * 景点标记组件
 */
function AttractionMarker({
  attraction,
  onClick,
}: {
  attraction: AttractionMarker3D;
  onClick?: (attraction: AttractionMarker3D) => void;
}) {
  const [hovered, setHovered] = useState(false);
  const meshRef = useRef<THREE.Mesh>(null);

  const color = attraction.level === '5A' ? '#f5222d' :
                attraction.level === '4A' ? '#fa8c16' : '#52c41a';

  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.position.y = attraction.position.y + Math.sin(state.clock.elapsedTime * 2) * 0.1;
    }
  });

  return (
    <group position={[attraction.position.x, attraction.position.y, attraction.position.z]}>
      <mesh
        ref={meshRef}
        onClick={(e) => {
          e.stopPropagation();
          onClick?.(attraction);
        }}
        onPointerOver={(e) => {
          e.stopPropagation();
          setHovered(true);
        }}
        onPointerOut={() => setHovered(false)}
      >
        <octahedronGeometry args={[0.2, 0]} />
        <meshStandardMaterial
          color={color}
          roughness={0.2}
          metalness={0.8}
          emissive={color}
          emissiveIntensity={hovered ? 0.8 : 0.3}
        />
      </mesh>

      <Html position={[0, 0.5, 0]} center distanceFactor={10}>
        <div
          style={{
            background: hovered ? 'rgba(24, 144, 255, 0.9)' : 'rgba(0, 0, 0, 0.7)',
            color: 'white',
            padding: '4px 8px',
            borderRadius: '4px',
            fontSize: '11px',
            whiteSpace: 'nowrap',
          }}
        >
          {attraction.name}
          <br />
          <span style={{ fontSize: '9px', opacity: 0.8 }}>
            {attraction.level}
          </span>
        </div>
      </Html>
    </group>
  );
}

/**
 * 省界轮廓线
 */
function ProvinceBorder() {
  const points = useMemo(() => {
    // 山西省大致轮廓（简化）
    return [
      [-8, 0, -5],
      [-6, 0, -6],
      [-3, 0, -7],
      [0, 0, -6],
      [3, 0, -5],
      [6, 0, -4],
      [8, 0, -2],
      [8, 0, 1],
      [7, 0, 4],
      [5, 0, 6],
      [2, 0, 7],
      [-2, 0, 7],
      [-5, 0, 6],
      [-7, 0, 4],
      [-8, 0, 1],
      [-8, 0, -2],
    ].map((p) => new THREE.Vector3(p[0], p[1], p[2]));
  }, []);

  return (
    <line>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={points.length}
          array={new Float32Array(points.flatMap(p => [p.x, p.y, p.z]))}
          itemSize={3}
        />
      </bufferGeometry>
      <lineBasicMaterial color="#1890ff" linewidth={2} />
    </line>
  );
}

/**
 * 主场景组件
 */
function Scene({
  showTerrain = true,
  showCities = true,
  showAttractions = true,
  cities = [],
  attractions = [],
  onCityClick,
  onAttractionClick,
}: {
  showTerrain?: boolean;
  showCities?: boolean;
  showAttractions?: boolean;
  cities?: CityMarker3D[];
  attractions?: AttractionMarker3D[];
  onCityClick?: (city: CityMarker3D) => void;
  onAttractionClick?: (attraction: AttractionMarker3D) => void;
}) {
  return (
    <>
      {/* 环境光 */}
      <ambientLight intensity={0.4} />

      {/* 方向光 */}
      <directionalLight
        position={[10, 10, 5]}
        intensity={1}
        castShadow
        shadow-mapSize={[1024, 1024]}
      />

      {/* 点光源 */}
      <pointLight position={[0, 10, 0]} intensity={0.5} />

      {/* 星空背景 */}
      <Stars radius={50} depth={50} count={1000} factor={4} fade speed={1} />

      {/* 地形 */}
      {showTerrain && <Terrain />}

      {/* 省界 */}
      <ProvinceBorder />

      {/* 城市标记 */}
      {showCities && cities.map((city, index) => (
        <CityMarker key={`city-${index}`} city={city} onClick={onCityClick} />
      ))}

      {/* 景点标记 */}
      {showAttractions && attractions.map((attraction, index) => (
        <AttractionMarker
          key={`attraction-${index}`}
          attraction={attraction}
          onClick={onAttractionClick}
        />
      ))}

      {/* 相机控制 */}
      <OrbitControls
        enablePan
        enableZoom
        enableRotate
        minDistance={5}
        maxDistance={30}
        maxPolarAngle={Math.PI / 2.2}
        minPolarAngle={Math.PI / 6}
      />
    </>
  );
}

/**
 * 3D地图查看器主组件
 */
export default function Map3DViewer({
  onCityClick,
  onAttractionClick,
  initialCamera,
  showTerrain = true,
  showCities = true,
  showAttractions = true,
  cities = [],
  attractions = [],
  loading = false,
  className = '',
}: Map3DViewerProps) {
  // 默认城市数据（山西12个地级市）
  const defaultCities: CityMarker3D[] = useMemo(() => {
    if (cities.length > 0) return cities;

    return [
      { name: '太原', lon: 112.55, lat: 37.87, position: { x: 0, y: 0, z: 0 }, visitors: 5800 },
      { name: '大同', lon: 113.30, lat: 40.09, position: { x: 4.5, y: 0, z: 5.5 }, visitors: 3200 },
      { name: '阳泉', lon: 113.58, lat: 37.86, position: { x: 5.5, y: 0, z: 0.5 }, visitors: 1800 },
      { name: '长治', lon: 113.12, lat: 36.20, position: { x: 2.5, y: 0, z: -5 }, visitors: 2500 },
      { name: '晋城', lon: 112.85, lat: 35.50, position: { x: 1.5, y: 0, z: -7 }, visitors: 2200 },
      { name: '朔州', lon: 112.43, lat: 39.33, position: { x: 0, y: 0, z: 6 }, visitors: 1500 },
      { name: '晋中', lon: 112.75, lat: 37.68, position: { x: 1, y: 0, z: 0.5 }, visitors: 2800 },
      { name: '运城', lon: 111.01, lat: 35.03, position: { x: -6, y: 0, z: -7 }, visitors: 3500 },
      { name: '忻州', lon: 112.73, lat: 38.42, position: { x: 1, y: 0, z: 3.5 }, visitors: 2100 },
      { name: '临汾', lon: 111.52, lat: 36.09, position: { x: -4, y: 0, z: -5 }, visitors: 2900 },
      { name: '吕梁', lon: 111.14, lat: 37.52, position: { x: -6, y: 0, z: -1 }, visitors: 2000 },
      { name: '平遥', lon: 112.19, lat: 37.19, position: { x: -1.5, y: 0, z: -2 }, visitors: 4200 },
    ];
  }, [cities]);

  // 默认景点数据
  const defaultAttractions: AttractionMarker3D[] = useMemo(() => {
    if (attractions.length > 0) return attractions;

    return [
      { name: '云冈石窟', lon: 113.12, lat: 40.08, position: { x: 4, y: 0.3, z: 5.5 }, level: '5A', visitors: 3500 },
      { name: '五台山', lon: 113.56, lat: 39.02, position: { x: 5.5, y: 0.3, z: 4 }, level: '5A', visitors: 4200 },
      { name: '平遥古城', lon: 112.19, lat: 37.19, position: { x: -1.5, y: 0.3, z: -2 }, level: '5A', visitors: 5200 },
      { name: '皇城相府', lon: 112.33, lat: 35.49, position: { x: 0.5, y: 0.3, z: -7 }, level: '5A', visitors: 2800 },
      { name: '乔家大院', lon: 112.36, lat: 37.34, position: { x: 0, y: 0.3, z: -3 }, level: '5A', visitors: 3100 },
      { name: '雁门关', lon: 112.85, lat: 39.18, position: { x: 2, y: 0.3, z: 4 }, level: '5A', visitors: 2200 },
      { name: '绵山', lon: 111.92, lat: 36.95, position: { x: -2.5, y: 0.3, z: -2.5 }, level: '5A', visitors: 2600 },
    ];
  }, [attractions]);

  if (loading) {
    return (
      <div
        className={className}
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          background: '#f5f5f5',
        }}
      >
        <div style={{ textAlign: 'center', color: '#1890ff' }}>
          加载3D地图中...
        </div>
      </div>
    );
  }

  return (
    <div className={className} style={{ width: '100%', height: '100%', position: 'relative' }}>
      <Canvas
        camera={{
          position: initialCamera ? [initialCamera.x, initialCamera.y, initialCamera.z] : [0, 15, 15],
          fov: 50,
        }}
        shadows
        style={{ background: 'linear-gradient(to bottom, #1a1a2e, #16213e)' }}
      >
        <Suspense fallback={null}>
          <Scene
            showTerrain={showTerrain}
            showCities={showCities}
            showAttractions={showAttractions}
            cities={defaultCities}
            attractions={defaultAttractions}
            onCityClick={onCityClick}
            onAttractionClick={onAttractionClick}
          />
        </Suspense>
      </Canvas>

      {/* 控制提示 */}
      <div
        style={{
          position: 'absolute',
          bottom: 10,
          left: 10,
          background: 'rgba(0, 0, 0, 0.7)',
          color: 'white',
          padding: '8px 12px',
          borderRadius: '4px',
          fontSize: '12px',
        }}
      >
        🖱️ 拖动旋转 | 滚轮缩放 | 点击查看详情
      </div>
    </div>
  );
}

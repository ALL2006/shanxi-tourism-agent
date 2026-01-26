/**
 * 3D热力图组件
 *
 * 使用粒子系统渲染热力数据，支持时间轴控制
 */
import { Suspense, useRef, useMemo, useState, useEffect } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Html } from '@react-three/drei';
import * as THREE from 'three';
import type { Heatmap3DProps, HeatmapPoint3D } from '../../types/3d';

/**
 * 粒子系统组件
 */
function ParticleSystem({
  data,
  particleSize = 0.15,
  maxParticles = 10000,
}: {
  data: HeatmapPoint3D[];
  particleSize?: number;
  maxParticles?: number;
}) {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);

  // 准备粒子数据
  const particles = useMemo(() => {
    const limited = data.slice(0, maxParticles);

    // 创建颜色数组
    const colors = new Float32Array(limited.length * 3);

    limited.forEach((point, i) => {
      const color = new THREE.Color(point.color || getHeatColor(point.value));
      colors[i * 3] = color.r;
      colors[i * 3 + 1] = color.g;
      colors[i * 3 + 2] = color.b;
    });

    return { positions: limited, colors };
  }, [data, maxParticles]);

  // 更新实例
  useEffect(() => {
    if (!meshRef.current) return;

    particles.positions.forEach((point, i) => {
      dummy.position.set(point.position.x, point.position.y, point.position.z);
      const scale = (point.size || particleSize) * (1 + point.value / 5000);
      dummy.scale.set(scale, scale, scale);
      dummy.updateMatrix();
      meshRef.current!.setMatrixAt(i, dummy.matrix);
    });

    meshRef.current.instanceMatrix.needsUpdate = true;

    // 设置颜色
    if (meshRef.current.geometry.attributes.color) {
      meshRef.current.geometry.setAttribute('color', new THREE.InstancedBufferAttribute(particles.colors, 3));
    }
  }, [particles, dummy, particleSize]);

  return (
    <instancedMesh
      ref={meshRef}
      args={[new THREE.SphereGeometry(particleSize, 8, 8), particles.positions.length, 16]}
      dispose={null}
    >
      <meshBasicMaterial
        size={particleSize}
        vertexColors
        transparent
        opacity={0.7}
        depthWrite={false}
        blending={THREE.AdditiveBlending}
      />
    </instancedMesh>
  );
}

/**
 * 根据值获取热力颜色
 */
function getHeatColor(value: number): string {
  const ratio = Math.min(1, value / 6000);
  if (ratio < 0.33) {
    return '#50a3ba';
  } else if (ratio < 0.66) {
    return '#eac736';
  } else {
    return '#d94e5d';
  }
}

/**
 * 网格平面组件
 */
function GridPlane({ size = 20, divisions = 20, color = '#444444' }) {
  return (
    <gridHelper args={[size, divisions, color, color]} position={[0, -0.1, 0]} />
  );
}

/**
 * 坐标轴组件
 */
function Axes() {
  return (
    <axesHelper args={[3]} position={[-8, 0, -6]} />
  );
}

/**
 * 主场景组件
 */
function Scene({
  data,
  mode = 'particle',
  autoRotate = false,
}: {
  data: HeatmapPoint3D[];
  mode?: 'volume' | 'surface' | 'particle';
  autoRotate?: boolean;
}) {
  const groupRef = useRef<THREE.Group>(null);

  // 自动旋转
  useFrame((state) => {
    if (autoRotate && groupRef.current) {
      groupRef.current.rotation.y = state.clock.elapsedTime * 0.1;
    }
  });

  return (
    <>
      {/* 环境光 */}
      <ambientLight intensity={0.5} />

      {/* 方向光 */}
      <directionalLight position={[10, 10, 5]} intensity={0.8} />

      {/* 背景网格 */}
      <GridPlane />

      {/* 坐标轴 */}
      <Axes />

      {/* 粒子系统 */}
      <group ref={groupRef}>
        <ParticleSystem data={data} />
      </group>

      {/* 相机控制 */}
      <OrbitControls
        enablePan
        enableZoom
        enableRotate
        minDistance={5}
        maxDistance={40}
        maxPolarAngle={Math.PI / 2}
      />
    </>
  );
}

/**
 * 3D热力图主组件
 */
export default function Heatmap3D({
  data,
  mode = 'particle',
  autoRotate = false,
  timeRange,
  currentTimeIndex = 0,
  onTimeIndexChange,
  onUpdate,
  className = '',
}: Heatmap3DProps) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [localTimeIndex, setLocalTimeIndex] = useState(currentTimeIndex);

  // 时间序列数据（模拟365天数据）
  const timeSeriesData = useMemo(() => {
    const slices: HeatmapPoint3D[][] = [];

    for (let day = 0; day < 365; day++) {
      // 模拟每天数据变化
      const dayData = data.map((point) => ({
        ...point,
        value: point.value * (0.8 + Math.sin(day * 0.1) * 0.2 + Math.random() * 0.1),
        position: {
          ...point.position,
          y: point.position.y + Math.sin(day * 0.05) * 0.1,
        },
      }));
      slices.push(dayData);
    }

    return slices;
  }, [data]);

  // 当前显示数据
  const currentData = timeSeriesData[localTimeIndex] || data;

  // 播放控制
  useEffect(() => {
    if (!isPlaying) return;

    const interval = setInterval(() => {
      setLocalTimeIndex((prev) => {
        const next = (prev + 1) % timeSeriesData.length;
        onTimeIndexChange?.(next);
        return next;
      });
    }, 100);

    return () => clearInterval(interval);
  }, [isPlaying, timeSeriesData.length, onTimeIndexChange]);

  // 同步外部时间索引
  useEffect(() => {
    setLocalTimeIndex(currentTimeIndex);
  }, [currentTimeIndex]);

  // 格式化日期
  const formatDate = (index: number) => {
    const date = new Date();
    date.setDate(date.getDate() - (365 - index));
    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' });
  };

  return (
    <div className={className} style={{ width: '100%', height: '100%', position: 'relative' }}>
      <Canvas
        camera={{ position: [0, 15, 15], fov: 50 }}
        style={{ background: 'linear-gradient(to bottom, #1a1a2e, #16213e)' }}
      >
        <Suspense fallback={null}>
          <Scene data={currentData} mode={mode} autoRotate={autoRotate} />
        </Suspense>
      </Canvas>

      {/* 控制面板 */}
      <div
        style={{
          position: 'absolute',
          top: 10,
          right: 10,
          background: 'rgba(0, 0, 0, 0.8)',
          color: 'white',
          padding: '12px',
          borderRadius: '8px',
          fontSize: '13px',
          minWidth: '200px',
        }}
      >
        {/* 播放控制 */}
        <div style={{ marginBottom: 12 }}>
          <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              style={{
                padding: '4px 12px',
                background: isPlaying ? '#52c41a' : '#1890ff',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
              }}
            >
              {isPlaying ? '⏸ 暂停' : '▶ 播放'}
            </button>
            <span style={{ lineHeight: '24px', opacity: 0.8 }}>
              第 {localTimeIndex + 1} / {timeSeriesData.length} 天
            </span>
          </div>

          {/* 时间滑块 */}
          <input
            type="range"
            min={0}
            max={timeSeriesData.length - 1}
            value={localTimeIndex}
            onChange={(e) => {
              const index = parseInt(e.target.value);
              setLocalTimeIndex(index);
              onTimeIndexChange?.(index);
            }}
            style={{ width: '100%' }}
          />
          <div style={{ fontSize: '11px', opacity: 0.7, marginTop: 4 }}>
            {formatDate(localTimeIndex)}
          </div>
        </div>

        {/* 统计信息 */}
        <div style={{ fontSize: '11px', opacity: 0.8 }}>
          <div>粒子数: {currentData.length}</div>
          <div>
            平均热力值: {(currentData.reduce((sum, p) => sum + p.value, 0) / currentData.length).toFixed(0)}
          </div>
        </div>
      </div>

      {/* 图例 */}
      <div
        style={{
          position: 'absolute',
          bottom: 10,
          right: 10,
          background: 'rgba(0, 0, 0, 0.7)',
          color: 'white',
          padding: '8px 12px',
          borderRadius: '4px',
          fontSize: '11px',
        }}
      >
        <div style={{ marginBottom: 4 }}>热力值</div>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 4,
          }}
        >
          <span>低</span>
          <div
            style={{
              width: 80,
              height: 8,
              background: 'linear-gradient(to right, #50a3ba, #eac736, #d94e5d)',
              borderRadius: 2,
            }}
          />
          <span>高</span>
        </div>
      </div>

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
        🖱️ 拖动旋转 | 滚轮缩放
      </div>
    </div>
  );
}

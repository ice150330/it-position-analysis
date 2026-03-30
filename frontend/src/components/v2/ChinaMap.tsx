import { useEffect, useState } from 'react';
import styles from './ChinaMap.module.css';

interface CityData {
  name: string;
  value: number;
  lng: number;
  lat: number;
  job_count: number;
  avg_salary: number;
}

interface ChinaMapProps {
  data: CityData[];
  metric: 'avg_salary' | 'job_count' | 'growth_rate';
  onCityClick?: (city: string) => void;
}

export default function ChinaMap({ data, metric, onCityClick }: ChinaMapProps) {
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (data.length > 0) {
      setLoading(false);
    }
  }, [data]);

  // 找出最大/最小值
  const maxValue = data.length > 0 ? Math.max(...data.map(d => d.value)) : 0;
  const minValue = data.length > 0 ? Math.min(...data.map(d => d.value)) : 0;

  return (
    <div className={styles.container}>
      {loading && (
        <div className={styles.loading}>
          <div className={styles.spinner} />
          <span>加载地图数据中...</span>
        </div>
      )}
      
      <div className={styles.mapContent}>
        {/* 简化的地图展示 - 使用点图替代3D地图 */}
        <div className={styles.pointMap}>
          {data.slice(0, 20).map((city, _idx) => {
            const intensity = (city.value - minValue) / (maxValue - minValue || 1);
            const size = 8 + intensity * 20;
            
            // 简化的坐标映射 (大致的中国地图比例)
            // 经度: 80-130 -> 0-100%
            // 纬度: 18-50 -> 100-0%
            const x = ((city.lng - 80) / 50) * 100;
            const y = ((50 - city.lat) / 32) * 100;
            
            return (
              <div
                key={city.name}
                className={styles.cityPoint}
                style={{
                  left: `${Math.max(5, Math.min(95, x))}%`,
                  top: `${Math.max(5, Math.min(95, y))}%`,
                  width: size,
                  height: size,
                  backgroundColor: `rgba(0, 212, 255, ${0.3 + intensity * 0.7})`,
                  boxShadow: `0 0 ${size}px rgba(0, 212, 255, ${intensity})`,
                }}
                onClick={() => onCityClick?.(city.name)}
              >
                <span className={styles.cityLabel}>{city.name}</span>
                <span className={styles.cityValue}>
                  {metric === 'avg_salary' ? `¥${(city.value / 1000).toFixed(1)}k` : city.value}
                </span>
              </div>
            );
          })}
        </div>
        
        {/* 图例 */}
        <div className={styles.legend}>
          <div className={styles.legendTitle}>
            {metric === 'avg_salary' ? '平均薪资' : metric === 'job_count' ? '职位数量' : '增长率'}
          </div>
          <div className={styles.legendScale}>
            <span>低</span>
            <div className={styles.legendBar} />
            <span>高</span>
          </div>
          <div className={styles.legendValues}>
            <span>{minValue.toLocaleString()}</span>
            <span>{maxValue.toLocaleString()}</span>
          </div>
        </div>
      </div>
    </div>
  );
}


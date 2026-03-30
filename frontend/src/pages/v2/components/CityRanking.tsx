import React from 'react';
import { motion } from 'framer-motion';
import { GlassCard } from '../../../components/v2/GlassCard';
import { TrophyOutlined, FireOutlined, RiseOutlined } from '@ant-design/icons';
import styles from './CityRanking.module.css';

interface CityData {
  area: string;
  count: number;
  avg_salary?: number;
}

interface CityRankingProps {
  data: CityData[];
}

/**
 * 城市排行组件 v2.0
 * 展示热门招聘城市TOP列表
 */
const CityRanking: React.FC<CityRankingProps> = ({ data }) => {
  // 获取排名图标
  const getRankIcon = (index: number) => {
    if (index === 0) return <TrophyOutlined className={`${styles.rankIcon} ${styles.gold}`} />;
    if (index === 1) return <TrophyOutlined className={`${styles.rankIcon} ${styles.silver}`} />;
    if (index === 2) return <TrophyOutlined className={`${styles.rankIcon} ${styles.bronze}`} />;
    return <span className={styles.rankNumber}>{index + 1}</span>;
  };

  // 获取热度描述
  const getHeatLevel = (count: number) => {
    if (count > 5000) return { label: '超热', color: styles.heatSuper };
    if (count > 3000) return { label: '火热', color: styles.heatHot };
    if (count > 1000) return { label: '热门', color: styles.heatWarm };
    return { label: '一般', color: styles.heatNormal };
  };

  return (
    <GlassCard title="🔥 热门城市TOP10" glowColor="orange">
      <div className={styles.rankingList}>
        {data.slice(0, 10).map((city, index) => {
          const heat = getHeatLevel(city.count);
          const percentage = Math.min((city.count / (data[0]?.count || 1)) * 100, 100);
          
          return (
            <motion.div
              key={city.area}
              className={styles.rankingItem}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3, delay: index * 0.05 }}
              whileHover={{ scale: 1.02, backgroundColor: 'rgba(0, 212, 255, 0.05)' }}
            >
              <div className={styles.rankBadge}>
                {getRankIcon(index)}
              </div>
              
              <div className={styles.cityInfo}>
                <div className={styles.cityName}>{city.area}</div>
                <div className={styles.cityBar}>
                  <motion.div
                    className={styles.cityBarFill}
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{ duration: 0.8, delay: index * 0.1 }}
                    style={{
                      background: index < 3 
                        ? 'linear-gradient(90deg, #00d4ff, #7c3aed)' 
                        : 'linear-gradient(90deg, #64748b, #94a3b8)'
                    }}
                  />
                </div>
              </div>
              
              <div className={styles.cityStats}>
                <div className={styles.jobCount}>
                  <FireOutlined /> {city.count.toLocaleString()}
                </div>
                <div className={`${styles.heatTag} ${heat.color}`}>
                  {heat.label}
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>
    </GlassCard>
  );
};

export default CityRanking;

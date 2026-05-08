import React from 'react';
import { motion } from 'framer-motion';
import { useCountUp } from '../../hooks/useCountUp';
import { IconTrendUp, IconTrendDown } from '../../icons';
import GlassCard from '../v2/GlassCard';
import styles from './KpiCard.module.css';

interface KpiCardProps {
  title: string;
  value: number;
  suffix?: string;
  prefix?: string;
  trend?: number;
  icon: React.ReactNode;
  color?: 'primary' | 'secondary' | 'tertiary' | 'quaternary';
  delay?: number;
}

const KpiCard: React.FC<KpiCardProps> = ({
  title,
  value,
  suffix = '',
  prefix = '',
  trend,
  icon,
  color = 'primary',
  delay = 0,
}) => {
  const { value: animatedValue } = useCountUp(value, 2000);
  const isPositive = trend !== undefined && trend >= 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay, ease: [0.22, 1, 0.36, 1] }}
    >
      <GlassCard>
        <div className={styles.kpiCard}>
          <div className={`${styles.iconWrapper} ${styles[color]}`}>
            {icon}
          </div>
          <div className={styles.content}>
            <div className={styles.title}>{title}</div>
            <div className={styles.value}>
              <span className={styles.prefix}>{prefix}</span>
              <span>{animatedValue.toLocaleString()}</span>
              <span className={styles.suffix}>{suffix}</span>
            </div>
            {trend !== undefined && (
              <div className={`${styles.trend} ${isPositive ? styles.positive : styles.negative}`}>
                {isPositive ? <IconTrendUp size={14} /> : <IconTrendDown size={14} />}
                <span>{Math.abs(trend)}%</span>
              </div>
            )}
          </div>
        </div>
      </GlassCard>
    </motion.div>
  );
};

export default KpiCard;

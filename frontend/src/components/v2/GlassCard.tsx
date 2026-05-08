import React from 'react';
import { motion } from 'framer-motion';
import styles from './GlassCard.module.css';

interface GlassCardProps {
  children: React.ReactNode;
  title?: React.ReactNode;
  className?: string;
  glowColor?: 'primary' | 'purple' | 'orange' | 'green' | 'none';
  hoverEffect?: boolean;
  onClick?: () => void;
}

/**
 * Glass Card Component - Minimal Glass Design
 * Clean, low-saturation, no glow effects (glowColor prop kept for compatibility)
 */
const GlassCard: React.FC<GlassCardProps> = ({
  children,
  title,
  className = '',
  glowColor: _glowColor, // Kept for compatibility but not used
  hoverEffect = true,
  onClick,
}) => {
  return (
    <motion.div
      className={`${styles.glassCard} ${className}`}
      whileHover={hoverEffect ? {
        scale: 1.01,
        y: -2,
      } : undefined}
      transition={{ duration: 0.25, ease: 'easeOut' }}
      onClick={onClick}
    >
      {title && (
        <div className={styles.cardHeader}>
          {typeof title === 'string' ? (
            <h3 className={styles.cardTitle}>{title}</h3>
          ) : (
            title
          )}
        </div>
      )}
      <div className={styles.cardContent}>
        {children}
      </div>
    </motion.div>
  );
};

/**
 * Stat Card - For displaying key metrics
 */
interface StatCardProps {
  title: string;
  value: string | number;
  unit?: string;
  trend?: number;
  icon?: React.ReactNode;
  color?: 'primary' | 'secondary' | 'tertiary' | 'quaternary';
  glowColor?: 'primary' | 'purple' | 'orange' | 'green';
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  unit = '',
  trend,
  icon,
  color = 'primary',
}) => {
  return (
    <GlassCard>
      <div className={styles.statCard}>
        <div className={`${styles.statIcon} ${styles[color]}`}>
          {icon}
        </div>
        <div className={styles.statInfo}>
          <div className={styles.statTitle}>{title}</div>
          <div className={styles.statValue}>
            {value}
            {unit && <span className={styles.statUnit}>{unit}</span>}
          </div>
          {trend !== undefined && (
            <div className={`${styles.statTrend} ${trend >= 0 ? styles.trendUp : styles.trendDown}`}>
              {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
            </div>
          )}
        </div>
      </div>
    </GlassCard>
  );
};

/**
 * Chart Card - For wrapping chart components
 */
interface ChartCardProps {
  title: string;
  children: React.ReactNode;
  height?: number;
  glowColor?: 'primary' | 'purple' | 'orange' | 'green';
  extra?: React.ReactNode;
}

export const ChartCard: React.FC<ChartCardProps> = ({
  title,
  children,
  height = 400,
  extra,
}) => {
  return (
    <GlassCard
      title={
        <div className={styles.chartCardHeader}>
          <span>{title}</span>
          {extra && <span className={styles.chartCardExtra}>{extra}</span>}
        </div>
      }
    >
      <div className={styles.chartContainer} style={{ height }}>
        {children}
      </div>
    </GlassCard>
  );
};

export default GlassCard;

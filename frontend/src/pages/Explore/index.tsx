import React from 'react';
import { motion } from 'framer-motion';
import GlassCard from '../../components/v2/GlassCard';
import { IconCompass } from '../../icons';
import styles from './Explore.module.css';

const Explore: React.FC = () => {
  return (
    <motion.div
      className={styles.explore}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className={styles.header}>
        <h1 className={styles.title}>
          <span className="gradient-text">行业探索</span>
        </h1>
        <p className={styles.subtitle}>公司规模、福利、领域与远程工作分析</p>
      </div>

      <div className={styles.comingSoon}>
        <GlassCard>
          <div className={styles.comingSoonContent}>
            <IconCompass size={48} className={styles.comingSoonIcon} />
            <h2 className={styles.comingSoonTitle}>即将上线</h2>
            <p className={styles.comingSoonDesc}>
              行业探索模块正在开发中，将提供公司分析、福利分析、领域分析和远程工作趋势等深度洞察。
            </p>
          </div>
        </GlassCard>
      </div>
    </motion.div>
  );
};

export default Explore;

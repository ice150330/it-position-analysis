import React from 'react';
import { motion } from 'framer-motion';
import GlassCard from '../../components/v2/GlassCard';
import { IconGitCompare } from '../../icons';
import styles from './Compare.module.css';

const Compare: React.FC = () => {
  return (
    <motion.div
      className={styles.compare}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className={styles.header}>
        <h1 className={styles.title}>
          <span className="gradient-text">对比工具</span>
        </h1>
        <p className={styles.subtitle}>城市、技术与公司多维度对比分析</p>
      </div>

      <div className={styles.comingSoon}>
        <GlassCard>
          <div className={styles.comingSoonContent}>
            <IconGitCompare size={48} className={styles.comingSoonIcon} />
            <h2 className={styles.comingSoonTitle}>即将上线</h2>
            <p className={styles.comingSoonDesc}>
              对比工具模块正在开发中，将支持城市对比、技术对比和公司对比等多维度并排分析。
            </p>
          </div>
        </GlassCard>
      </div>
    </motion.div>
  );
};

export default Compare;

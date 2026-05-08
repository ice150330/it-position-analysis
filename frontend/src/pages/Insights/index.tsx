import React from 'react';
import { motion } from 'framer-motion';
import GlassCard from '../../components/v2/GlassCard';
import { IconBrain } from '../../icons';
import styles from './Insights.module.css';

const Insights: React.FC = () => {
  return (
    <motion.div
      className={styles.insights}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className={styles.header}>
        <h1 className={styles.title}>
          <span className="gradient-text">趋势洞察</span>
        </h1>
        <p className={styles.subtitle}>前瞻性预测与智能推荐</p>
      </div>

      <div className={styles.comingSoon}>
        <GlassCard>
          <div className={styles.comingSoonContent}>
            <IconBrain size={48} className={styles.comingSoonIcon} />
            <h2 className={styles.comingSoonTitle}>即将上线</h2>
            <p className={styles.comingSoonDesc}>
              趋势洞察模块正在开发中，将提供技术趋势预测、技能路径规划、职业晋升建议、薪资谈判助手和BERT智能匹配等功能。
            </p>
          </div>
        </GlassCard>
      </div>
    </motion.div>
  );
};

export default Insights;

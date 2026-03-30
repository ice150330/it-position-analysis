import React from 'react';
import { motion } from 'framer-motion';
import { GlassCard } from '../../../components/v2/GlassCard';
import { CodeOutlined, RocketOutlined, StarOutlined } from '@ant-design/icons';
import styles from './TechCloud.module.css';

interface SkillData {
  name: string;
  popularity: number;
}

interface TechCloudProps {
  data: SkillData[];
}

/**
 * 技术云图组件 v2.0
 * 展示热门技术栈词云
 */
const TechCloud: React.FC<TechCloudProps> = ({ data }) => {
  // 获取技能图标
  const getSkillIcon = (name: string) => {
    const iconMap: Record<string, string> = {
      'Python': '🐍',
      'Java': '☕',
      'Go': '🔵',
      'JavaScript': '🟨',
      'TypeScript': '📘',
      'React': '⚛️',
      'Vue': '🟩',
      'Spring Boot': '🍃',
      'MySQL': '🐬',
      'Redis': '🔴',
      'Docker': '🐳',
      'Kubernetes': '☸️',
      'AI': '🤖',
      '机器学习': '🧠',
    };
    return iconMap[name] || '💻';
  };

  // 计算字体大小
  const getFontSize = (popularity: number, max: number) => {
    const min = Math.min(...data.map(d => d.popularity));
    const ratio = (popularity - min) / (max - min || 1);
    return 12 + ratio * 16; // 12px ~ 28px
  };

  const maxPopularity = Math.max(...data.map(d => d.popularity));

  return (
    <GlassCard title="💻 热门技术栈" glowColor="purple">
      <div className={styles.cloudContainer}>
        {/* 顶部统计 */}
        <div className={styles.techStats}>
          <div className={styles.statItem}>
            <CodeOutlined />
            <span>{data.length} 种技术</span>
          </div>
          <div className={styles.statItem}>
            <RocketOutlined />
            <span>实时更新</span>
          </div>
        </div>

        {/* 词云 */}
        <div className={styles.wordCloud}>
          {data.map((skill, index) => {
            const fontSize = getFontSize(skill.popularity, maxPopularity);
            const isTop3 = index < 3;
            
            return (
              <motion.div
                key={skill.name}
                className={`${styles.techTag} ${isTop3 ? styles.topTech : ''}`}
                style={{ fontSize: `${fontSize}px` }}
                initial={{ opacity: 0, scale: 0 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ 
                  duration: 0.5, 
                  delay: index * 0.05,
                  type: "spring",
                  stiffness: 200
                }}
                whileHover={{ 
                  scale: 1.15,
                  textShadow: '0 0 20px rgba(0, 212, 255, 0.8)'
                }}
              >
                <span className={styles.techIcon}>{getSkillIcon(skill.name)}</span>
                <span className={styles.techName}>{skill.name}</span>
                {isTop3 && <StarOutlined className={styles.starIcon} />}
              </motion.div>
            );
          })}
        </div>

        {/* 底部提示 */}
        <div className={styles.cloudHint}>
          <span>💡 字体越大表示热度越高</span>
        </div>
      </div>
    </GlassCard>
  );
};

export default TechCloud;

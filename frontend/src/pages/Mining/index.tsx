import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Tabs, Form, Select, Spin, Empty } from 'antd';

import GlassCard from '../../components/v2/GlassCard';
import GlassButton from '../../components/GlassButton';
import {
  IconDollar, IconAlertTriangle,
  IconSearch, IconInfo
} from '../../icons';
import type { MiningPredictResult, MiningFormValues } from '../../types';
import styles from './Mining.module.css';

const { Option } = Select;

const Mining: React.FC = () => {
  const [predictForm] = Form.useForm();
  const [predictResult, setPredictResult] = useState<MiningPredictResult | null>(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('predict');

  const handlePredict = async (values: MiningFormValues) => {
    setPredictLoading(true);
    try {
      const res = await fetch('/api/v1/mining/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          experience: values.experience,
          education: values.education + 1,
          tech_stack: values.tech || [],
          city: values.city,
        }),
        signal: AbortSignal.timeout(30000),
      });
      const data = await res.json();
      if (data.success) setPredictResult(data.data);
    } finally {
      setPredictLoading(false);
    }
  };

  const tabs = [
    { key: 'predict', label: '薪资预测', icon: <IconDollar size={16} /> },
    { key: 'cluster', label: '职位聚类', icon: <IconInfo size={16} /> },
    { key: 'anomaly', label: '异常检测', icon: <IconAlertTriangle size={16} /> },
    { key: 'recommend', label: '职位推荐', icon: <IconSearch size={16} /> },
    { key: 'insights', label: '智能洞察', icon: <IconInfo size={16} /> },
  ];

  return (
    <motion.div
      className={styles.mining}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className={styles.header}>
        <div>
          <h1 className={styles.title}>
            <span className="gradient-text">数据挖掘</span>
          </h1>
          <p className={styles.subtitle}>AI算法驱动的深度数据洞察</p>
        </div>
      </div>

      <GlassCard>
        <div className={styles.tabsContainer}>
          <Tabs
            activeKey={activeTab}
            onChange={setActiveTab}
            className={styles.customTabs}
            items={tabs.map(tab => ({
              key: tab.key,
              label: (
                <span className={styles.tabLabel}>
                  {tab.icon}
                  {tab.label}
                </span>
              ),
              children: (
                <div className={styles.tabContent}>
                  {tab.key === 'predict' && (
                    <div className={styles.predictPanel}>
                      <div className={styles.predictForm}>
                        <h3 className={styles.panelTitle}>AI 薪资预测器</h3>
                        <Spin spinning={predictLoading}>
                          <Form form={predictForm} layout="vertical" onFinish={handlePredict}>
                            <div className={styles.formRow}>
                              <Form.Item name="experience" label="工作经验" rules={[{ required: true }]} className={styles.formItem}>
                                <Select placeholder="选择经验">
                                  <Option value={0}>应届</Option>
                                  <Option value={1}>1-3年</Option>
                                  <Option value={2}>3-5年</Option>
                                  <Option value={3}>5-10年</Option>
                                  <Option value={4}>10年+</Option>
                                </Select>
                              </Form.Item>
                              <Form.Item name="education" label="学历" rules={[{ required: true }]} className={styles.formItem}>
                                <Select placeholder="选择学历">
                                  <Option value={0}>大专</Option>
                                  <Option value={1}>本科</Option>
                                  <Option value={2}>硕士</Option>
                                  <Option value={3}>博士</Option>
                                </Select>
                              </Form.Item>
                            </div>
                            <Form.Item name="tech" label="技术栈">
                              <Select mode="multiple" placeholder="选择技术">
                                {['Python','Java','Go','Vue','React','大数据','AI/ML','算法'].map(t => (
                                  <Option key={t} value={t}>{t}</Option>
                                ))}
                              </Select>
                            </Form.Item>
                            <Form.Item name="city" label="目标城市">
                              <Select placeholder="选择城市">
                                {['北京','上海','深圳','杭州','广州','成都'].map(c => (
                                  <Option key={c} value={c}>{c}</Option>
                                ))}
                              </Select>
                            </Form.Item>
                            <GlassButton variant="primary" size="lg" onClick={() => predictForm.submit()}>
                              开始预测
                            </GlassButton>
                          </Form>
                        </Spin>
                      </div>
                      {predictResult && (
                        <motion.div
                          className={styles.predictResult}
                          initial={{ opacity: 0, scale: 0.9 }}
                          animate={{ opacity: 1, scale: 1 }}
                          transition={{ duration: 0.4 }}
                        >
                          <div className={styles.resultTitle}>预测薪资范围</div>
                          <div className={styles.resultValue}>
                            <span className="gradient-text">
                              ¥{(predictResult.predicted_salary?.min / 1000).toFixed(1)}k
                            </span>
                            <span className={styles.resultSeparator}> - </span>
                            <span className="gradient-text">
                              ¥{(predictResult.predicted_salary?.max / 1000).toFixed(1)}k
                            </span>
                          </div>
                          <div className={styles.resultExpected}>
                            期望薪资: ¥{(predictResult.predicted_salary?.expected / 1000).toFixed(1)}k
                          </div>
                          <div className={styles.resultConfidence}>
                            置信度: {predictResult.confidence}%
                          </div>
                        </motion.div>
                      )}
                    </div>
                  )}
                  {tab.key !== 'predict' && (
                    <div className={styles.placeholder}>
                      <Empty
                        image={Empty.PRESENTED_IMAGE_SIMPLE}
                        description={
                          <span style={{ color: 'var(--text-tertiary)' }}>
                            该功能模块正在完善中
                          </span>
                        }
                      />
                    </div>
                  )}
                </div>
              ),
            }))}
          />
        </div>
      </GlassCard>
    </motion.div>
  );
};

export default Mining;

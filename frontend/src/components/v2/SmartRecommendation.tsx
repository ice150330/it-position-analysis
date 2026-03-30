import { useState } from 'react';
import { Input, Button, Card, List, Tag, Spin, Empty, Typography, Divider } from 'antd';
import { SearchOutlined, DollarOutlined } from '@ant-design/icons';
import styles from './SmartRecommendation.module.css';

const { TextArea } = Input;
const { Title, Text } = Typography;

interface JobMatch {
  id: number;
  job_name: string;
  company_name: string;
  area: string;
  salary_avg: number;
  similarity: number;
}

interface SalaryAdvice {
  market_data: {
    avg_salary: number;
    max_salary: number;
    sample_size: number;
  };
  suggested_range: {
    min: number;
    max: number;
    target: number;
  };
  negotiation_tips: string[];
}

export default function SmartRecommendation() {
  const [resumeText, setResumeText] = useState('');
  const [loading, setLoading] = useState(false);
  const [recommendations, setRecommendations] = useState<JobMatch[]>([]);
  const [salaryAdvice, setSalaryAdvice] = useState<SalaryAdvice | null>(null);
  const [mode, setMode] = useState<'jobs' | 'salary'>('jobs');

  const handleRecommend = async () => {
    if (!resumeText.trim()) return;
    setMode('jobs');
    setLoading(true);
    setSalaryAdvice(null);
    try {
      const response = await fetch('/api/v3/recommend/for-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ resume_text: resumeText, top_k: 5 }),
      });
      const data = await response.json();
      setRecommendations(data.recommendations || []);
    } catch (error) {
      console.error('推荐失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSalaryAdvice = async () => {
    setMode('salary');
    setLoading(true);
    setRecommendations([]);
    try {
      const city = resumeText.includes('北京') ? '北京' : 
                   resumeText.includes('上海') ? '上海' : 
                   resumeText.includes('深圳') ? '深圳' : '北京';
      const response = await fetch(`/api/v3/recommend/salary-negotiation?city=${city}&role=Python&years_exp=3`);
      const data = await response.json();
      setSalaryAdvice(data);
    } catch (error) {
      console.error('获取薪资建议失败:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.inputSection}>
        <Title level={4} className={styles.title}>
          <SearchOutlined /> AI智能推荐
        </Title>
        <TextArea
          placeholder="粘贴您的简历内容，AI将为您推荐匹配职位..."
          value={resumeText}
          onChange={(e) => setResumeText(e.target.value)}
          rows={6}
          className={styles.textarea}
        />
        <div className={styles.buttonGroup}>
          <Button
            type="primary"
            icon={<SearchOutlined />}
            onClick={handleRecommend}
            loading={loading && mode === 'jobs'}
            disabled={!resumeText.trim()}
            className={styles.primaryButton}
          >
            推荐职位
          </Button>
          <Button
            icon={<DollarOutlined />}
            onClick={handleSalaryAdvice}
            loading={loading && mode === 'salary'}
            disabled={!resumeText.trim()}
            className={styles.secondaryButton}
          >
            薪资建议
          </Button>
        </div>
      </div>

      <Divider className={styles.divider} />

      <div className={styles.resultsSection}>
        {loading ? (
          <div className={styles.loading}>
            <Spin size="large" />
            <Text className={styles.loadingText}>AI分析中...</Text>
          </div>
        ) : recommendations.length > 0 ? (
          <List
            header={<div className={styles.listHeader}>推荐职位 ({recommendations.length})</div>}
            dataSource={recommendations}
            renderItem={(item) => (
              <List.Item className={styles.listItem}>
                <Card className={styles.jobCard} size="small">
                  <div className={styles.jobHeader}>
                    <span className={styles.jobName}>{item.job_name}</span>
                    <Tag color="cyan" className={styles.similarityTag}>
                      匹配度 {(item.similarity * 100).toFixed(0)}%
                    </Tag>
                  </div>
                  <div className={styles.jobInfo}>
                    <Text className={styles.company}>{item.company_name}</Text>
                    <span className={styles.divider}>|</span>
                    <Text className={styles.location}>{item.area}</Text>
                    <span className={styles.divider}>|</span>
                    <Text className={styles.salary}>¥{item.salary_avg?.toLocaleString()}</Text>
                  </div>
                </Card>
              </List.Item>
            )}
          />
        ) : salaryAdvice ? (
          <div className={styles.salaryContent}>
            <Title level={5} className={styles.salaryTitle}>
              <DollarOutlined /> 薪资谈判建议
            </Title>
            
            <div className={styles.salarySection}>
              <Text className={styles.sectionLabel}>市场数据</Text>
              <div className={styles.marketData}>
                <div className={styles.dataItem}>
                  <span className={styles.label}>平均薪资</span>
                  <span className={styles.value}>¥{salaryAdvice.market_data.avg_salary?.toLocaleString()}</span>
                </div>
                <div className={styles.dataItem}>
                  <span className={styles.label}>最高薪资</span>
                  <span className={styles.value}>¥{salaryAdvice.market_data.max_salary?.toLocaleString()}</span>
                </div>
                <div className={styles.dataItem}>
                  <span className={styles.label}>样本数量</span>
                  <span className={styles.value}>{salaryAdvice.market_data.sample_size}</span>
                </div>
              </div>
            </div>

            <Divider className={styles.innerDivider} />

            <div className={styles.salarySection}>
              <Text className={styles.sectionLabel}>建议薪资范围</Text>
              <div className={styles.salaryRange}>
                <div className={styles.rangeItem}>
                  <span className={styles.rangeLabel}>最低</span>
                  <span className={styles.rangeValue}>¥{salaryAdvice.suggested_range.min?.toLocaleString()}</span>
                </div>
                <div className={`${styles.rangeItem} ${styles.highlight}`}>
                  <span className={styles.rangeLabel}>目标</span>
                  <span className={styles.rangeValue}>¥{salaryAdvice.suggested_range.target?.toLocaleString()}</span>
                </div>
                <div className={styles.rangeItem}>
                  <span className={styles.rangeLabel}>最高</span>
                  <span className={styles.rangeValue}>¥{salaryAdvice.suggested_range.max?.toLocaleString()}</span>
                </div>
              </div>
            </div>

            <Divider className={styles.innerDivider} />

            <div className={styles.tipsSection}>
              <Text className={styles.sectionLabel}>谈判技巧</Text>
              <ul className={styles.tipsList}>
                {salaryAdvice.negotiation_tips.map((tip: string, index: number) => (
                  <li key={index} className={styles.tipItem}>{tip}</li>
                ))}
              </ul>
            </div>
          </div>
        ) : (
          <Empty
            image={Empty.PRESENTED_IMAGE_SIMPLE}
            description="输入简历内容获取AI推荐"
            className={styles.empty}
          />
        )}
      </div>
    </div>
  );
}

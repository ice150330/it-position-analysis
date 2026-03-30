import { useEffect, useState } from 'react';
import { Card, Row, Col, Tag } from 'antd';
import ReactECharts from 'echarts-for-react';
import { getTechTrends } from '../services/api';
import './TechStack.css';

const TechStack = () => {
  const [techData, setTechData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const res = await getTechTrends(20);
    setTechData(res.data.keywords);
    setLoading(false);
  };

  const chartOption = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '15%', containLabel: true },
    xAxis: {
      type: 'category',
      data: techData.map(t => t.keyword),
      axisLabel: { rotate: 45 },
    },
    yAxis: [
      { type: 'value', name: '需求量' },
      { type: 'value', name: '薪资', axisLabel: { formatter: (v: number) => `${v/1000}k` } },
    ],
    series: [
      {
        type: 'bar',
        data: techData.map(t => t.count),
        itemStyle: { color: '#2563eb' },
      },
      {
        type: 'line',
        yAxisIndex: 1,
        data: techData.map(t => t.avg_salary),
        itemStyle: { color: '#f97316' },
      },
    ],
  };

  return (
    <div className="tech-page">
      <Row gutter={[24, 24]}>
        <Col span={24}>
          <Card title="🔥 热门技术栈分析" loading={loading}>
            <ReactECharts option={chartOption} style={{ height: 450 }} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        <Col span={24}>
          <Card title="🏷️ 技术标签云" loading={loading}>
            <div className="tech-tags">
              {techData.map((tech, idx) => (
                <Tag
                  key={idx}
                  color={['blue', 'purple', 'orange', 'green', 'cyan'][idx % 5]}
                  className="tech-tag"
                  style={{ fontSize: 14 + Math.min(tech.count / 100, 10) }}
                >
                  {tech.keyword}
                </Tag>
              ))}
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default TechStack;

import { useEffect, useState } from 'react';
import { Card, Row, Col, Progress } from 'antd';
import ReactECharts from 'echarts-for-react';
import { getExpSalary } from '../services/api';
import './ExperienceAnalysis.css';

const ExperienceAnalysis = () => {
  const [expData, setExpData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const res = await getExpSalary();
    setExpData(res.data.exp_levels);
    setLoading(false);
  };

  const chartOption = {
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: expData.map(e => e.exp),
      axisLabel: { rotate: 0 },
    },
    yAxis: {
      type: 'value',
      axisLabel: { formatter: (v: number) => `${v/1000}k` },
    },
    series: [{
      type: 'line',
      data: expData.map(e => e.avg_salary),
      smooth: true,
      symbolSize: 10,
      lineStyle: { width: 3, color: '#2563eb' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(37,99,235,0.3)' },
            { offset: 1, color: 'rgba(37,99,235,0.05)' },
          ],
        },
      },
    }],
  };

  return (
    <div className="experience-page">
      <Row gutter={[24, 24]}>
        <Col xs={24} lg={16}>
          <Card title="📈 薪资成长曲线" loading={loading}>
            <ReactECharts option={chartOption} style={{ height: 400 }} />
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="🎯 各阶段薪资分布" loading={loading}>
            {expData.map((exp, idx) => (
              <div key={idx} className="exp-item">
                <div className="exp-header">
                  <span>{exp.exp}</span>
                  <span className="exp-salary">¥{(exp.avg_salary/1000).toFixed(1)}k</span>
                </div>
                <Progress
                  percent={Math.round((exp.avg_salary / 30000) * 100)}
                  strokeColor={['#2563eb', '#7c3aed', '#f97316', '#10b981'][idx % 4]}
                  showInfo={false}
                />
                <div className="exp-count">{exp.job_count} 个职位</div>
              </div>
            ))}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default ExperienceAnalysis;

import { useEffect, useState } from 'react';
import { Card, Row, Col, Select, Button, Table } from 'antd';
import ReactECharts from 'echarts-for-react';
import { getCitySalary } from '../services/api';
import './CityAnalysis.css';

const CityAnalysis = () => {
  const [cityData, setCityData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [compareCities, setCompareCities] = useState<string[]>([]);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    const res = await getCitySalary(20);
    setCityData(res.data.cities);
    setLoading(false);
  };

  const chartOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
    },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { formatter: (v: number) => `${v/1000}k` },
    },
    yAxis: {
      type: 'category',
      data: [...cityData].reverse().map(c => c.city),
    },
    series: [{
      type: 'bar',
      data: [...cityData].reverse().map(c => c.avg_salary),
      itemStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 1, y2: 0,
          colorStops: [
            { offset: 0, color: '#2563eb' },
            { offset: 1, color: '#7c3aed' },
          ],
        },
        borderRadius: [0, 4, 4, 0],
      },
    }],
  };

  const columns = [
    { title: '排名', dataIndex: 'index', render: (_: any, __: any, i: number) => i + 1 },
    { title: '城市', dataIndex: 'city' },
    { title: '平均薪资', dataIndex: 'avg_salary', render: (v: number) => `¥${(v/1000).toFixed(1)}k` },
    { title: '职位数', dataIndex: 'job_count' },
    { title: '薪资中位数', dataIndex: 'median_salary', render: (v: number) => `¥${(v/1000).toFixed(1)}k` },
  ];

  return (
    <div className="city-analysis-page">
      <Row gutter={[24, 24]}>
        <Col span={24}>
          <Card title="🏙️ 城市薪资排行榜" loading={loading}>
            <div className="city-compare-bar">
              <span>城市对比:</span>
              <Select
                mode="multiple"
                placeholder="选择城市对比"
                value={compareCities}
                onChange={setCompareCities}
                style={{ width: 300, marginLeft: 8 }}
                options={cityData.map(c => ({ label: c.city, value: c.city }))}
              />
              <Button type="primary" style={{ marginLeft: 8 }}>开始对比</Button>
            </div>
            <ReactECharts option={chartOption} style={{ height: 500 }} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        <Col span={24}>
          <Card title="📊 城市数据详情" loading={loading}>
            <Table
              columns={columns}
              dataSource={cityData}
              rowKey="city"
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default CityAnalysis;

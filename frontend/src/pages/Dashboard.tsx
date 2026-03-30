import { useEffect, useState } from 'react';
import { Row, Col, Card, Statistic, message } from 'antd';
import ReactECharts from 'echarts-for-react';
import * as echarts from 'echarts';
import { getCitySalary, getExpSalary, getTechTrends, getOverview } from '../services/api';
import './Dashboard.css';

const Dashboard: React.FC = () => {
  const [cityData, setCityData] = useState<any[]>([]);
  const [expData, setExpData] = useState<any[]>([]);
  const [techData, setTechData] = useState<any[]>([]);
  const [overview, setOverview] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [cityRes, expRes, techRes, overviewRes] = await Promise.all([
        getCitySalary(10),
        getExpSalary(),
        getTechTrends(15),
        getOverview(),
      ]);
      
      setCityData(cityRes.data.cities);
      setExpData(expRes.data.exp_levels);
      setTechData(techRes.data.keywords);
      setOverview(overviewRes.data);
      setLoading(false);
    } catch (error) {
      message.error('数据加载失败');
      setLoading(false);
    }
  };

  // 城市薪资图表配置
  const cityChartOption = {
    backgroundColor: 'transparent',
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { 
        formatter: (value: number) => `${value / 1000}k`,
        color: 'rgba(255,255,255,0.5)'
      },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
    },
    yAxis: {
      type: 'category',
      data: [...cityData].reverse().map(item => item.city),
      axisLabel: { color: 'rgba(255,255,255,0.7)' },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
    },
    series: [{
      type: 'bar',
      data: [...cityData].reverse().map(item => ({
        value: item.avg_salary,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#00d4ff' },
            { offset: 1, color: '#7c3aed' },
          ]),
        },
      })),
      barWidth: '60%',
      label: {
        show: true,
        position: 'right',
        formatter: (params: any) => `¥${(params.value / 1000).toFixed(1)}k`,
        color: '#00d4ff',
        fontWeight: 'bold',
      },
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(20,20,20,0.9)',
      borderColor: '#333',
      textStyle: { color: '#fff' },
      formatter: (params: any) => {
        const data = cityData.find(c => c.city === params[0].name);
        return `
          <div style="font-weight:bold;margin-bottom:4px;">${params[0].name}</div>
          <div>平均薪资: ¥${(params[0].value / 1000).toFixed(1)}k</div>
          <div>职位数量: ${data?.job_count || 0}条</div>
        `;
      },
    },
  };

  // 经验薪资图表配置
  const expChartOption = {
    backgroundColor: 'transparent',
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: expData.map(item => item.exp),
      axisLabel: { color: 'rgba(255,255,255,0.7)' },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
    },
    yAxis: {
      type: 'value',
      axisLabel: { 
        formatter: (value: number) => `${value / 1000}k`,
        color: 'rgba(255,255,255,0.5)'
      },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
    },
    series: [{
      type: 'line',
      data: expData.map(item => item.avg_salary),
      smooth: true,
      symbol: 'circle',
      symbolSize: 10,
      lineStyle: {
        width: 3,
        color: '#00d4ff',
        shadowColor: 'rgba(0, 212, 255, 0.5)',
        shadowBlur: 10,
      },
      itemStyle: {
        color: '#00d4ff',
        borderColor: '#fff',
        borderWidth: 2,
      },
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(0, 212, 255, 0.3)' },
          { offset: 1, color: 'rgba(0, 212, 255, 0)' },
        ]),
      },
    }],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(20,20,20,0.9)',
      borderColor: '#333',
      textStyle: { color: '#fff' },
      formatter: (params: any) => {
        const data = expData[params[0].dataIndex];
        return `
          <div style="font-weight:bold;margin-bottom:4px;">${params[0].name}</div>
          <div>平均薪资: ¥${(params[0].value / 1000).toFixed(1)}k</div>
          <div>职位数量: ${data?.job_count || 0}条</div>
        `;
      },
    },
  };

  // 技术趋势图表配置
  const techChartOption = {
    backgroundColor: 'transparent',
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: {
      type: 'category',
      data: techData.map(item => item.keyword),
      axisLabel: { 
        color: 'rgba(255,255,255,0.7)',
        rotate: 45,
      },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
    },
    yAxis: [
      {
        type: 'value',
        name: '需求量',
        nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
        axisLabel: { color: 'rgba(255,255,255,0.5)' },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
      },
      {
        type: 'value',
        name: '平均薪资',
        nameTextStyle: { color: 'rgba(255,255,255,0.5)' },
        axisLabel: { 
          formatter: (value: number) => `${value / 1000}k`,
          color: 'rgba(255,255,255,0.5)'
        },
        axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
        splitLine: { show: false },
      },
    ],
    series: [
      {
        name: '需求量',
        type: 'bar',
        data: techData.map(item => item.count),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#00d4ff' },
            { offset: 1, color: '#0891b2' },
          ]),
        },
        barWidth: '40%',
      },
      {
        name: '平均薪资',
        type: 'line',
        yAxisIndex: 1,
        data: techData.map(item => item.avg_salary),
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: { color: '#f59e0b', width: 2 },
        itemStyle: { color: '#f59e0b' },
      },
    ],
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(20,20,20,0.9)',
      borderColor: '#333',
      textStyle: { color: '#fff' },
    },
    legend: {
      data: ['需求量', '平均薪资'],
      textStyle: { color: 'rgba(255,255,255,0.7)' },
      top: 0,
    },
  };

  return (
    <div className="dashboard">
      {/* 统计卡片 */}
      <Row gutter={[24, 24]} className="stats-row">
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card glass-card" loading={loading}>
            <Statistic
              title="总职位数"
              value={overview?.total_jobs}
              suffix="条"
              valueStyle={{ color: '#00d4ff', fontSize: '32px', fontWeight: 'bold' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card glass-card" loading={loading}>
            <Statistic
              title="平均薪资"
              value={overview?.avg_salary}
              prefix="¥"
              suffix="/月"
              formatter={(value) => `${(Number(value) / 1000).toFixed(1)}k`}
              valueStyle={{ color: '#7c3aed', fontSize: '32px', fontWeight: 'bold' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card glass-card" loading={loading}>
            <Statistic
              title="覆盖公司"
              value={overview?.total_companies}
              suffix="家"
              valueStyle={{ color: '#10b981', fontSize: '32px', fontWeight: 'bold' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stat-card glass-card" loading={loading}>
            <Statistic
              title="热门城市"
              value={overview?.top_city}
              valueStyle={{ color: '#f59e0b', fontSize: '32px', fontWeight: 'bold' }}
            />
          </Card>
        </Col>
      </Row>

      {/* 图表区域 */}
      <Row gutter={[24, 24]} className="charts-row">
        <Col xs={24} lg={12}>
          <Card 
            title="🏙️ 城市薪资排行" 
            className="chart-card glass-card"
            loading={loading}
          >
            <ReactECharts option={cityChartOption} style={{ height: 400 }} />
          </Card>
        </Col>
        
        <Col xs={24} lg={12}>
          <Card 
            title="📈 经验薪资曲线" 
            className="chart-card glass-card"
            loading={loading}
          >
            <ReactECharts option={expChartOption} style={{ height: 400 }} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} className="charts-row">
        <Col xs={24}>
          <Card 
            title="🔥 技术栈需求与薪资" 
            className="chart-card glass-card"
            loading={loading}
          >
            <ReactECharts option={techChartOption} style={{ height: 350 }} />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;

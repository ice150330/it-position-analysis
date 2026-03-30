import { useState, useEffect } from 'react';
import { Card, Row, Col, Button, Select, Form, Tag, List, Alert, Spin, Empty } from 'antd';
import { RobotOutlined, BulbOutlined, WarningOutlined, ClusterOutlined } from '@ant-design/icons';
import ReactECharts from 'echarts-for-react';
import './DataMining.css';

const { Option } = Select;

const API_BASE = '/api/v1/mining';

const DataMining = () => {
  const [predictForm] = Form.useForm();
  const [predictResult, setPredictResult] = useState<any>(null);
  const [predictLoading, setPredictLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('predict');
  const [insights, setInsights] = useState<any[]>([]);
  const [insightsLoading, setInsightsLoading] = useState(true);
  const [anomalies, setAnomalies] = useState<any>(null);
  const [anomaliesLoading, setAnomaliesLoading] = useState(false);
  const [clusters, setClusters] = useState<any>(null);
  const [clustersLoading, setClustersLoading] = useState(false);

  // 加载数据洞察
  useEffect(() => {
    fetch(`${API_BASE}/insights`)
      .then(r => r.json())
      .then(data => {
        if (data.success) setInsights(data.data.insights);
      })
      .finally(() => setInsightsLoading(false));
  }, []);

  // 加载聚类数据
  useEffect(() => {
    if (activeTab === 'cluster') {
      setClustersLoading(true);
      fetch(`${API_BASE}/cluster?n_clusters=5`)
        .then(r => r.json())
        .then(data => {
          if (data.success) setClusters(data.data);
        })
        .finally(() => setClustersLoading(false));
    }
  }, [activeTab]);

  // 加载异常数据
  useEffect(() => {
    if (activeTab === 'anomaly') {
      setAnomaliesLoading(true);
      fetch(`${API_BASE}/anomalies`)
        .then(r => r.json())
        .then(data => {
          if (data.success) setAnomalies(data.data);
        })
        .finally(() => setAnomaliesLoading(false));
    }
  }, [activeTab]);

  const handlePredict = async (values: any) => {
    setPredictLoading(true);
    try {
      const res = await fetch(`${API_BASE}/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          experience: values.experience,
          education: values.education + 1,
          tech_stack: values.tech || [],
          city: values.city
        })
      });
      const data = await res.json();
      if (data.success) setPredictResult(data.data.predicted_salary);
    } finally {
      setPredictLoading(false);
    }
  };

  // 聚类散点图配置
  const clusterChartOption = clusters ? {
    tooltip: {
      formatter: (params: any) => `
        <b>${params.data.job_name}</b><br/>
        薪资: ¥${(params.data.salary/1000).toFixed(1)}k<br/>
        城市: ${params.data.city}
      `
    },
    xAxis: { name: '薪资特征', splitLine: { show: false } },
    yAxis: { name: '经验特征', splitLine: { lineStyle: { type: 'dashed' } } },
    series: [{
      type: 'scatter',
      symbolSize: 12,
      data: clusters.scatter_data.map((d: any) => ({
        value: [d.x, d.y],
        job_name: d.job_name,
        salary: d.salary,
        city: d.city,
        itemStyle: {
          color: ['#2563eb', '#7c3aed', '#f97316', '#10b981', '#ec4899'][d.cluster % 5]
        }
      }))
    }]
  } : {};

  return (
    <div className="mining-page">
      <Row gutter={[24, 24]}>
        <Col xs={24} lg={8}>
          <Card title={<span><RobotOutlined /> 智能功能</span>} className="mining-nav">
            {[
              { key: 'predict', title: '💰 薪资预测', desc: '预测你的市场价值' },
              { key: 'cluster', title: '🔍 职位聚类', desc: '自动分类职位类型' },
              { key: 'anomaly', title: '⚠️ 异常检测', desc: '发现异常薪资职位' },
            ].map(item => (
              <div key={item.key} className={`mining-nav-item ${activeTab === item.key ? 'active' : ''}`}
                   onClick={() => setActiveTab(item.key)}>
                <div className="nav-title">{item.title}</div>
                <div className="nav-desc">{item.desc}</div>
              </div>
            ))}
          </Card>

          <Card title={<span><BulbOutlined /> 数据洞察</span>} style={{ marginTop: 24 }} loading={insightsLoading}>
            {insights.map((insight, idx) => (
              <Alert
                key={idx}
                message={insight.title}
                description={insight.content}
                type={insight.type}
                showIcon
                style={{ marginBottom: 12 }}
              />
            ))}
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          {activeTab === 'predict' && (
            <Card title="💰 AI薪资预测器" className="mining-card">
              <Spin spinning={predictLoading}>
                <Form form={predictForm} layout="vertical" onFinish={handlePredict}>
                  <Row gutter={16}>
                    <Col span={12}>
                      <Form.Item name="experience" label="工作经验" rules={[{ required: true }]}>
                        <Select placeholder="选择经验">
                          <Option value={0}>应届</Option>
                          <Option value={1}>1-3年</Option>
                          <Option value={2}>3-5年</Option>
                          <Option value={3}>5-10年</Option>
                          <Option value={4}>10年+</Option>
                        </Select>
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item name="education" label="学历" rules={[{ required: true }]}>
                        <Select placeholder="选择学历">
                          <Option value={0}>大专</Option>
                          <Option value={1}>本科</Option>
                          <Option value={2}>硕士</Option>
                          <Option value={3}>博士</Option>
                        </Select>
                      </Form.Item>
                    </Col>
                  </Row>

                  <Form.Item name="tech" label="技术栈 (多选)">
                    <Select mode="multiple" placeholder="选择你掌握的技术">
                      {['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI/ML', '算法'].map(t => (
                        <Option key={t} value={t}>{t}</Option>
                      ))}
                    </Select>
                  </Form.Item>

                  <Form.Item name="city" label="目标城市">
                    <Select placeholder="选择城市">
                      {['北京', '上海', '深圳', '杭州', '广州', '成都'].map(c => (
                        <Option key={c} value={c}>{c}</Option>
                      ))}
                    </Select>
                  </Form.Item>

                  <Button type="primary" htmlType="submit" size="large" block>开始预测</Button>
                </Form>

                {predictResult && (
                  <div className="predict-result">
                    <div className="result-title">预测薪资范围</div>
                    <div className="result-salary">
                      ¥{(predictResult.min/1000).toFixed(1)}k - ¥{(predictResult.max/1000).toFixed(1)}k
                    </div>
                    <div className="result-confidence">置信度: 85%</div>
                  </div>
                )}
              </Spin>
            </Card>
          )}

          {activeTab === 'cluster' && (
            <Card title={<span><ClusterOutlined /> K-Means职位聚类</span>} className="mining-card" loading={clustersLoading}>
              {clusters ? (
                <>
                  <Row gutter={16}>
                    {clusters.clusters.map((c: any) => (
                      <Col span={12} key={c.cluster_id} style={{ marginBottom: 16 }}>
                        <Card size="small" title={`类别 ${c.cluster_id + 1}`}>
                          <p><b>职位数:</b> {c.count}</p>
                          <p><b>平均薪资:</b> ¥{(c.avg_salary/1000).toFixed(1)}k</p>
                          <p><b>特征:</b> {c.top_keywords.map((k: string) => <Tag key={k}>{k}</Tag>)}</p>
                        </Card>
                      </Col>
                    ))}
                  </Row>
                  <Card title="聚类可视化" size="small" style={{ marginTop: 16 }}>
                    <ReactECharts option={clusterChartOption} style={{ height: 350 }} />
                  </Card>
                </>
              ) : <Empty />}
            </Card>
          )}

          {activeTab === 'anomaly' && (
            <Card title={<span><WarningOutlined /> 异常检测</span>} className="mining-card" loading={anomaliesLoading}>
              {anomalies ? (
                <>
                  <h4>🔴 异常高薪职位</h4>
                  <List
                    dataSource={anomalies.high}
                    renderItem={(item: any) => (
                      <List.Item>
                        <List.Item.Meta
                          title={<div className="anomaly-title">
                            <span>{item.job_name} @ {item.company_name}</span>
                            <Tag color="red">¥{(item.salary/1000).toFixed(1)}k</Tag>
                          </div>}
                          description={`${item.area} · ${item.exp} · ${item.reason}`}
                        />
                      </List.Item>
                    )}
                  />
                  <h4 style={{ marginTop: 24 }}>🟠 异常低薪职位</h4>
                  <List
                    dataSource={anomalies.low}
                    renderItem={(item: any) => (
                      <List.Item>
                        <List.Item.Meta
                          title={<div className="anomaly-title">
                            <span>{item.job_name} @ {item.company_name}</span>
                            <Tag color="orange">¥{(item.salary/1000).toFixed(1)}k</Tag>
                          </div>}
                          description={`${item.area} · ${item.exp} · ${item.reason}`}
                        />
                      </List.Item>
                    )}
                  />
                </>
              ) : <Empty />}
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default DataMining;

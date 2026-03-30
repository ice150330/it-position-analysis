import { useState } from 'react';
import { Card, Row, Col, Button, Select, Form, Tag, List, Alert } from 'antd';
import { RobotOutlined, BulbOutlined, WarningOutlined } from '@ant-design/icons';
import './DataMining.css';

const { Option } = Select;

const DataMining = () => {
  const [predictForm] = Form.useForm();
  const [predictResult, setPredictResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState('predict');

  // 模拟数据洞察
  const insights = [
    { title: 'Python+大数据组合薪资高', content: '同时掌握Python和大数据技术的岗位，平均薪资高出30%', type: 'success' },
    { title: '3-5年是跳槽黄金期', content: '3-5年经验跳槽平均涨幅20%，高于其他阶段', type: 'info' },
    { title: '北京上海竞争激烈', content: '一线城市虽然薪资高，但岗位竞争比是二三线的3倍', type: 'warning' },
  ];

  // 模拟异常职位
  const anomalies = [
    { job: '高级Java架构师', salary: '80k-100k', reason: '薪资远超市场平均水平', type: 'high' },
    { job: '初级Python开发', salary: '3k-5k', reason: '薪资低于市场平均水平', type: 'low' },
  ];

  const handlePredict = (values: any) => {
    // 模拟预测结果
    const baseSalary = 10000;
    const expMultiplier = [1, 1.5, 2.2, 3, 3.5][values.experience] || 1;
    const techBonus = values.tech?.length * 2000 || 0;
    const eduBonus = [0, 2000, 5000, 8000][values.education] || 0;
    
    const predicted = Math.round((baseSalary * expMultiplier + techBonus + eduBonus) / 1000) * 1000;
    
    setPredictResult({
      min: predicted * 0.8,
      max: predicted * 1.2,
      confidence: 85,
    });
  };

  return (
    <div className="mining-page">
      <Row gutter={[24, 24]}>
        <Col xs={24} lg={8}>
          <Card
            title={<span><RobotOutlined /> 智能功能</span>}
            className="mining-nav"
          >
            {[
              { key: 'predict', title: '💰 薪资预测', desc: '预测你的市场价值' },
              { key: 'cluster', title: '🔍 职位聚类', desc: '自动分类职位类型' },
              { key: 'recommend', title: '✨ 职位推荐', desc: '找到最适合你的工作' },
              { key: 'anomaly', title: '⚠️ 异常检测', desc: '发现异常薪资职位' },
            ].map(item => (
              <div
                key={item.key}
                className={`mining-nav-item ${activeTab === item.key ? 'active' : ''}`}
                onClick={() => setActiveTab(item.key)}
              >
                <div className="nav-title">{item.title}</div>
                <div className="nav-desc">{item.desc}</div>
              </div>
            ))}
          </Card>

          <Card title={<span><BulbOutlined /> 数据洞察</span>} style={{ marginTop: 24 }}>
            {insights.map((insight, idx) => (
              <Alert
                key={idx}
                message={insight.title}
                description={insight.content}
                type={insight.type as any}
                showIcon
                style={{ marginBottom: 12 }}
              />
            ))}
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          {activeTab === 'predict' && (
            <Card title="💰 AI薪资预测器" className="mining-card">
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

                <Form.Item name="tech" label="技术栈 (多选)" rules={[{ required: true }]}>
                  <Select mode="multiple" placeholder="选择你掌握的技术">
                    {['Python', 'Java', 'Go', 'Vue', 'React', '大数据', 'AI/ML'].map(t => (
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
                  <div className="result-confidence">置信度: {predictResult.confidence}%</div>
                </div>
              )}
            </Card>
          )}

          {activeTab === 'anomaly' && (
            <Card title={<span><WarningOutlined /> 异常检测</span>} className="mining-card">
              <List
                dataSource={anomalies}
                renderItem={item => (
                  <List.Item>
                    <List.Item.Meta
                      title={<div className="anomaly-title">
                        <span>{item.job}</span>
                        <Tag color={item.type === 'high' ? 'red' : 'orange'}>{item.salary}</Tag>
                      </div>}
                      description={item.reason}
                    />
                  </List.Item>
                )}
              />
            </Card>
          )}
        </Col>
      </Row>
    </div>
  );
};

export default DataMining;

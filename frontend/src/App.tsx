import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import { lightTheme } from './theme';
import { darkTheme } from './theme/dark';
import MainLayout from './components/Layout';
import Overview from './pages/Overview';
import CityAnalysis from './pages/CityAnalysis';
import ExperienceAnalysis from './pages/ExperienceAnalysis';
import TechStack from './pages/TechStack';
import DataMining from './pages/DataMining';
// v2.0 新页面
import DashboardV2 from './pages/v2/Dashboard';
import './App.css';

function App() {
  // 检测系统主题偏好
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const isV2 = window.location.pathname.startsWith('/v2');
  const theme = isV2 || prefersDark ? darkTheme : lightTheme;

  return (
    <ConfigProvider theme={theme}>
      <Router>
        <MainLayout>
          <Routes>
            {/* v1.0 路由 */}
            <Route path="/" element={<Overview />} />
            <Route path="/city" element={<CityAnalysis />} />
            <Route path="/experience" element={<ExperienceAnalysis />} />
            <Route path="/tech" element={<TechStack />} />
            <Route path="/mining" element={<DataMining />} />
            
            {/* v2.0 新路由 */}
            <Route path="/v2/dashboard" element={<DashboardV2 />} />
          </Routes>
        </MainLayout>
      </Router>
    </ConfigProvider>
  );
}

export default App;

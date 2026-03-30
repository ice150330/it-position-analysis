import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import { lightTheme } from './theme';
import MainLayout from './components/Layout';
import Overview from './pages/Overview';
import CityAnalysis from './pages/CityAnalysis';
import ExperienceAnalysis from './pages/ExperienceAnalysis';
import TechStack from './pages/TechStack';
import DataMining from './pages/DataMining';
import './App.css';

function App() {
  return (
    <ConfigProvider theme={lightTheme}>
      <Router>
        <MainLayout>
          <Routes>
            <Route path="/" element={<Overview />} />
            <Route path="/city" element={<CityAnalysis />} />
            <Route path="/experience" element={<ExperienceAnalysis />} />
            <Route path="/tech" element={<TechStack />} />
            <Route path="/mining" element={<DataMining />} />
          </Routes>
        </MainLayout>
      </Router>
    </ConfigProvider>
  );
}

export default App;

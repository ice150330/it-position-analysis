import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import Header from './components/Layout/Header';
import BottomNav from './components/Layout/BottomNav';
import ScrollProgress from './components/Layout/ScrollProgress';
import ErrorBoundary from './components/ErrorBoundary';
import Overview from './pages/Overview';
import Analytics from './pages/Analytics';
import Explore from './pages/Explore';
import Mining from './pages/Mining';
import Insights from './pages/Insights';
import Compare from './pages/Compare';
import './App.css';

function PageWrapper({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}

function AnimatedRoutes() {
  const location = useLocation();
  return (
    <ErrorBoundary>
      <AnimatePresence mode="wait">
        <Routes location={location} key={location.pathname}>
          <Route path="/" element={<PageWrapper><Overview /></PageWrapper>} />
          <Route path="/analytics" element={<PageWrapper><Analytics /></PageWrapper>} />
          <Route path="/explore" element={<PageWrapper><Explore /></PageWrapper>} />
          <Route path="/mining" element={<PageWrapper><Mining /></PageWrapper>} />
          <Route path="/insights" element={<PageWrapper><Insights /></PageWrapper>} />
          <Route path="/compare" element={<PageWrapper><Compare /></PageWrapper>} />
        </Routes>
      </AnimatePresence>
    </ErrorBoundary>
  );
}

function App() {
  return (
    <Router>
      <div className="app">
        <ScrollProgress />
        <Header />
        <div className="page-content" style={{ paddingTop: '80px' }}>
          <AnimatedRoutes />
        </div>
        <BottomNav />
      </div>
    </Router>
  );
}

export default App;

import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  IconHome, IconChart, IconCompass, IconCpu,
  IconBrain, IconMoreHorizontal, IconGitCompare
} from '../../icons';
import styles from './BottomNav.module.css';

interface NavItem {
  path: string;
  label: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  { path: '/', label: '概览', icon: <IconHome size={22} /> },
  { path: '/analytics', label: '分析', icon: <IconChart size={22} /> },
  { path: '/explore', label: '探索', icon: <IconCompass size={22} /> },
  { path: '/mining', label: '挖掘', icon: <IconCpu size={22} /> },
  { path: '/insights', label: '洞察', icon: <IconBrain size={22} /> },
];

const moreItems: NavItem[] = [
  { path: '/compare', label: '对比', icon: <IconGitCompare size={20} /> },
];

const BottomNav: React.FC = () => {
  const location = useLocation();
  const [showMore, setShowMore] = React.useState(false);

  const isMoreActive = moreItems.some(item => location.pathname === item.path);

  return (
    <>
      <nav className={styles.bottomNav}>
        <div className={styles.navContainer}>
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={`${styles.navItem} ${isActive ? styles.active : ''}`}
              >
                <motion.div
                  className={styles.iconWrapper}
                  animate={{
                    scale: isActive ? 1.15 : 1,
                    y: isActive ? -4 : 0,
                  }}
                  transition={{ type: 'spring', stiffness: 400, damping: 25 }}
                >
                  {item.icon}
                </motion.div>
                <motion.span
                  className={styles.label}
                  animate={{
                    opacity: isActive ? 1 : 0,
                    y: isActive ? 0 : 8,
                  }}
                  transition={{ duration: 0.2 }}
                >
                  {item.label}
                </motion.span>
                {isActive && (
                  <motion.div
                    className={styles.activeIndicator}
                    layoutId="activeIndicator"
                    transition={{ type: 'spring', stiffness: 400, damping: 30 }}
                  />
                )}
              </NavLink>
            );
          })}

          {/* More button */}
          <button
            className={`${styles.navItem} ${styles.moreButton} ${isMoreActive || showMore ? styles.active : ''}`}
            onClick={() => setShowMore(!showMore)}
          >
            <motion.div
              className={styles.iconWrapper}
              animate={{ scale: isMoreActive ? 1.15 : 1, y: isMoreActive ? -4 : 0 }}
              transition={{ type: 'spring', stiffness: 400, damping: 25 }}
            >
              <IconMoreHorizontal size={22} />
            </motion.div>
            <motion.span
              className={styles.label}
              animate={{ opacity: isMoreActive ? 1 : 0, y: isMoreActive ? 0 : 8 }}
              transition={{ duration: 0.2 }}
            >
              更多
            </motion.span>
          </button>
        </div>
      </nav>

      {/* More dropdown */}
      {showMore && (
        <motion.div
          className={styles.moreDropdown}
          initial={{ opacity: 0, y: 20, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 20, scale: 0.9 }}
          transition={{ duration: 0.2 }}
        >
          {moreItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={styles.moreItem}
              onClick={() => setShowMore(false)}
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </motion.div>
      )}
    </>
  );
};

export default BottomNav;

import React from 'react';
import { motion, useScroll, useSpring } from 'framer-motion';

const ScrollProgress: React.FC = () => {
  const { scrollYProgress } = useScroll();
  const scaleX = useSpring(scrollYProgress, {
    stiffness: 100,
    damping: 30,
    restDelta: 0.001,
  });

  return (
    <motion.div
      style={{
        scaleX,
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        height: '2px',
        background: 'linear-gradient(90deg, var(--color-aurora), var(--color-purple))',
        transformOrigin: '0%',
        zIndex: 9999,
        boxShadow: '0 0 10px rgba(0, 240, 255, 0.5)',
      }}
    />
  );
};

export default ScrollProgress;

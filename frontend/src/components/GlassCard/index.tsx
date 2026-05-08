import React, { useRef } from 'react';
import { motion } from 'framer-motion';
import { useRelativeMousePosition } from '../../hooks/useMousePosition';
import styles from './GlassCard.module.css';

interface GlassCardProps {
  children: React.ReactNode;
  className?: string;
  glowColor?: 'aurora' | 'purple' | 'pink' | 'orange' | 'green' | 'none';
  tilt?: boolean;
  pulse?: boolean;
  onClick?: () => void;
  style?: React.CSSProperties;
}

const GlassCard: React.FC<GlassCardProps> = ({
  children,
  className = '',
  glowColor = 'none',
  tilt = true,
  pulse = false,
  onClick,
  style,
}) => {
  const cardRef = useRef<HTMLDivElement>(null);
  const { position, isHovering } = useRelativeMousePosition(cardRef);

  const rotateX = tilt && isHovering ? (position.y - 0.5) * -8 : 0;
  const rotateY = tilt && isHovering ? (position.x - 0.5) * 8 : 0;

  const glowClass = glowColor !== 'none' ? styles[`glow-${glowColor}`] : '';
  const pulseClass = pulse ? styles.pulse : '';

  return (
    <motion.div
      ref={cardRef}
      className={`${styles.glassCard} ${glowClass} ${pulseClass} ${className}`}
      style={{
        transform: `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg)`,
        ...style,
      }}
      whileHover={{
        scale: 1.02,
        transition: { duration: 0.3 },
      }}
      whileTap={onClick ? { scale: 0.98 } : undefined}
      onClick={onClick}
    >
      {/* Highlight overlay */}
      <div
        className={styles.highlight}
        style={{
          opacity: isHovering ? 0.15 : 0,
          background: `radial-gradient(circle at ${position.x * 100}% ${position.y * 100}%, rgba(255,255,255,0.3) 0%, transparent 60%)`,
        }}
      />
      {/* Corner accent */}
      <div className={styles.cornerAccent} />
      {children}
    </motion.div>
  );
};

export default GlassCard;

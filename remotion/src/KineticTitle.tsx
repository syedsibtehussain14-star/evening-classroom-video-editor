import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export interface KineticTitleProps {
  title: string;
  subtitle: string;
  accentColor: string;
}

export const KineticTitle: React.FC<KineticTitleProps> = ({
  title,
  subtitle,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = title.split(' ');

  const subProgress = spring({
    frame: Math.max(0, frame - 12),
    fps,
    config: { damping: 14, stiffness: 120 },
  });

  const barWidth = interpolate(frame, [0, 20], [0, 320], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)',
        justifyContent: 'center',
        alignItems: 'center',
        fontFamily: 'system-ui, -apple-system, Segoe UI, sans-serif',
        color: '#f8fafc',
        padding: 80,
      }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '14px 20px',
          maxWidth: 1000,
        }}
      >
        {words.map((word, idx) => {
          const wordSpring = spring({
            frame: Math.max(0, frame - idx * 3),
            fps,
            config: { damping: 12, stiffness: 160 },
          });
          const translateY = interpolate(wordSpring, [0, 1], [40, 0]);
          const opacity = interpolate(wordSpring, [0, 1], [0, 1]);

          return (
            <span
              key={`${word}-${idx}`}
              style={{
                fontSize: 64,
                fontWeight: 800,
                letterSpacing: -1,
                transform: `translateY(${translateY}px)`,
                opacity,
                color: idx === words.length - 1 ? accentColor : '#f8fafc',
              }}
            >
              {word}
            </span>
          );
        })}
      </div>

      <div
        style={{
          height: 5,
          width: barWidth,
          backgroundColor: accentColor,
          borderRadius: 999,
          marginTop: 24,
          marginBottom: 20,
        }}
      />

      <div
        style={{
          fontSize: 28,
          fontWeight: 500,
          color: '#cbd5e1',
          opacity: subProgress,
          transform: `translateY(${interpolate(subProgress, [0, 1], [16, 0])}px)`,
        }}
      >
        {subtitle}
      </div>
    </AbsoluteFill>
  );
};

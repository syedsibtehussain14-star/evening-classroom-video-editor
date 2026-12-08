import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export type OverlayVariant =
  | 'opening'
  | 'lower-third'
  | 'concept'
  | 'split'
  | 'pills';

export interface OverlayCardProps {
  variant: OverlayVariant;
  tag: string;
  title: string;
  subtitle?: string;
  accentColor?: string;
  leftTitle?: string;
  leftSubtitle?: string;
  rightTitle?: string;
  rightSubtitle?: string;
  pills?: string[];
  position?: 'bottom-left' | 'bottom-center' | 'top-left' | 'top-right';
}

const COLORS = {
  navy: '#16324F',
  surface: 'rgba(15, 23, 42, 0.92)',
  ink: '#F8FAFC',
  slate: '#CBD5E1',
  coral: '#E6483C',
  cyan: '#38BDF8',
  amber: '#FACC15',
  lime: '#A3E635',
};

const FONT_STACK =
  "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif";

export const OverlayCard: React.FC<OverlayCardProps> = ({
  variant,
  tag,
  title,
  subtitle = '',
  accentColor = COLORS.cyan,
  leftTitle = '',
  leftSubtitle = '',
  rightTitle = '',
  rightSubtitle = '',
  pills = [],
  position = 'bottom-left',
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 170 },
  });

  const exitStart = Math.max(20, durationInFrames - 12);
  const exitOpacity = interpolate(
    frame,
    [exitStart, durationInFrames - 1],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const exitY = interpolate(
    frame,
    [exitStart, durationInFrames - 1],
    [0, 18],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const opacity = Math.min(enter, exitOpacity);
  const translateY = interpolate(enter, [0, 1], [28, 0]) + exitY;

  const posStyle: React.CSSProperties =
    position === 'bottom-center'
      ? { left: '50%', bottom: 48, transform: `translate(-50%, ${translateY}px)` }
      : position === 'top-left'
      ? { left: 56, top: 48, transform: `translateY(${translateY}px)` }
      : position === 'top-right'
      ? { right: 56, top: 48, transform: `translateY(${translateY}px)` }
      : { left: 56, bottom: 48, transform: `translateY(${translateY}px)` };

  if (variant === 'opening') {
    return (
      <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT_STACK }}>
        <div
          style={{
            position: 'absolute',
            left: '50%',
            bottom: 54,
            transform: `translate(-50%, ${translateY}px)`,
            opacity,
            width: 1120,
            background: 'linear-gradient(135deg, rgba(22,50,79,0.95) 0%, rgba(15,23,42,0.96) 100%)',
            border: `2px solid ${COLORS.cyan}`,
            borderRadius: 20,
            padding: '26px 36px',
            boxShadow: '0 24px 64px rgba(0, 0, 0, 0.6)',
          }}
        >
          <div
            style={{
              display: 'inline-block',
              backgroundColor: COLORS.coral,
              color: COLORS.ink,
              fontSize: 16,
              fontWeight: 800,
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              padding: '6px 14px',
              borderRadius: 8,
              marginBottom: 12,
            }}
          >
            {tag}
          </div>
          <div
            style={{
              color: COLORS.ink,
              fontSize: 44,
              fontWeight: 900,
              letterSpacing: '-0.02em',
              lineHeight: 1.12,
            }}
          >
            {title}
          </div>
          {subtitle && (
            <div
              style={{
                color: COLORS.cyan,
                fontSize: 22,
                fontWeight: 700,
                letterSpacing: '0.06em',
                textTransform: 'uppercase',
                marginTop: 10,
              }}
            >
              {subtitle}
            </div>
          )}
        </div>
      </AbsoluteFill>
    );
  }

  if (variant === 'split') {
    return (
      <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT_STACK }}>
        <div
          style={{
            position: 'absolute',
            left: '50%',
            bottom: 44,
            transform: `translate(-50%, ${translateY}px)`,
            opacity,
            width: 1140,
            background: COLORS.surface,
            border: `2px solid ${accentColor}`,
            borderRadius: 18,
            padding: '18px 26px',
            boxShadow: '0 20px 56px rgba(0, 0, 0, 0.58)',
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginBottom: 12,
            }}
          >
            <span
              style={{
                backgroundColor: COLORS.coral,
                color: COLORS.ink,
                fontSize: 13,
                fontWeight: 800,
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                padding: '4px 12px',
                borderRadius: 999,
              }}
            >
              {tag}
            </span>
            <span style={{ color: COLORS.slate, fontSize: 15, fontWeight: 600 }}>
              {title}
            </span>
          </div>

          <div
            style={{
              display: 'grid',
              gridTemplateColumns: '1fr auto 1fr',
              alignItems: 'center',
              gap: 18,
            }}
          >
            <div
              style={{
                background: 'rgba(22, 50, 79, 0.72)',
                borderLeft: `4px solid ${COLORS.cyan}`,
                borderRadius: 12,
                padding: '14px 18px',
              }}
            >
              <div style={{ color: COLORS.ink, fontSize: 26, fontWeight: 800 }}>
                {leftTitle}
              </div>
              {leftSubtitle && (
                <div style={{ color: COLORS.slate, fontSize: 17, marginTop: 4 }}>
                  {leftSubtitle}
                </div>
              )}
            </div>

            <div
              style={{
                background: COLORS.coral,
                color: COLORS.ink,
                fontSize: 18,
                fontWeight: 900,
                padding: '10px 14px',
                borderRadius: 999,
              }}
            >
              VS
            </div>

            <div
              style={{
                background: 'rgba(22, 50, 79, 0.72)',
                borderLeft: `4px solid ${COLORS.amber}`,
                borderRadius: 12,
                padding: '14px 18px',
              }}
            >
              <div style={{ color: COLORS.ink, fontSize: 26, fontWeight: 800 }}>
                {rightTitle}
              </div>
              {rightSubtitle && (
                <div style={{ color: COLORS.slate, fontSize: 17, marginTop: 4 }}>
                  {rightSubtitle}
                </div>
              )}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  if (variant === 'pills') {
    return (
      <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT_STACK }}>
        <div
          style={{
            position: 'absolute',
            ...posStyle,
            opacity,
            maxWidth: 640,
            background: COLORS.surface,
            border: `2px solid ${accentColor}`,
            borderRadius: 16,
            padding: '18px 22px',
            boxShadow: '0 18px 48px rgba(0, 0, 0, 0.55)',
          }}
        >
          <div
            style={{
              display: 'inline-block',
              backgroundColor: COLORS.coral,
              color: COLORS.ink,
              fontSize: 13,
              fontWeight: 800,
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              padding: '4px 10px',
              borderRadius: 6,
              marginBottom: 8,
            }}
          >
            {tag}
          </div>
          <div
            style={{
              color: COLORS.ink,
              fontSize: 28,
              fontWeight: 800,
              marginBottom: 12,
            }}
          >
            {title}
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
            {pills.map((p, idx) => {
              const pSpring = spring({
                frame: Math.max(0, frame - idx * 6),
                fps,
                config: { damping: 12, stiffness: 200 },
              });
              return (
                <span
                  key={p}
                  style={{
                    background: 'rgba(56, 189, 248, 0.16)',
                    border: `1px solid ${accentColor}`,
                    color: COLORS.ink,
                    fontSize: 18,
                    fontWeight: 700,
                    padding: '7px 14px',
                    borderRadius: 10,
                    transform: `scale(${interpolate(pSpring, [0, 1], [0.8, 1])})`,
                    opacity: pSpring,
                  }}
                >
                  {p}
                </span>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  if (variant === 'lower-third') {
    return (
      <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT_STACK }}>
        <div
          style={{
            position: 'absolute',
            ...posStyle,
            opacity,
            maxWidth: 660,
            background: 'rgba(15, 23, 42, 0.90)',
            borderLeft: `6px solid ${accentColor}`,
            borderRadius: 14,
            padding: '16px 24px',
            boxShadow: '0 18px 46px rgba(0, 0, 0, 0.5)',
          }}
        >
          <div
            style={{
              color: accentColor,
              fontSize: 14,
              fontWeight: 800,
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              marginBottom: 4,
            }}
          >
            {tag}
          </div>
          <div
            style={{
              color: COLORS.ink,
              fontSize: 30,
              fontWeight: 800,
              lineHeight: 1.18,
            }}
          >
            {title}
          </div>
          {subtitle && (
            <div style={{ color: COLORS.slate, fontSize: 18, marginTop: 4 }}>
              {subtitle}
            </div>
          )}
        </div>
      </AbsoluteFill>
    );
  }

  // Default: 'concept'
  return (
    <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT_STACK }}>
      <div
        style={{
          position: 'absolute',
          ...posStyle,
          opacity,
          maxWidth: 680,
          background: COLORS.surface,
          border: `2px solid ${accentColor}`,
          borderRadius: 18,
          padding: '20px 26px',
          boxShadow: '0 22px 54px rgba(0, 0, 0, 0.58)',
        }}
      >
        <div
          style={{
            display: 'inline-block',
            backgroundColor: COLORS.coral,
            color: COLORS.ink,
            fontSize: 13,
            fontWeight: 800,
            letterSpacing: '0.09em',
            textTransform: 'uppercase',
            padding: '5px 12px',
            borderRadius: 999,
            marginBottom: 10,
          }}
        >
          {tag}
        </div>
        <div
          style={{
            color: COLORS.ink,
            fontSize: 34,
            fontWeight: 900,
            letterSpacing: '-0.02em',
            lineHeight: 1.15,
          }}
        >
          {title}
        </div>
        {subtitle && (
          <div
            style={{
              color: COLORS.slate,
              fontSize: 20,
              lineHeight: 1.4,
              marginTop: 8,
            }}
          >
            {subtitle}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

export const DiagonalWipe: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // 4 parallel 45-degree stripes sweeping left-to-right across 1920x1080
  const progress = interpolate(frame, [0, durationInFrames - 1], [-0.45, 1.45], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const stripes = [
    { color: COLORS.ink, width: 280, offset: 0 },
    { color: COLORS.coral, width: 320, offset: 220 },
    { color: COLORS.cyan, width: 280, offset: 480 },
    { color: COLORS.lime, width: 200, offset: 700 },
  ];

  const baseX = progress * 2400 - 400;

  return (
    <AbsoluteFill style={{ background: 'transparent', overflow: 'hidden' }}>
      {stripes.map((s, idx) => (
        <div
          key={idx}
          style={{
            position: 'absolute',
            top: -500,
            left: baseX + s.offset,
            width: s.width,
            height: 2200,
            backgroundColor: s.color,
            transform: 'rotate(28deg)',
            boxShadow: '0 0 32px rgba(0,0,0,0.35)',
          }}
        />
      ))}
    </AbsoluteFill>
  );
};

export const EndCard: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardSpring = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 140 },
  });

  const recapItems = [
    'High Culture vs Popular Culture',
    'Mainstream, Subcultures & Power',
    'Ethnocentrism vs Multiculturalism',
    'Functionalism, Conflict & Cultural Change',
  ];

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0F172A 0%, #16324F 60%, #0B1120 100%)',
        justifyContent: 'center',
        alignItems: 'center',
        fontFamily: FONT_STACK,
        padding: 80,
      }}
    >
      <div
        style={{
          width: 1180,
          background: 'rgba(15, 23, 42, 0.88)',
          border: `2px solid ${COLORS.cyan}`,
          borderRadius: 28,
          padding: '52px 64px',
          textAlign: 'center',
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])})`,
          opacity: cardSpring,
          boxShadow: '0 30px 90px rgba(0,0,0,0.6)',
        }}
      >
        <div
          style={{
            display: 'inline-block',
            backgroundColor: COLORS.coral,
            color: COLORS.ink,
            fontSize: 18,
            fontWeight: 800,
            letterSpacing: '0.12em',
            textTransform: 'uppercase',
            padding: '8px 20px',
            borderRadius: 999,
            marginBottom: 22,
          }}
        >
          Crash Course Sociology · Urdu
        </div>

        <h1
          style={{
            color: COLORS.ink,
            fontSize: 54,
            fontWeight: 900,
            letterSpacing: '-0.02em',
            marginBottom: 28,
          }}
        >
          Cultures, Subcultures &amp; Countercultures
        </h1>

        <div
          style={{
            display: 'grid',
            gridTemplateColumns: '1fr 1fr',
            gap: 14,
            marginBottom: 34,
          }}
        >
          {recapItems.map((item, i) => {
            const p = spring({
              frame: Math.max(0, frame - 8 - i * 5),
              fps,
              config: { damping: 14, stiffness: 160 },
            });
            return (
              <div
                key={item}
                style={{
                  background: 'rgba(22, 50, 79, 0.7)',
                  border: '1px solid rgba(56, 189, 248, 0.35)',
                  borderRadius: 12,
                  padding: '14px 20px',
                  color: COLORS.slate,
                  fontSize: 22,
                  fontWeight: 600,
                  opacity: p,
                  transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)`,
                }}
              >
                ✓ {item}
              </div>
            );
          })}
        </div>

        <div
          style={{
            display: 'inline-block',
            background: COLORS.amber,
            color: '#0F172A',
            fontSize: 26,
            fontWeight: 900,
            letterSpacing: '0.06em',
            textTransform: 'uppercase',
            padding: '16px 40px',
            borderRadius: 999,
            boxShadow: '0 10px 30px rgba(250, 204, 21, 0.35)',
          }}
        >
          Subscribe For More Episodes
        </div>
      </div>
    </AbsoluteFill>
  );
};

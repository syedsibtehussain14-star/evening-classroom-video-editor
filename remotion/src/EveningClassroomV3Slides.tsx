import React from 'react';
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

export type BrandThemeName =
  | 'crimson'
  | 'electric'
  | 'teal'
  | 'orange'
  | 'charcoal'
  | 'indigo';

const THEMES: Record<
  BrandThemeName,
  { radialInner: string; radialOuter: string; highlight: string; pillBg: string; pillText: string }
> = {
  crimson: {
    radialInner: '#F02D3A',
    radialOuter: '#990F18',
    highlight: '#FFD000',
    pillBg: 'rgba(0, 0, 0, 0.28)',
    pillText: '#FFD000',
  },
  electric: {
    radialInner: '#00A8E8',
    radialOuter: '#064E78',
    highlight: '#FACC15',
    pillBg: 'rgba(15, 23, 42, 0.34)',
    pillText: '#FACC15',
  },
  teal: {
    radialInner: '#1AD19B',
    radialOuter: '#0B5E4E',
    highlight: '#FEF08A',
    pillBg: 'rgba(6, 40, 35, 0.34)',
    pillText: '#FEF08A',
  },
  orange: {
    radialInner: '#FF6B00',
    radialOuter: '#9A3412',
    highlight: '#FEF08A',
    pillBg: 'rgba(20, 20, 20, 0.30)',
    pillText: '#FEF08A',
  },
  charcoal: {
    radialInner: '#334155',
    radialOuter: '#0F172A',
    highlight: '#FF6B00',
    pillBg: 'rgba(255, 107, 0, 0.18)',
    pillText: '#A3E635',
  },
  indigo: {
    radialInner: '#4F46E5',
    radialOuter: '#1E1B4B',
    highlight: '#A3E635',
    pillBg: 'rgba(15, 23, 42, 0.36)',
    pillText: '#FACC15',
  },
};

const FONT = "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif";

export interface KineticPart {
  text: string;
  accent?: boolean;
}

export interface KineticDefinitionProps {
  eyebrow: string;
  lines: KineticPart[][];
  theme: BrandThemeName;
  subnote?: string;
}

export const KineticDefinitionSlide: React.FC<KineticDefinitionProps> = ({
  eyebrow,
  lines,
  theme,
  subnote = '',
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = THEMES[theme];

  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 160 },
  });

  const exitStart = Math.max(18, durationInFrames - 8);
  const exitAlpha = interpolate(
    frame,
    [exitStart, durationInFrames - 1],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const scale = interpolate(enter, [0, 1], [0.95, 1.0]);
  const glowScale = interpolate(frame, [0, durationInFrames], [0.96, 1.08]);

  const totalChars = lines.flat().reduce((acc, p) => acc + p.text.length, 0);
  const baseSize = totalChars > 82 ? 52 : totalChars > 62 ? 58 : 66;

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 48%, ${t.radialInner} 0%, ${t.radialOuter} 100%)`,
        fontFamily: FONT,
        justifyContent: 'center',
        alignItems: 'center',
        overflow: 'hidden',
      }}
    >
      {/* Subtle geometric radial depth halo */}
      <div
        style={{
          position: 'absolute',
          width: 1200,
          height: 1200,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(255,255,255,0.09) 0%, rgba(255,255,255,0) 68%)',
          transform: `scale(${glowScale})`,
          pointerEvents: 'none',
        }}
      />

      <div
        style={{
          opacity: Math.min(enter, exitAlpha),
          transform: `scale(${scale})`,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          padding: '0 140px',
          maxWidth: 1760,
        }}
      >
        <div
          style={{
            backgroundColor: t.pillBg,
            color: t.pillText,
            fontSize: 20,
            fontWeight: 800,
            letterSpacing: '0.16em',
            textTransform: 'uppercase',
            padding: '8px 24px',
            borderRadius: 999,
            marginBottom: 34,
            border: '1px solid rgba(255,255,255,0.18)',
          }}
        >
          {eyebrow}
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {lines.map((lineParts, li) => {
            const lineSpring = spring({
              frame: Math.max(0, frame - li * 4),
              fps,
              config: { damping: 15, stiffness: 155 },
            });
            const yShift = interpolate(lineSpring, [0, 1], [24, 0]);
            return (
              <div
                key={li}
                style={{
                  opacity: lineSpring,
                  transform: `translateY(${yShift}px)`,
                  fontSize: baseSize,
                  fontWeight: 900,
                  lineHeight: 1.18,
                  letterSpacing: '0.02em',
                  textTransform: 'uppercase',
                  textShadow: '0 6px 22px rgba(0, 0, 0, 0.42)',
                }}
              >
                {lineParts.map((part, pi) => (
                  <span
                    key={pi}
                    style={{
                      color: part.accent ? t.highlight : '#FFFFFF',
                    }}
                  >
                    {part.text}
                  </span>
                ))}
              </div>
            );
          })}
        </div>

        {subnote ? (
          <div
            style={{
              marginTop: 34,
              fontSize: 26,
              fontWeight: 600,
              color: 'rgba(255,255,255,0.88)',
              letterSpacing: '0.02em',
              textShadow: '0 3px 12px rgba(0,0,0,0.35)',
            }}
          >
            {subnote}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

export interface LectureOverviewOpenerProps {
  title: string;
  subtitle: string;
  items: { num: string; label: string }[];
}

export const LectureOverviewOpener: React.FC<LectureOverviewOpenerProps> = ({
  title,
  subtitle,
  items,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 150 } });
  const exitAlpha = interpolate(
    frame,
    [Math.max(20, durationInFrames - 8), durationInFrames - 1],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 22% 28%, #E6483C 0%, #991B1B 52%, #1E293B 100%)',
        fontFamily: FONT,
        padding: '76px 110px',
        justifyContent: 'space-between',
        opacity: Math.min(enter, exitAlpha),
      }}
    >
      {/* Top Bar */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
          <Img
            src={staticFile('evening_classroom_logo.png')}
            style={{
              width: 64,
              height: 64,
              objectFit: 'contain',
              background: '#FFFFFF',
              borderRadius: 14,
              padding: 6,
            }}
          />
          <div>
            <div
              style={{
                fontSize: 18,
                fontWeight: 800,
                letterSpacing: '0.16em',
                color: '#FFD000',
                textTransform: 'uppercase',
              }}
            >
              EVENING CLASSROOM · SOCIOLOGY
            </div>
            <div style={{ fontSize: 44, fontWeight: 900, color: '#FFFFFF', lineHeight: 1.1 }}>
              {title}
            </div>
          </div>
        </div>
        <div
          style={{
            backgroundColor: '#FF6B00',
            color: '#FFFFFF',
            fontSize: 20,
            fontWeight: 800,
            padding: '12px 26px',
            borderRadius: 999,
            letterSpacing: '0.1em',
            textTransform: 'uppercase',
          }}
        >
          {subtitle}
        </div>
      </div>

      {/* 2x2 Lecture Outline Grid */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 28,
          marginTop: 28,
          marginBottom: 16,
        }}
      >
        {items.map((it, idx) => {
          const cardIn = spring({
            frame: Math.max(0, frame - (6 + idx * 5)),
            fps,
            config: { damping: 14, stiffness: 160 },
          });
          const cardY = interpolate(cardIn, [0, 1], [30, 0]);
          const accentPalette = ['#FFD000', '#38BDF8', '#1AD19B', '#FF6B00'][idx % 4];
          return (
            <div
              key={idx}
              style={{
                opacity: cardIn,
                transform: `translateY(${cardY}px)`,
                background: 'rgba(15, 23, 42, 0.72)',
                borderLeft: `8px solid ${accentPalette}`,
                borderRadius: 18,
                padding: '30px 34px',
                display: 'flex',
                alignItems: 'center',
                gap: 24,
                boxShadow: '0 18px 40px rgba(0,0,0,0.35)',
              }}
            >
              <div
                style={{
                  fontSize: 42,
                  fontWeight: 900,
                  color: accentPalette,
                  minWidth: 68,
                }}
              >
                {it.num}
              </div>
              <div
                style={{
                  fontSize: 32,
                  fontWeight: 800,
                  color: '#FFFFFF',
                  lineHeight: 1.25,
                }}
              >
                {it.label}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export interface RecapBullet {
  text: string;
  startSec: number;
  endSec: number;
}

export interface LectureRecapSidebarProps {
  bullets: RecapBullet[];
}

export const LectureRecapSidebar: React.FC<LectureRecapSidebarProps> = ({ bullets }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const tSec = frame / fps;

  const slideIn = spring({ frame, fps, config: { damping: 18, stiffness: 140 } });
  const slideOutStart = Math.max(20, durationInFrames - 12);
  const slideOut = interpolate(
    frame,
    [slideOutStart, durationInFrames - 1],
    [0, 1],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const tx = interpolate(slideIn, [0, 1], [820, 0]) + slideOut * 820;

  return (
    <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT }}>
      <div
        style={{
          position: 'absolute',
          right: 0,
          top: 0,
          bottom: 0,
          width: 790,
          transform: `translateX(${tx}px)`,
          background:
            'linear-gradient(165deg, rgba(230,72,60,0.95) 0%, rgba(194,45,35,0.96) 55%, rgba(127,29,29,0.98) 100%)',
          boxShadow: '-16px 0 48px rgba(0, 0, 0, 0.5)',
          borderLeft: '5px solid #FFD000',
          padding: '54px 56px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        {/* Top Channel Lockup matching Reference 2 */}
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 14,
              background: '#FFFFFF',
              padding: '10px 22px',
              borderRadius: 16,
              boxShadow: '0 8px 24px rgba(0,0,0,0.25)',
            }}
          >
            <Img
              src={staticFile('evening_classroom_logo.png')}
              style={{ width: 46, height: 46, objectFit: 'contain' }}
            />
            <span
              style={{
                fontSize: 22,
                fontWeight: 900,
                color: '#1E293B',
                letterSpacing: '0.06em',
              }}
            >
              EVENING CLASSROOM
            </span>
          </div>

          <div
            style={{
              marginTop: 14,
              fontSize: 40,
              fontWeight: 900,
              color: '#38BDF8',
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              textShadow: '0 4px 12px rgba(0,0,0,0.35)',
            }}
          >
            YOU LEARNED ABOUT
          </div>
        </div>

        {/* Stacked Condensed Lecture Outline Bullets */}
        <div
          style={{
            width: '100%',
            display: 'flex',
            flexDirection: 'column',
            gap: 26,
            alignItems: 'center',
            textAlign: 'center',
            marginBottom: 24,
          }}
        >
          {bullets.map((b, idx) => {
            const isActive = tSec >= b.startSec && tSec <= b.endSec;
            const isSpoken = tSec >= b.startSec;
            return (
              <div
                key={idx}
                style={{
                  fontSize: 32,
                  fontWeight: 800,
                  lineHeight: 1.24,
                  textTransform: 'uppercase',
                  letterSpacing: '0.02em',
                  color: isActive ? '#FFD000' : isSpoken ? '#FFFFFF' : 'rgba(255,255,255,0.72)',
                  transform: isActive ? 'scale(1.06)' : 'scale(1.0)',
                  padding: '8px 18px',
                  borderRadius: 12,
                  backgroundColor: isActive ? 'rgba(0,0,0,0.26)' : 'transparent',
                  textShadow: '0 3px 10px rgba(0,0,0,0.35)',
                }}
              >
                {b.text}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

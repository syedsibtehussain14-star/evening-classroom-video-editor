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

const FONT = "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif";

const C = {
  orange: '#FF6B00',
  charcoal: '#2B2D2F',
  blue: '#00A8E8',
  coral: '#E6483C',
  mint: '#1AD19B',
  amber: '#FACC15',
  lime: '#A3E635',
  purple: '#7C3AED',
  pink: '#EC4899',
  white: '#F8FAFC',
};

const SpeechBubble: React.FC<{
  text: string;
  bg: string;
  textColor?: string;
  left: number;
  top: number;
  startFrame: number;
  maxWidth?: number;
}> = ({ text, bg, textColor = '#FFFFFF', left, top, startFrame, maxWidth = 370 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({
    frame: Math.max(0, frame - startFrame),
    fps,
    config: { damping: 11, stiffness: 210 },
  });
  if (frame < startFrame) return null;

  return (
    <div
      style={{
        position: 'absolute',
        left,
        top,
        maxWidth,
        background: bg,
        color: textColor,
        padding: '14px 22px',
        borderRadius: 24,
        fontSize: 22,
        fontWeight: 800,
        lineHeight: 1.25,
        boxShadow: '0 10px 26px rgba(0,0,0,0.22)',
        transform: `scale(${interpolate(p, [0, 1], [0.25, 1])})`,
        transformOrigin: 'bottom left',
        opacity: p,
      }}
    >
      {text}
      <div
        style={{
          position: 'absolute',
          bottom: -10,
          left: 26,
          width: 0,
          height: 0,
          borderLeft: '10px solid transparent',
          borderRight: '10px solid transparent',
          borderTop: `12px solid ${bg}`,
        }}
      />
    </div>
  );
};

// Pure SVG flat-vector South Asian Metro Commuter avatar
const MetroPerson: React.FC<{
  x: number;
  y: number;
  skin: string;
  shirt: string;
  hair: string;
  accessory?: 'turban' | 'dupatta' | 'cap' | 'glasses' | 'none';
  accColor?: string;
  bobPhase: number;
}> = ({ x, y, skin, shirt, hair, accessory = 'none', accColor = '#FF6B00', bobPhase }) => {
  const frame = useCurrentFrame();
  const bobY = Math.sin(frame * 0.22 + bobPhase) * 4;

  return (
    <g transform={`translate(${x}, ${y + bobY}) scale(1.42)`}>
      {/* Torso / Kurta */}
      <path d="M-46,72 Q-46,24 0,24 Q46,24 46,72 L52,250 L-52,250 Z" fill={shirt} />
      {/* Collar detail */}
      <rect x="-8" y="24" width="16" height="44" rx="4" fill="rgba(255,255,255,0.25)" />
      {/* Dupatta drape if applicable */}
      {accessory === 'dupatta' && (
        <path d="M-44,32 Q0,110 46,48 L52,180 Q0,145 -48,175 Z" fill={accColor} opacity="0.9" />
      )}
      {/* Neck */}
      <rect x="-12" y="4" width="24" height="26" rx="8" fill={skin} />
      {/* Head */}
      <circle cx="0" cy="-28" r="38" fill={skin} />
      {/* Hair / Turban / Cap */}
      {accessory === 'turban' ? (
        <path d="M-42,-34 Q-42,-82 0,-84 Q42,-82 42,-34 Q20,-48 0,-42 Q-20,-48 -42,-34 Z" fill={accColor} />
      ) : accessory === 'cap' ? (
        <>
          <path d="M-38,-36 Q0,-76 38,-36 Z" fill={accColor} />
          <rect x="-36" y="-44" width="72" height="10" rx="4" fill="#FACC15" />
        </>
      ) : (
        <path d="M-39,-28 Q-38,-72 0,-72 Q38,-72 39,-28 Q18,-48 0,-48 Q-18,-48 -39,-28 Z" fill={hair} />
      )}
      {/* Eyes & Smile */}
      <circle cx="-13" cy="-26" r="4.2" fill="#1E293B" />
      <circle cx="13" cy="-26" r="4.2" fill="#1E293B" />
      <path d="M-10,-12 Q0,-4 10,-12" stroke="#1E293B" strokeWidth="3.5" fill="none" strokeLinecap="round" />
      {accessory === 'glasses' && (
        <g stroke="#1E293B" strokeWidth="3" fill="none">
          <circle cx="-13" cy="-26" r="10" />
          <circle cx="13" cy="-26" r="10" />
          <line x1="-3" y1="-26" x2="3" y2="-26" />
        </g>
      )}
    </g>
  );
};

export const EveningClassroomCulturalIntro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Scene timings (255 frames = 8.5s @ 30fps)
  const S1_END = 70;
  const S2_END = 135;
  const S3_END = 195;
  const TOTAL = 255;

  // Scene 1 animations
  const s1Zoom = interpolate(frame, [0, S1_END], [1.0, 1.07], { extrapolateRight: 'clamp' });
  const s1CardP = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 12, stiffness: 155 } });
  const s1ExitY = interpolate(frame, [S1_END - 10, S1_END], [0, -1080], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Scene 2 animations
  const s2Local = frame - S1_END;
  const teacherEnter = spring({
    frame: Math.max(0, s2Local - 2),
    fps,
    config: { damping: 13, stiffness: 150 },
  });
  const s2ExitX = interpolate(frame, [S2_END - 8, S2_END], [0, -1920], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Scene 3 animations (whip-pan from right)
  const s3Local = frame - S2_END;
  const s3EnterX = interpolate(frame, [S2_END - 8, S2_END], [1920, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const s3Blur = frame >= S2_END - 8 && frame <= S2_END ? 12 : 0;

  // Scene 4 animations (Lecture stage)
  const s4Local = frame - S3_END;
  const stageEnter = spring({
    frame: Math.max(0, s4Local),
    fps,
    config: { damping: 14, stiffness: 140 },
  });
  const screenPop = spring({
    frame: Math.max(0, s4Local - 6),
    fps,
    config: { damping: 13, stiffness: 165 },
  });

  // Final diagonal multi-stripe wipe (242..255)
  const wipeProg = interpolate(frame, [TOTAL - 14, TOTAL - 1], [-0.4, 1.45], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#0F172A', fontFamily: FONT, overflow: 'hidden' }}>
      {/* SCENE 1: Diverse India & Pakistan Vector Crowd + Evening Classroom Card */}
      {frame < S1_END && (
        <AbsoluteFill style={{ transform: `translateY(${s1ExitY}px)` }}>
          <Img
            src={staticFile('vec_bg_crowd.jpg')}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${s1Zoom})`,
            }}
          />
          <AbsoluteFill
            style={{
              justifyContent: 'center',
              alignItems: 'center',
              background: 'rgba(15, 23, 42, 0.14)',
            }}
          >
            <div
              style={{
                background: 'rgba(255, 255, 255, 0.96)',
                borderRadius: 34,
                padding: '38px 66px',
                border: `6px solid ${C.orange}`,
                boxShadow: '0 28px 80px rgba(0,0,0,0.48)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                transform: `scale(${interpolate(s1CardP, [0, 1], [0.55, 1])})`,
                opacity: s1CardP,
              }}
            >
              <Img
                src={staticFile('evening_classroom_logo.png')}
                style={{ width: 185, height: 185, objectFit: 'contain', marginBottom: 10 }}
              />
              <div
                style={{
                  background: C.coral,
                  color: C.white,
                  fontSize: 20,
                  fontWeight: 900,
                  letterSpacing: '0.16em',
                  padding: '7px 24px',
                  borderRadius: 999,
                  marginBottom: 14,
                }}
              >
                SOCIOLOGY · INDIA &amp; PAKISTAN
              </div>
              <div
                style={{
                  background: C.blue,
                  color: C.white,
                  fontSize: 52,
                  fontWeight: 900,
                  letterSpacing: '-0.02em',
                  padding: '12px 42px',
                  borderRadius: 18,
                  boxShadow: '0 10px 24px rgba(0, 168, 232, 0.3)',
                }}
              >
                EVENING CLASSROOM
              </div>
            </div>
          </AbsoluteFill>
        </AbsoluteFill>
      )}

      {/* SCENE 2: South Asian Classroom + Reference Teacher + Popping Questions */}
      {frame >= S1_END - 10 && frame < S2_END + 2 && (
        <AbsoluteFill
          style={{
            transform: `translateX(${s2ExitX}px)`,
            zIndex: 2,
          }}
        >
          <Img
            src={staticFile('vec_bg_classroom.jpg')}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${interpolate(Math.max(0, s2Local), [0, 65], [1.0, 1.04])})`,
            }}
          />

          {/* Chalkboard header */}
          <div
            style={{
              position: 'absolute',
              left: 170,
              top: 120,
              color: 'rgba(248, 250, 252, 0.85)',
              fontSize: 34,
              fontWeight: 900,
              letterSpacing: '0.12em',
            }}
          >
            CULTURES &amp; SOCIETY
          </div>

          {/* Pakistani Teacher Character */}
          <Img
            src={staticFile('teacher_character.png')}
            style={{
              position: 'absolute',
              right: 85,
              bottom: -24,
              height: 830,
              objectFit: 'contain',
              transform: `translateX(${interpolate(teacherEnter, [0, 1], [160, 0])}px)`,
              opacity: teacherEnter,
              filter: 'drop-shadow(0 18px 28px rgba(0,0,0,0.28))',
            }}
          />

          {/* Popping Speech Bubbles */}
          <SpeechBubble
            text="What makes our cultures unique?"
            bg={C.mint}
            textColor={C.charcoal}
            left={820}
            top={110}
            startFrame={S1_END + 6}
          />
          <SpeechBubble
            text="Cricket, Chai & Cinema!"
            bg={C.blue}
            left={220}
            top={360}
            startFrame={S1_END + 16}
          />
          <SpeechBubble
            text="From Lahore to Delhi — rich traditions!"
            bg={C.orange}
            left={560}
            top={260}
            startFrame={S1_END + 26}
          />
          <SpeechBubble
            text="Norms, symbols & shared values!"
            bg={C.amber}
            textColor={C.charcoal}
            left={680}
            top={460}
            startFrame={S1_END + 36}
          />
        </AbsoluteFill>
      )}

      {/* SCENE 3: Whip-Pan South Asian Metro / Train Coach with Commuters */}
      {frame >= S2_END - 8 && frame < S3_END && (
        <AbsoluteFill
          style={{
            transform: `translateX(${s3EnterX}px)`,
            filter: s3Blur ? `blur(${s3Blur}px)` : undefined,
            zIndex: 3,
          }}
        >
          <svg viewBox="0 0 1920 1080" width="1920" height="1080">
            {/* Train interior backdrop */}
            <rect width="1920" height="1080" fill="#E2E8F0" />
            {/* Ceiling & colorful South Asian trim */}
            <rect x="0" y="0" width="1920" height="145" fill="#F8FAFC" />
            <rect x="0" y="145" width="1920" height="22" fill={C.orange} />
            <rect x="0" y="167" width="1920" height="10" fill={C.mint} />

            {/* Passing sunset windows */}
            {[90, 560, 1030, 1490].map((wx) => (
              <g key={wx}>
                <rect x={wx} y="220" width="350" height="310" rx="28" fill="#38BDF8" stroke="#64748B" strokeWidth="10" />
                {/* Passing city/skyline silhouette moving smoothly */}
                <g transform={`translate(${-((s3Local * 18) % 240)}, 0)`}>
                  <rect x={wx + 20} y="410" width="60" height="115" fill="#0EA5E9" />
                  <rect x={wx + 110} y="370" width="80" height="155" fill="#0284C7" />
                  <circle cx={wx + 270} cy="310" r="34" fill="#FACC15" opacity="0.9" />
                </g>
              </g>
            ))}

            {/* Floor */}
            <rect x="0" y="880" width="1920" height="200" fill="#CBD5E1" />
            {/* Vertical orange poles */}
            <rect x="495" y="177" width="18" height="760" fill={C.orange} />
            <rect x="965" y="177" width="18" height="760" fill={C.orange} />
            <rect x="1425" y="177" width="18" height="760" fill={C.orange} />

            {/* Overhead grab rail & hanging handles */}
            <rect x="0" y="205" width="1920" height="12" fill="#475569" />
            {[240, 420, 700, 880, 1180, 1340, 1650].map((hx) => (
              <g key={hx}>
                <line x1={hx} y1="217" x2={hx} y2="275" stroke="#334155" strokeWidth="5" />
                <circle cx={hx} cy="290" r="18" fill="none" stroke={C.amber} strokeWidth="7" />
              </g>
            ))}

            {/* Diverse South Asian Commuters */}
            <MetroPerson x={190} y={760} skin="#D99B72" shirt="#0284C7" hair="#1E293B" accessory="cap" accColor="#E6483C" bobPhase={0} />
            <MetroPerson x={410} y={775} skin="#C68658" shirt="#EC4899" hair="#1E293B" accessory="dupatta" accColor="#FACC15" bobPhase={1.2} />
            <MetroPerson x={650} y={750} skin="#B87346" shirt="#1E293B" hair="#1E293B" accessory="turban" accColor="#FF6B00" bobPhase={2.4} />
            <MetroPerson x={890} y={770} skin="#E0AC84" shirt="#10B981" hair="#1E293B" accessory="glasses" bobPhase={0.7} />
            <MetroPerson x={1150} y={755} skin="#C68658" shirt="#7C3AED" hair="#1E293B" accessory="dupatta" accColor="#38BDF8" bobPhase={1.9} />
            <MetroPerson x={1400} y={770} skin="#D99B72" shirt="#F97316" hair="#0F172A" accessory="none" bobPhase={3.1} />
            <MetroPerson x={1660} y={755} skin="#B87346" shirt="#0F766E" hair="#E2E8F0" accessory="glasses" bobPhase={2.0} />
          </svg>

          {/* Metro Commuter Speech Bubbles */}
          <SpeechBubble
            text="Rush hour hai bhai!"
            bg={C.pink}
            left={120}
            top={360}
            startFrame={S2_END + 6}
          />
          <SpeechBubble
            text="Please, take my seat!"
            bg={C.blue}
            left={690}
            top={295}
            startFrame={S2_END + 16}
          />
          <SpeechBubble
            text="Chai & samosay after work?"
            bg={C.lime}
            textColor={C.charcoal}
            left={1170}
            top={340}
            startFrame={S2_END + 24}
          />
          <SpeechBubble
            text="Thank you kindly, ji!"
            bg={C.amber}
            textColor={C.charcoal}
            left={1430}
            top={490}
            startFrame={S2_END + 34}
          />
        </AbsoluteFill>
      )}

      {/* SCENE 4: Auditorium Stage + Host Presentation Card */}
      {frame >= S3_END && (
        <AbsoluteFill
          style={{
            background: 'radial-gradient(circle at 35% 35%, #581C87 0%, #2E1065 65%, #0F172A 100%)',
            opacity: stageEnter,
            zIndex: 4,
          }}
        >
          {/* Stage spotlight glow */}
          <div
            style={{
              position: 'absolute',
              left: 160,
              top: 40,
              width: 560,
              height: 820,
              background: 'radial-gradient(ellipse at center, rgba(250,204,21,0.18) 0%, transparent 70%)',
            }}
          />

          {/* Stage Presentation Screen */}
          <div
            style={{
              position: 'absolute',
              right: 110,
              top: 115,
              width: 1120,
              height: 670,
              background: '#FFFFFF',
              borderRadius: 24,
              border: `8px solid ${C.orange}`,
              boxShadow: '0 28px 80px rgba(0,0,0,0.55)',
              padding: '48px 56px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'space-between',
              transform: `scale(${interpolate(screenPop, [0, 1], [0.88, 1])})`,
              opacity: screenPop,
            }}
          >
            <Img
              src={staticFile('evening_classroom_logo.png')}
              style={{ width: 150, height: 150, objectFit: 'contain' }}
            />
            <div style={{ textAlign: 'center' }}>
              <div style={{ color: C.orange, fontSize: 56, fontWeight: 900, letterSpacing: '-0.02em' }}>
                EVENING CLASSROOM
              </div>
              <div style={{ color: C.charcoal, fontSize: 28, fontWeight: 800, marginTop: 8 }}>
                SOCIOLOGY · CULTURES, SUBCULTURES &amp; COUNTERCULTURES
              </div>
            </div>

            <div
              style={{
                background: C.purple,
                color: C.white,
                fontSize: 24,
                fontWeight: 800,
                padding: '10px 28px',
                borderRadius: 999,
              }}
            >
              How People Construct Culture Across India &amp; Pakistan
            </div>

            {/* Colorful cultural geometric accents */}
            <div style={{ display: 'flex', gap: 18 }}>
              {[C.orange, C.blue, C.mint, C.coral, C.amber, C.pink].map((col, idx) => (
                <div
                  key={idx}
                  style={{
                    width: 44,
                    height: 44,
                    borderRadius: idx % 2 === 0 ? '50%' : 10,
                    background: col,
                  }}
                />
              ))}
            </div>
          </div>

          {/* Pakistani Teacher Host standing left of stage */}
          <Img
            src={staticFile('teacher_character.png')}
            style={{
              position: 'absolute',
              left: 95,
              bottom: 65,
              height: 760,
              objectFit: 'contain',
              filter: 'drop-shadow(0 18px 30px rgba(0,0,0,0.45))',
            }}
          />

          {/* Audience silhouette heads in foreground */}
          <svg
            viewBox="0 0 1920 200"
            width="1920"
            height="200"
            style={{ position: 'absolute', bottom: 0, left: 0 }}
          >
            {Array.from({ length: 16 }).map((_, i) => {
              const cx = 60 + i * 124;
              const cy = 120 + (i % 3) * 18;
              return (
                <g key={i} fill="#090D16">
                  <circle cx={cx} cy={cy - 44} r={34} />
                  <path d={`M${cx - 56},200 Q${cx},80 ${cx + 56},200 Z`} />
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      )}

      {/* Final Multi-Stripe Diagonal Wipe Out */}
      {frame >= TOTAL - 14 && (
        <AbsoluteFill style={{ zIndex: 10, pointerEvents: 'none' }}>
          {[
            { color: C.white, width: 280, off: 0 },
            { color: C.orange, width: 320, off: 220 },
            { color: C.blue, width: 280, off: 480 },
            { color: C.mint, width: 240, off: 710 },
            { color: C.amber, width: 200, off: 900 },
          ].map((s, idx) => (
            <div
              key={idx}
              style={{
                position: 'absolute',
                top: -500,
                left: wipeProg * 2400 - 400 + s.off,
                width: s.width,
                height: 2200,
                backgroundColor: s.color,
                transform: 'rotate(28deg)',
                boxShadow: '0 0 28px rgba(0,0,0,0.35)',
              }}
            />
          ))}
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

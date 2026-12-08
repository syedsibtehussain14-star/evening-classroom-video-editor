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

const PALETTE = {
  orange: '#FF6B00',
  charcoal: '#2B2D2F',
  blue: '#00A8E8',
  coral: '#E6483C',
  mint: '#1AD19B',
  teal: '#2BB59B',
  amber: '#FACC15',
  lime: '#A3E635',
  indigo: '#1E1B4B',
  navy: '#0F172A',
  white: '#F8FAFC',
  slate: '#CBD5E1',
};

const FONT = "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif";

// 1. Evening Classroom Animated Intro Sequence (grid of colorful vector tiles + Logo center badge)
export const EveningClassroomIntro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const tileColors = [
    PALETTE.blue,
    PALETTE.coral,
    PALETTE.mint,
    PALETTE.amber,
    PALETTE.orange,
    PALETTE.teal,
    '#8B5CF6',
    '#EC4899',
  ];

  const tileIcons = ['🎭', '🕌', '🏏', '☕', '📚', '🎨', '🌍', '🎬', '🏛️', '🎵', '⚖️', '💬'];

  const badgeScale = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: { damping: 12, stiffness: 150 },
  });

  const titleSlide = spring({
    frame: Math.max(0, frame - 18),
    fps,
    config: { damping: 14, stiffness: 170 },
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0B132B',
        fontFamily: FONT,
        overflow: 'hidden',
      }}
    >
      {/* Animated mosaic grid inspired by Reference 2 */}
      <div
        style={{
          position: 'absolute',
          inset: -24,
          display: 'grid',
          gridTemplateColumns: 'repeat(6, 1fr)',
          gridTemplateRows: 'repeat(4, 1fr)',
          gap: 14,
          padding: 20,
        }}
      >
        {Array.from({ length: 24 }).map((_, i) => {
          const pop = spring({
            frame: Math.max(0, frame - (i % 6) * 2 - Math.floor(i / 6) * 2),
            fps,
            config: { damping: 14, stiffness: 190 },
          });
          const bg = tileColors[(i * 3 + Math.floor(i / 6)) % tileColors.length];
          const icon = tileIcons[i % tileIcons.length];
          return (
            <div
              key={i}
              style={{
                background: bg,
                borderRadius: 22,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 64,
                transform: `scale(${interpolate(pop, [0, 1], [0.4, 1])})`,
                opacity: interpolate(pop, [0, 1], [0, 0.92]),
                boxShadow: 'inset 0 -8px 0 rgba(0,0,0,0.18)',
              }}
            >
              {icon}
            </div>
          );
        })}
      </div>

      {/* Center Evening Classroom Brand Lockup */}
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div
          style={{
            background: '#FFFFFF',
            borderRadius: 34,
            padding: '44px 72px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            boxShadow: '0 32px 90px rgba(0,0,0,0.55)',
            border: `6px solid ${PALETTE.orange}`,
            transform: `scale(${interpolate(badgeScale, [0, 1], [0.65, 1])})`,
            opacity: badgeScale,
            maxWidth: 1080,
          }}
        >
          <Img
            src={staticFile('evening_classroom_logo.png')}
            style={{ width: 210, height: 210, objectFit: 'contain', marginBottom: 14 }}
          />
          <div
            style={{
              background: PALETTE.orange,
              color: PALETTE.white,
              fontSize: 22,
              fontWeight: 900,
              letterSpacing: '0.14em',
              textTransform: 'uppercase',
              padding: '8px 26px',
              borderRadius: 999,
              marginBottom: 18,
              opacity: titleSlide,
              transform: `translateY(${interpolate(titleSlide, [0, 1], [14, 0])}px)`,
            }}
          >
            SOCIOLOGY SERIES · EPISODE 02
          </div>
          <div
            style={{
              color: PALETTE.charcoal,
              fontSize: 52,
              fontWeight: 900,
              letterSpacing: '-0.025em',
              textAlign: 'center',
              lineHeight: 1.1,
              opacity: titleSlide,
            }}
          >
            CULTURES, SUBCULTURES &amp; COUNTERCULTURES
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 2. Culture A vs Culture B Animated Vector Diagram
export const VectorCultureAB: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const items = [
    { label: 'NORMS', color: PALETTE.amber, delay: 4 },
    { label: 'SYMBOLS', color: PALETTE.lime, delay: 12 },
    { label: 'LANGUAGES', color: PALETTE.orange, delay: 20 },
  ];

  const cardA = spring({ frame: Math.max(0, frame - 32), fps, config: { damping: 13, stiffness: 150 } });
  const cardB = spring({ frame: Math.max(0, frame - 42), fps, config: { damping: 13, stiffness: 150 } });

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 30% 25%, #00B4F0 0%, #0077B6 100%)`,
        fontFamily: FONT,
        padding: 90,
        justifyContent: 'space-between',
      }}
    >
      <div style={{ textAlign: 'center' }}>
        <span
          style={{
            background: PALETTE.orange,
            color: PALETTE.white,
            fontSize: 20,
            fontWeight: 900,
            letterSpacing: '0.12em',
            padding: '8px 22px',
            borderRadius: 999,
          }}
        >
          BUILDING BLOCKS OF CULTURE
        </span>
        <h1 style={{ color: PALETTE.white, fontSize: 58, fontWeight: 900, marginTop: 18 }}>
          How Small Traits Form Distinct Cultures
        </h1>
      </div>

      {/* Top row: Norms, Symbols, Languages */}
      <div style={{ display: 'flex', justifyContent: 'center', gap: 36 }}>
        {items.map((it) => {
          const p = spring({ frame: Math.max(0, frame - it.delay), fps, config: { damping: 12, stiffness: 180 } });
          return (
            <div
              key={it.label}
              style={{
                background: it.color,
                color: PALETTE.charcoal,
                fontSize: 32,
                fontWeight: 900,
                padding: '22px 44px',
                borderRadius: 22,
                boxShadow: '0 16px 38px rgba(0,0,0,0.22)',
                transform: `scale(${interpolate(p, [0, 1], [0.5, 1])}) translateY(${interpolate(p, [0, 1], [30, 0])}px)`,
                opacity: p,
              }}
            >
              {it.label}
            </div>
          );
        })}
      </div>

      {/* Bottom row: Culture A vs Culture B */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr auto 1fr', gap: 36, alignItems: 'center' }}>
        <div
          style={{
            background: 'rgba(15, 23, 42, 0.88)',
            border: `4px solid ${PALETTE.orange}`,
            borderRadius: 28,
            padding: '38px 42px',
            transform: `translateX(${interpolate(cardA, [0, 1], [-80, 0])}px)`,
            opacity: cardA,
          }}
        >
          <div style={{ color: PALETTE.orange, fontSize: 22, fontWeight: 800 }}>PATTERN SET 01</div>
          <div style={{ color: PALETTE.white, fontSize: 48, fontWeight: 900, marginTop: 6 }}>CULTURE A</div>
          <div style={{ color: PALETTE.slate, fontSize: 24, marginTop: 8 }}>Shared norms, local language &amp; background</div>
        </div>

        <div
          style={{
            background: PALETTE.white,
            color: PALETTE.charcoal,
            fontSize: 30,
            fontWeight: 900,
            padding: '18px 24px',
            borderRadius: 999,
            boxShadow: '0 12px 30px rgba(0,0,0,0.25)',
          }}
        >
          ≠
        </div>

        <div
          style={{
            background: 'rgba(15, 23, 42, 0.88)',
            border: `4px solid ${PALETTE.mint}`,
            borderRadius: 28,
            padding: '38px 42px',
            transform: `translateX(${interpolate(cardB, [0, 1], [80, 0])}px)`,
            opacity: cardB,
          }}
        >
          <div style={{ color: PALETTE.mint, fontSize: 22, fontWeight: 800 }}>PATTERN SET 02</div>
          <div style={{ color: PALETTE.white, fontSize: 48, fontWeight: 900, marginTop: 6 }}>CULTURE B</div>
          <div style={{ color: PALETTE.slate, fontSize: 24, marginTop: 8 }}>Same country, same language — different culture</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 3. High Culture vs Popular/Low Culture Animated Slide
export const VectorHighVsLowCulture: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftP = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 13, stiffness: 160 } });
  const rightP = spring({ frame: Math.max(0, frame - 18), fps, config: { damping: 13, stiffness: 160 } });
  const noteP = spring({ frame: Math.max(0, frame - 40), fps, config: { damping: 14, stiffness: 160 } });

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(125deg, ${PALETTE.coral} 0%, #B91C1C 100%)`,
        fontFamily: FONT,
        padding: 80,
        justifyContent: 'space-between',
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div
          style={{
            background: PALETTE.amber,
            color: PALETTE.charcoal,
            fontSize: 20,
            fontWeight: 900,
            padding: '8px 22px',
            borderRadius: 999,
            letterSpacing: '0.1em',
          }}
        >
          SOCIAL CLASS &amp; CULTURE
        </div>
        <div style={{ color: 'rgba(255,255,255,0.85)', fontSize: 22, fontWeight: 700 }}>
          EVENING CLASSROOM
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 40 }}>
        <div
          style={{
            background: PALETTE.white,
            borderRadius: 30,
            padding: 46,
            transform: `translateY(${interpolate(leftP, [0, 1], [60, 0])}px)`,
            opacity: leftP,
            boxShadow: '0 24px 60px rgba(0,0,0,0.28)',
          }}
        >
          <div style={{ fontSize: 64, marginBottom: 12 }}>🎟️ 🏏</div>
          <div style={{ color: PALETTE.orange, fontSize: 20, fontWeight: 900, letterSpacing: '0.08em' }}>
            POPULAR / LOW CULTURE
          </div>
          <h2 style={{ color: PALETTE.charcoal, fontSize: 44, fontWeight: 900, marginTop: 8 }}>
            Mass Appeal
          </h2>
          <p style={{ color: '#475569', fontSize: 26, lineHeight: 1.4, marginTop: 14 }}>
            Behaviors &amp; media loved by the majority: <strong>Cricket, Lux Style Awards, Maula Jatt</strong>
          </p>
        </div>

        <div
          style={{
            background: PALETTE.navy,
            border: `4px solid ${PALETTE.cyan || PALETTE.blue}`,
            borderRadius: 30,
            padding: 46,
            transform: `translateY(${interpolate(rightP, [0, 1], [60, 0])}px)`,
            opacity: rightP,
            boxShadow: '0 24px 60px rgba(0,0,0,0.35)',
          }}
        >
          <div style={{ fontSize: 64, marginBottom: 12 }}>🖼️ 🎭</div>
          <div style={{ color: PALETTE.blue, fontSize: 20, fontWeight: 900, letterSpacing: '0.08em' }}>
            HIGH CULTURE
          </div>
          <h2 style={{ color: PALETTE.white, fontSize: 44, fontWeight: 900, marginTop: 8 }}>
            Elite Taste
          </h2>
          <p style={{ color: PALETTE.slate, fontSize: 26, lineHeight: 1.4, marginTop: 14 }}>
            Patterns tied to social elites: <strong>Art Galleries, Literary Festivals, Joyland</strong>
          </p>
        </div>
      </div>

      <div
        style={{
          background: 'rgba(15, 23, 42, 0.9)',
          borderRadius: 18,
          padding: '20px 34px',
          textAlign: 'center',
          color: PALETTE.amber,
          fontSize: 28,
          fontWeight: 800,
          opacity: noteP,
          transform: `scale(${interpolate(noteP, [0, 1], [0.92, 1])})`,
        }}
      >
        “High Culture” does NOT mean “Better Culture” — both represent Pakistani society.
      </div>
    </AbsoluteFill>
  );
};

// 4. Burger Subculture Material Icons Scene (Reference 2 icon-pop style)
export const VectorSubcultureIcons: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const icons = [
    { emoji: '🏋️', title: 'Branded Gym Gear', tag: 'MATERIAL CULTURE', bg: PALETTE.orange, x: 180, y: 240, d: 6 },
    { emoji: '🥤', title: 'Iced Latte', tag: 'LIFESTYLE', bg: PALETTE.amber, x: 760, y: 190, d: 16 },
    { emoji: '📺', title: 'Netflix Subscription', tag: 'MEDIA', bg: PALETTE.coral, x: 1280, y: 260, d: 26 },
    { emoji: '🗣️', title: 'English & Western Aesthetics', tag: 'SUBCULTURE MARKER', bg: PALETTE.blue, x: 480, y: 580, d: 36 },
  ];

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, ${PALETTE.mint} 0%, #0D9488 100%)`,
        fontFamily: FONT,
      }}
    >
      <div style={{ position: 'absolute', top: 54, left: 80 }}>
        <div
          style={{
            background: PALETTE.charcoal,
            color: PALETTE.white,
            fontSize: 20,
            fontWeight: 900,
            letterSpacing: '0.1em',
            padding: '8px 20px',
            borderRadius: 999,
            display: 'inline-block',
          }}
        >
          SUBCULTURE CASE STUDY · PAKISTAN
        </div>
        <h1 style={{ color: PALETTE.white, fontSize: 54, fontWeight: 900, marginTop: 10 }}>
          Signs of Subculture Membership
        </h1>
      </div>

      {icons.map((ic) => {
        const p = spring({ frame: Math.max(0, frame - ic.d), fps, config: { damping: 11, stiffness: 180 } });
        return (
          <div
            key={ic.title}
            style={{
              position: 'absolute',
              left: ic.x,
              top: ic.y,
              background: PALETTE.white,
              borderRadius: 28,
              padding: '24px 32px',
              display: 'flex',
              alignItems: 'center',
              gap: 20,
              boxShadow: '0 24px 55px rgba(0,0,0,0.22)',
              borderBottom: `8px solid ${ic.bg}`,
              transform: `scale(${interpolate(p, [0, 1], [0.3, 1])})`,
              opacity: p,
            }}
          >
            <div
              style={{
                width: 90,
                height: 90,
                borderRadius: 22,
                background: ic.bg,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 50,
              }}
            >
              {ic.emoji}
            </div>
            <div>
              <div style={{ color: ic.bg, fontSize: 15, fontWeight: 900, letterSpacing: '0.1em' }}>
                {ic.tag}
              </div>
              <div style={{ color: PALETTE.charcoal, fontSize: 32, fontWeight: 900 }}>{ic.title}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// 5. 3D Isometric Concentric Society Grid (Inspired by Reference 2's Society Grid)
export const VectorSocietyGrid: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const r1 = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 14, stiffness: 140 } });
  const r2 = spring({ frame: Math.max(0, frame - 18), fps, config: { damping: 14, stiffness: 140 } });
  const r3 = spring({ frame: Math.max(0, frame - 30), fps, config: { damping: 14, stiffness: 140 } });

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at center, #2DD4BF 0%, ${PALETTE.teal} 45%, #115E59 100%)`,
        fontFamily: FONT,
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      {/* Top title */}
      <div style={{ position: 'absolute', top: 56, left: 80 }}>
        <div
          style={{
            background: PALETTE.amber,
            color: PALETTE.charcoal,
            fontSize: 20,
            fontWeight: 900,
            padding: '8px 20px',
            borderRadius: 10,
            display: 'inline-block',
          }}
        >
          POWER &amp; CULTURAL STRUCTURE
        </div>
        <h1 style={{ color: PALETTE.white, fontSize: 50, fontWeight: 900, marginTop: 10 }}>
          Mainstream · Subcultures · Countercultures
        </h1>
      </div>

      {/* Isometric tilted plane */}
      <div
        style={{
          width: 780,
          height: 780,
          marginTop: 120,
          transform: 'rotateX(56deg) rotateZ(-36deg)',
          transformStyle: 'preserve-3d',
          background: 'rgba(255,255,255,0.12)',
          border: '3px solid rgba(255,255,255,0.35)',
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.22) 2px, transparent 2px), linear-gradient(90deg, rgba(255,255,255,0.22) 2px, transparent 2px)',
          backgroundSize: '65px 65px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 40px 90px rgba(0,0,0,0.4)',
        }}
      >
        <div
          style={{
            width: 640,
            height: 640,
            borderRadius: '50%',
            background: 'rgba(139, 92, 246, 0.85)',
            border: '6px solid #F8FAFC',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `scale(${r3})`,
          }}
        >
          <div
            style={{
              width: 440,
              height: 440,
              borderRadius: '50%',
              background: 'rgba(230, 72, 60, 0.92)',
              border: '6px solid #F8FAFC',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transform: `scale(${r2})`,
            }}
          >
            <div
              style={{
                width: 240,
                height: 240,
                borderRadius: '50%',
                background: PALETTE.amber,
                border: '6px solid #F8FAFC',
                transform: `scale(${r1})`,
              }}
            />
          </div>
        </div>
      </div>

      {/* Legend Card */}
      <div
        style={{
          position: 'absolute',
          right: 80,
          bottom: 90,
          background: 'rgba(15, 23, 42, 0.92)',
          borderRadius: 22,
          padding: '24px 30px',
          border: `2px solid ${PALETTE.white}`,
          display: 'flex',
          flexDirection: 'column',
          gap: 14,
        }}
      >
        {[
          { c: PALETTE.amber, t: 'MAINSTREAM NORM (High Power)' },
          { c: PALETTE.coral, t: 'SUBCULTURES (Distinct Segments)' },
          { c: '#8B5CF6', t: 'COUNTERCULTURES (Active Pushback)' },
        ].map((item) => (
          <div key={item.t} style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <div style={{ width: 22, height: 22, borderRadius: '50%', background: item.c }} />
            <span style={{ color: PALETTE.white, fontSize: 22, fontWeight: 800 }}>{item.t}</span>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// 6. Full-Screen Kinetic Quote / Thesis Slide (Reference 2 red radial style)
export const VectorKineticQuote: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = [
    { text: 'CULTURE', hi: false },
    { text: 'IS', hi: false },
    { text: 'THE', hi: false },
    { text: 'FABRIC', hi: true },
    { text: 'THAT', hi: false },
    { text: 'BINDS', hi: true },
    { text: 'SOCIETY', hi: true },
    { text: 'TOGETHER.', hi: false },
  ];

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 45%, #E6483C 0%, #881337 100%)',
        fontFamily: FONT,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 130,
      }}
    >
      <div
        style={{
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '18px 26px',
          maxWidth: 1300,
        }}
      >
        {words.map((w, i) => {
          const p = spring({ frame: Math.max(0, frame - i * 4), fps, config: { damping: 12, stiffness: 170 } });
          return (
            <span
              key={w.text + i}
              style={{
                fontSize: 82,
                fontWeight: 900,
                letterSpacing: '-0.02em',
                color: w.hi ? PALETTE.amber : PALETTE.white,
                transform: `translateY(${interpolate(p, [0, 1], [40, 0])}px)`,
                opacity: p,
                textShadow: '0 8px 28px rgba(0,0,0,0.35)',
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 7. Cultural Diffusion Animated Map Cards
export const VectorDiffusionFlow: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const flows = [
    { from: 'CENTRAL ASIA & MIDDLE EAST', item: 'Samosay 🥟', color: PALETTE.orange, d: 6 },
    { from: 'BRITAIN', item: 'Cricket & Laws 🏏', color: PALETTE.blue, d: 16 },
    { from: 'CHINA', item: 'Chai ☕', color: PALETTE.mint, d: 26 },
    { from: 'USA & SOUTH KOREA', item: 'Burgers & K-Pop 🍔🎵', color: PALETTE.amber, d: 36 },
  ];

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(135deg, ${PALETTE.indigo} 0%, #0369A1 100%)`,
        fontFamily: FONT,
        padding: 80,
        justifyContent: 'space-between',
      }}
    >
      <div>
        <span
          style={{
            background: PALETTE.lime,
            color: PALETTE.charcoal,
            fontSize: 20,
            fontWeight: 900,
            padding: '8px 22px',
            borderRadius: 999,
            letterSpacing: '0.1em',
          }}
        >
          CULTURAL DIFFUSION &amp; GLOBALIZATION
        </span>
        <h1 style={{ color: PALETTE.white, fontSize: 54, fontWeight: 900, marginTop: 16 }}>
          Borrowed From Everywhere, Made Pakistani
        </h1>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 28 }}>
        {flows.map((fl) => {
          const p = spring({ frame: Math.max(0, frame - fl.d), fps, config: { damping: 13, stiffness: 170 } });
          return (
            <div
              key={fl.from}
              style={{
                background: 'rgba(15, 23, 42, 0.88)',
                border: `3px solid ${fl.color}`,
                borderRadius: 24,
                padding: '30px 34px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                transform: `translateX(${interpolate(p, [0, 1], [-50, 0])}px)`,
                opacity: p,
              }}
            >
              <div>
                <div style={{ color: fl.color, fontSize: 18, fontWeight: 900, letterSpacing: '0.1em' }}>
                  {fl.from} → PAKISTAN
                </div>
                <div style={{ color: PALETTE.white, fontSize: 38, fontWeight: 900, marginTop: 6 }}>
                  {fl.item}
                </div>
              </div>
              <div style={{ fontSize: 44 }}>➔</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// 8. Evening Classroom Branded Green End Card (inspired by Reference 2 bright green outro)
export const VectorEveningOutro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardP = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });
  const takeaways = [
    'High vs Popular Culture',
    'Subcultures & Power',
    'Ethnocentrism vs Multiculturalism',
    'Countercultures & Cultural Change',
  ];

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 35%, #22C55E 0%, #15803D 65%, #064E3B 100%)',
        fontFamily: FONT,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 70,
      }}
    >
      <div
        style={{
          width: 1280,
          background: '#FFFFFF',
          borderRadius: 34,
          padding: '48px 64px',
          textAlign: 'center',
          boxShadow: '0 32px 90px rgba(0,0,0,0.4)',
          border: `6px solid ${PALETTE.orange}`,
          transform: `scale(${interpolate(cardP, [0, 1], [0.9, 1])})`,
          opacity: cardP,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18, marginBottom: 18 }}>
          <Img
            src={staticFile('evening_classroom_logo.png')}
            style={{ width: 96, height: 96, objectFit: 'contain' }}
          />
          <div style={{ textAlign: 'left' }}>
            <div style={{ color: PALETTE.orange, fontSize: 18, fontWeight: 900, letterSpacing: '0.12em' }}>
              EVENING CLASSROOM
            </div>
            <div style={{ color: PALETTE.charcoal, fontSize: 34, fontWeight: 900 }}>
              You Learned About Today:
            </div>
          </div>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 30 }}>
          {takeaways.map((t, i) => {
            const p = spring({ frame: Math.max(0, frame - 8 - i * 5), fps, config: { damping: 13, stiffness: 160 } });
            return (
              <div
                key={t}
                style={{
                  background: '#F1F5F9',
                  borderLeft: `6px solid ${PALETTE.orange}`,
                  borderRadius: 14,
                  padding: '16px 22px',
                  color: PALETTE.charcoal,
                  fontSize: 24,
                  fontWeight: 800,
                  textAlign: 'left',
                  opacity: p,
                  transform: `translateY(${interpolate(p, [0, 1], [14, 0])}px)`,
                }}
              >
                ✓ {t}
              </div>
            );
          })}
        </div>

        <div
          style={{
            display: 'inline-block',
            background: PALETTE.orange,
            color: PALETTE.white,
            fontSize: 26,
            fontWeight: 900,
            letterSpacing: '0.08em',
            padding: '18px 46px',
            borderRadius: 999,
            boxShadow: '0 14px 36px rgba(255, 107, 0, 0.35)',
          }}
        >
          SUBSCRIBE TO EVENING CLASSROOM
        </div>
      </div>
    </AbsoluteFill>
  );
};

// 9. Transparent Kinetic Word Popup over A-Roll (e.g., "WORLD OF PEOPLE" / "MARGINALIZATION")
export interface KineticWordPopupProps {
  text: string;
  color?: string;
}

export const KineticWordPopup: React.FC<KineticWordPopupProps> = ({
  text,
  color = PALETTE.lime,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 12, stiffness: 200 } });
  const exitOpacity = interpolate(frame, [durationInFrames - 10, durationInFrames - 1], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT }}>
      <div
        style={{
          position: 'absolute',
          left: '50%',
          bottom: 110,
          transform: `translate(-50%, ${interpolate(enter, [0, 1], [24, 0])}px) scale(${interpolate(enter, [0, 1], [0.85, 1])})`,
          opacity: Math.min(enter, exitOpacity),
          background: 'rgba(15, 23, 42, 0.72)',
          border: `3px solid ${color}`,
          padding: '12px 34px',
          borderRadius: 14,
          color,
          fontSize: 54,
          fontWeight: 900,
          letterSpacing: '0.14em',
          textTransform: 'uppercase',
          whiteSpace: 'nowrap',
          textShadow: '0 4px 18px rgba(0,0,0,0.8)',
          boxShadow: '0 16px 40px rgba(0,0,0,0.45)',
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

// 10. Transparent Floating Corner Vector Badge (Reference 2 hexagon badge style)
export interface CornerBadgeProps {
  emoji: string;
  label: string;
  accentColor?: string;
}

export const CornerVectorBadge: React.FC<CornerBadgeProps> = ({
  emoji,
  label,
  accentColor = PALETTE.orange,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 12, stiffness: 175 } });
  const exit = interpolate(frame, [durationInFrames - 10, durationInFrames - 1], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ background: 'transparent', fontFamily: FONT }}>
      <div
        style={{
          position: 'absolute',
          left: 56,
          top: 52,
          display: 'flex',
          alignItems: 'center',
          gap: 16,
          background: 'rgba(15, 23, 42, 0.92)',
          border: `3px solid ${accentColor}`,
          borderRadius: 22,
          padding: '14px 24px',
          transform: `translateX(${interpolate(enter, [0, 1], [-80, 0])}px)`,
          opacity: Math.min(enter, exit),
          boxShadow: '0 18px 46px rgba(0,0,0,0.5)',
        }}
      >
        <div
          style={{
            width: 64,
            height: 64,
            borderRadius: 16,
            background: accentColor,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 36,
          }}
        >
          {emoji}
        </div>
        <div style={{ color: PALETTE.white, fontSize: 26, fontWeight: 900, letterSpacing: '0.04em' }}>
          {label}
        </div>
      </div>
    </AbsoluteFill>
  );
};

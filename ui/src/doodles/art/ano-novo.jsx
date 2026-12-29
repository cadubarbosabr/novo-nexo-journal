import React from 'react';

// Cores dos cadernos do jornal, nas versões clara e escura
const LIGHT = { ink: '#1b2a41', paper: '#faf6ee', gold: '#935a12', red: '#a6232b', green: '#1b6352', blue: '#184e77', hill: '#d9cfba' };
const DARK = { ink: '#d0c6b4', paper: '#2e2922', gold: '#e7b05f', red: '#ee7b82', green: '#4fd1a5', blue: '#60b0e8', hill: '#373128' };

const CSS = `
.nn-glow { animation: nn-glow 4s ease-in-out infinite; }
.nn-boat { animation: nn-boat 5s ease-in-out infinite; transform-box: fill-box; transform-origin: 50% 100%; }
@keyframes nn-glow { 50% { opacity: .45; } }
@keyframes nn-boat { 0%, 100% { transform: rotate(-3deg); } 50% { transform: translateY(1.5px) rotate(3deg); } }
@media (prefers-reduced-motion: reduce) { .nn-glow, .nn-boat { animation: none; } }
`;

/** Fogo de artifício em traço de gravura: raios longos e curtos com pontas em ponto. */
function Firework({ x, y, r, color, rays = 16, delay = 0 }) {
  return (
    <g className="nn-glow" style={{ animationDelay: `${delay}s` }} stroke={color} fill={color} strokeLinecap="round">
      {Array.from({ length: rays }, (_, i) => {
        const a = (i / rays) * Math.PI * 2;
        const [c, s] = [Math.cos(a), Math.sin(a)];
        const end = i % 2 ? r * 0.66 : r;
        return (
          <g key={i}>
            <line x1={x + c * r * 0.26} y1={y + s * r * 0.26} x2={x + c * (end - 4)} y2={y + s * (end - 4)} strokeWidth="1.3" />
            <circle cx={x + c * end} cy={y + s * end} r={i % 2 ? 1.1 : 1.7} stroke="none" />
          </g>
        );
      })}
      <circle cx={x} cy={y} r="1.8" stroke="none" />
    </g>
  );
}

/** Rastro do foguete subindo do horizonte até o fogo. */
function Trail({ d, color }) {
  return <path d={d} fill="none" stroke={color} strokeWidth="1.1" strokeDasharray="1 5" strokeLinecap="round" />;
}

/** Ondas em linhas paralelas, de x0 a x1, com a superfície em `y`. */
function Sea({ x0, x1, y, color }) {
  const wave = (top, start) => {
    let d = `M${start},${top}`;
    for (let x = start; x < x1; x += 24) d += ' q6,-5 12,0 t12,0';
    return d;
  };
  return (
    <g fill="none" stroke={color} strokeLinecap="round">
      <path d={wave(y, x0)} strokeWidth="1.5" />
      <path d={wave(y + 7, x0 - 12)} strokeWidth="1.1" opacity="0.65" />
      <path d={wave(y + 14, x0 - 4)} strokeWidth="0.9" opacity="0.4" />
    </g>
  );
}

/** Barquinho dobrado em papel jornal, com o ano que chega no casco. */
function PaperBoat({ x, y, scale = 1, year, c }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <g className="nn-boat" stroke={c.ink} strokeWidth="1.6" strokeLinejoin="round" fill={c.paper}>
        <path d="M0,-62 L-30,-20 L30,-20 Z" />
        <path d="M0,-62 L0,-20 L30,-20 Z" fill={c.ink} fillOpacity="0.14" />
        <g strokeWidth="1.1" opacity="0.6">
          <path d="M-5,-46 H-9 M-5,-40 H-13 M-5,-34 H-17 M-5,-28 H-22" />
        </g>
        <path d="M-56,-28 L-30,-20 H30 L56,-28 L36,6 H-36 Z" />
        <text
          x="0"
          y="-4"
          textAnchor="middle"
          fontSize="19"
          fontWeight="700"
          letterSpacing="1.5"
          stroke="none"
          fill={c.red}
          style={{ fontFamily: 'var(--font-display)' }}
        >
          {year}
        </text>
      </g>
    </g>
  );
}

export default function AnoNovo({ side, date, darkMode }) {
  const c = darkMode ? DARK : LIGHT;
  // Em dezembro o barco já traz o ano que vai chegar
  const year = Number(date.slice(0, 4)) + (date.slice(5, 7) === '12' ? 1 : 0);

  if (side === 'left') {
    return (
      <svg viewBox="0 0 312 172" preserveAspectRatio="xMinYMax meet" className="block w-full h-full">
        <style>{CSS}</style>
        <path d="M0,150 V116 C22,98 40,96 60,112 C76,84 98,70 116,92 C130,108 142,128 176,134 C206,139 226,146 240,150 Z" fill={c.hill} />
        <Trail d="M78,104 Q74,88 72,66" color={c.gold} />
        <Trail d="M178,134 Q174,96 166,74" color={c.red} />
        <Trail d="M246,146 Q250,124 246,108" color={c.green} />
        <Firework x={72} y={46} r={38} color={c.gold} rays={20} />
        <Firework x={166} y={54} r={30} color={c.red} delay={-1.4} />
        <Firework x={246} y={90} r={20} color={c.green} rays={12} delay={-2.6} />
        <Sea x0={0} x1={270} y={152} color={c.blue} />
      </svg>
    );
  }

  if (side === 'right') {
    return (
      <svg viewBox="0 0 312 172" preserveAspectRatio="xMaxYMax meet" className="block w-full h-full">
        <Trail d="M60,146 Q58,116 64,96" color={c.blue} />
        <Trail d="M268,144 Q270,90 262,66" color={c.gold} />
        <Firework x={64} y={78} r={20} color={c.blue} rays={12} delay={-0.8} />
        <Firework x={136} y={36} r={28} color={c.green} delay={-3.2} />
        <Firework x={262} y={44} r={36} color={c.gold} rays={20} delay={-2} />
        <PaperBoat x={186} y={152} scale={1.05} year={year} c={c} />
        <Sea x0={44} x1={300} y={154} color={c.blue} />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 360 96" preserveAspectRatio="xMidYMax meet" className="block w-full h-full overflow-visible">
      <style>{CSS}</style>
      <Trail d="M50,78 Q48,64 52,52" color={c.gold} />
      <Trail d="M310,78 Q314,64 308,52" color={c.red} />
      <Firework x={52} y={34} r={28} color={c.gold} />
      <Firework x={106} y={52} r={16} color={c.green} rays={12} delay={-2.4} />
      <Firework x={254} y={50} r={16} color={c.blue} rays={12} delay={-1.2} />
      <Firework x={308} y={34} r={28} color={c.red} delay={-3} />
      <PaperBoat x={180} y={78} scale={0.88} year={year} c={c} />
      <Sea x0={-400} x1={760} y={80} color={c.blue} />
    </svg>
  );
}

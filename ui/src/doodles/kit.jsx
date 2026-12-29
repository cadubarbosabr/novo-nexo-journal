import React from 'react';

/** Peças comuns às artes dos doodles: cores, moldura e motivos que se repetem. */

// Cores dos cadernos do jornal, nas versões clara e escura
const LIGHT = {
  ink: '#1b2a41', paper: '#faf6ee', hill: '#d9cfba', gold: '#935a12', yellow: '#dba52c', red: '#a6232b', green: '#1b6352',
  blue: '#184e77', teal: '#1f6f78', purple: '#5e2c6d', pink: '#b8447a', orange: '#c0582c', brown: '#7a5434',
};
const DARK = {
  ink: '#d0c6b4', paper: '#2e2922', hill: '#373128', gold: '#e7b05f', yellow: '#efc75e', red: '#ee7b82', green: '#4fd1a5',
  blue: '#60b0e8', teal: '#56c4cf', purple: '#c394d6', pink: '#e07aa6', orange: '#ed8d64', brown: '#a98560',
};
export const palette = (darkMode) => (darkMode ? DARK : LIGHT);

const CSS = `
.nn-glow { animation: nn-glow 4s ease-in-out infinite; }
.nn-boat, .nn-sway { transform-box: fill-box; transform-origin: 50% 100%; }
.nn-boat { animation: nn-boat 5s ease-in-out infinite; }
.nn-sway { animation: nn-sway 5s ease-in-out infinite; }
.nn-float { animation: nn-float 5s ease-in-out infinite; }
@keyframes nn-glow { 50% { opacity: .45; } }
@keyframes nn-boat { 0%, 100% { transform: rotate(-3deg); } 50% { transform: translateY(1.5px) rotate(3deg); } }
@keyframes nn-sway { 0%, 100% { transform: rotate(-2deg); } 50% { transform: rotate(2deg); } }
@keyframes nn-float { 50% { transform: translateY(-4px); } }
@media (prefers-reduced-motion: reduce) { .nn-glow, .nn-boat, .nn-sway, .nn-float { animation: none; } }
`;

const FRAMES = {
  left: { viewBox: '0 0 312 172', preserveAspectRatio: 'xMinYMax meet' },
  right: { viewBox: '0 0 312 172', preserveAspectRatio: 'xMaxYMax meet' },
  strip: { viewBox: '0 0 360 96', preserveAspectRatio: 'xMidYMax meet' },
};

/** Moldura da arte: `left` e `right` são as laterais do desktop (312x172), `strip` a faixa do celular (360x96). */
export function Scene({ side, left, right, strip }) {
  return (
    <svg
      {...FRAMES[side]}
      className={`block w-full h-full ${side === 'strip' ? 'overflow-visible' : ''}`}
      strokeLinejoin="round"
      strokeLinecap="round"
    >
      <style>{CSS}</style>
      {{ left, right, strip }[side]}
    </svg>
  );
}

/** Posiciona, escala e gira um motivo desenhado em torno da origem. */
export function At({ x = 0, y = 0, s = 1, r = 0, children }) {
  return <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>{children}</g>;
}

export const range = (n) => Array.from({ length: n }, (_, i) => i);
/** Fogo de artifício em traço de gravura: raios longos e curtos com pontas em ponto. */
export function Firework({ x, y, r, color, rays = 16, delay = 0 }) {
  return (
    <g className="nn-glow" style={{ animationDelay: `${delay}s` }} stroke={color} fill={color}>
      {range(rays).map((i) => {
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

/** Ondas em linhas paralelas, de x0 a x1, com a superfície em `y`. */
export function Sea({ x0, x1, y, color }) {
  const wave = (top, start) => {
    let d = `M${start},${top}`;
    for (let x = start; x < x1; x += 24) d += ' q6,-5 12,0 t12,0';
    return d;
  };
  return (
    <g fill="none" stroke={color}>
      <path d={wave(y, x0)} strokeWidth="1.5" />
      <path d={wave(y + 7, x0 - 12)} strokeWidth="1.1" opacity="0.65" />
      <path d={wave(y + 14, x0 - 4)} strokeWidth="0.9" opacity="0.4" />
    </g>
  );
}

/** Barquinho dobrado em papel jornal, com um texto curto opcional no casco. */
export function PaperBoat({ x, y, scale = 1, label, c }) {
  return (
    <At x={x} y={y} s={scale}>
      <g className="nn-boat" stroke={c.ink} strokeWidth="1.6" fill={c.paper}>
        <path d="M0,-62 L-30,-20 L30,-20 Z" />
        <path d="M0,-62 L0,-20 L30,-20 Z" fill={c.ink} fillOpacity="0.14" />
        <path d="M-5,-46 H-9 M-5,-40 H-13 M-5,-34 H-17 M-5,-28 H-22" strokeWidth="1.1" opacity="0.6" />
        <path d="M-56,-28 L-30,-20 H30 L56,-28 L36,6 H-36 Z" />
        {label && (
          <text
            y="-4" textAnchor="middle" fontSize="19" fontWeight="700" letterSpacing="1.5" stroke="none" fill={c.red}
            style={{ fontFamily: 'var(--font-display)' }}
          >
            {label}
          </text>
        )}
      </g>
    </At>
  );
}

/** Flor de frente, com `n` pétalas ovais. */
export function Flower({ x = 0, y = 0, r = 12, n = 8, color, center, stroke }) {
  return (
    <g transform={`translate(${x} ${y})`} stroke={stroke} strokeWidth="1.1">
      {range(n).map((i) => (
        <ellipse key={i} cx={r * 0.62} rx={r * 0.44} ry={r * 0.27 * (8 / n)} fill={color} transform={`rotate(${(i * 360) / n})`} />
      ))}
      <circle r={r * 0.27} fill={center} />
    </g>
  );
}

/** Folha que nasce na origem e aponta para a direita. */
export function Leaf({ x = 0, y = 0, r = 0, l = 16, color, stroke = 'none' }) {
  return (
    <path
      d={`M0,0 Q${l * 0.45},${-l * 0.42} ${l},0 Q${l * 0.45},${l * 0.42} 0,0 Z`}
      transform={`translate(${x} ${y}) rotate(${r})`} fill={color} stroke={stroke} strokeWidth="1"
    />
  );
}

export function Heart({ x = 0, y = 0, s = 1, r = 0, color, stroke = 'none' }) {
  return (
    <path
      d="M0,11 C-20,-3 -13,-18 0,-8 C13,-18 20,-3 0,11 Z"
      transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} fill={color} stroke={stroke} strokeWidth="1.5"
    />
  );
}

export function Star({ x = 0, y = 0, r = 8, n = 5, inner = 0.42, color, ...rest }) {
  const pts = range(n * 2).map((i) => {
    const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2;
    const d = i % 2 ? r * inner : r;
    return `${(x + Math.cos(a) * d).toFixed(1)},${(y + Math.sin(a) * d).toFixed(1)}`;
  });
  return <polygon points={pts.join(' ')} fill={color} {...rest} />;
}

/** Varal de bandeirinhas juninas ou triangulares, com a corda em curva. */
export function Bunting({ x0, x1, y, sag = 14, n, colors, stroke, triangle = false, size = 15 }) {
  const w = size * 0.8;
  const shape = triangle ? `M${-w / 2},0 H${w / 2} L0,${size} Z` : `M${-w / 2},0 H${w / 2} V${size} L0,${size * 0.68} L${-w / 2},${size} Z`;
  return (
    <g stroke={stroke} strokeWidth="1.1">
      <path d={`M${x0},${y} Q${(x0 + x1) / 2},${y + sag * 2} ${x1},${y}`} fill="none" />
      {range(n).map((i) => {
        const t = (i + 0.5) / n;
        return (
          <path
            key={i} d={shape} fill={colors[i % colors.length]}
            transform={`translate(${x0 + (x1 - x0) * t} ${y + 4 * sag * t * (1 - t)}) rotate(${((1 - 2 * t) * sag * 230) / (x1 - x0)})`}
          />
        );
      })}
    </g>
  );
}

/** Confete espalhado de forma fixa (sem sorteio, para a arte ser sempre igual). */
export function Confetti({ x0, x1, y0, y1, n, colors }) {
  return range(n).map((i) => {
    const x = x0 + (((i + 1) * 0.7549) % 1) * (x1 - x0);
    const y = y0 + (((i + 1) * 0.5698) % 1) * (y1 - y0);
    const fill = colors[i % colors.length];
    return i % 3 ? (
      <circle key={i} cx={x} cy={y} r="2" fill={fill} />
    ) : (
      <rect key={i} x={x} y={y} width="6" height="2.6" fill={fill} transform={`rotate(${i * 47} ${x} ${y})`} />
    );
  });
}

/** Pipa com rabiola, desenhada em torno do cruzamento das varetas. */
export function Kite({ x, y, s = 1, r = 18, a, b, c }) {
  return (
    <At x={x} y={y} s={s} r={r}>
      <g className="nn-float" stroke={c.ink} strokeWidth="1.4">
        <path d="M0,34 q-10,12 0,24 t0,24" fill="none" />
        {[46, 62, 78].map((cy, i) => (
          <path key={cy} d={`M-7,${cy - 4} L7,${cy + 4} V${cy - 4} L-7,${cy + 4} Z`} fill={i % 2 ? a : b} strokeWidth="1" />
        ))}
        <path d="M0,-28 L22,0 L0,34 L-22,0 Z" fill={a} />
        <path d="M0,-28 L22,0 H0 Z M0,34 L-22,0 H0 Z" fill={b} />
      </g>
    </At>
  );
}

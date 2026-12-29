import React from 'react';
import { At, Kite, Scene, Sea, Star, palette, range } from '../kit';

const Top = ({ c }) => (
  <g className="nn-boat" stroke={c.ink} strokeWidth="1.5">
    <path d="M-3,-46 H3 V-32 H-3 Z" fill={c.brown} />
    <path d="M-26,-26 C-20,-36 20,-36 26,-26 C24,-10 8,-6 0,6 C-8,-6 -24,-10 -26,-26 Z" fill={c.red} />
    <path d="M-26,-26 Q0,-18 26,-26 L22,-17 Q0,-9 -22,-17 Z" fill={c.yellow} />
  </g>
);
const Ball = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <circle cy="-20" r="20" fill={c.paper} />
    <path d="M0,-40 C-14,-28 -14,-12 0,0 C14,-12 14,-28 0,-40 Z" fill={c.teal} /><path d="M-20,-20 Q0,-12 20,-20" fill="none" />
  </g>
);
const Blocks = ({ c }) => [[-17, 0, c.blue, 'A'], [17, 0, c.orange, 'B'], [0, -33, c.green, 'C']].map(([x, y, color, t]) => (
  <g key={t} transform={`translate(${x} ${y})`} stroke={c.ink} strokeWidth="1.5">
    <rect x="-16" y="-32" width="32" height="32" rx="2" fill={color} /><rect x="-11" y="-27" width="22" height="22" fill={c.paper} strokeWidth="1" />
    <text y="-10" textAnchor="middle" fontSize="17" fontWeight="700" fill={c.ink} stroke="none" style={{ fontFamily: 'var(--font-display)' }}>{t}</text>
  </g>
));

/** Nossa Senhora Aparecida: manto azul triangular e coroa dourada, sem traços de rosto. Base em y=0. */
const Aparecida = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <g className="nn-glow" stroke={c.yellow} strokeWidth="2">
      {range(15).map((i) => <path key={i} d={`M0,-${i % 2 ? 62 : 58} V-${i % 2 ? 74 : 82}`} transform={`translate(0 -58) rotate(${-105 + i * 15})`} />)}
    </g>
    <path d="M-40,0 Q0,12 40,0 L36,-10 H-36 Z" fill={c.brown} />
    <path d="M0,-98 C14,-98 16,-84 20,-72 L46,-10 Q0,6 -46,-10 L-20,-72 C-16,-84 -14,-98 0,-98 Z" fill="#1f4f8a" />
    <path d="M0,-66 L18,-7 Q0,-2 -18,-7 Z" fill={c.brown} />
    <path d="M-43,-14 Q0,1 43,-14" fill="none" stroke={c.yellow} strokeWidth="2.4" />
    <path d="M-1,-66 L-20,-10 M1,-66 L20,-10" stroke={c.yellow} strokeWidth="1.8" />
    <ellipse cy="-82" rx="8" ry="10" fill="#6b4527" />
    <path d="M0,-64 C-7,-58 -6,-48 0,-46 C6,-48 7,-58 0,-64 Z" fill="#6b4527" />
    {[[-26, -30], [26, -30], [-32, -18], [32, -18], [-18, -52], [18, -52]].map(([x, y]) => <Star key={`${x}${y}`} x={x} y={y} r={3.2} color={c.yellow} stroke="none" />)}
    <path d="M-13,-96 C-20,-112 -8,-116 0,-122 C8,-116 20,-112 13,-96 Q0,-91 -13,-96 Z" fill={c.yellow} />
    <path d="M0,-122 V-132 M-4,-128 H4" stroke={c.gold} strokeWidth="2.2" />
  </g>
);

export default function CriancasAparecida({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,166 H272" stroke={c.ink} strokeWidth="1.4" />
          <Kite x={70} y={42} s={1.05} r={-14} a={c.pink} b={c.yellow} c={c} />
          <At x={134} y={165} s={1.12}><Blocks c={c} /></At>
          <At x={212} y={158} s={1.15}><Top c={c} /></At>
          <At x={30} y={165} s={0.95}><Ball c={c} /></At>
          <Kite x={204} y={42} s={0.6} r={16} a={c.teal} b={c.orange} c={c} />
        </>
      }
      right={
        <>
          <At x={206} y={150} s={1.06}><Aparecida c={c} /></At>
          <Sea x0={60} x1={300} y={156} color={c.blue} />
          <Star x={92} y={66} r={6} color={c.yellow} /><Star x={118} y={104} r={4} color={c.yellow} /><Star x={296} y={96} r={4} color={c.yellow} />
        </>
      }
      strip={
        <>
          <path d="M-400,94 H760" stroke={c.ink} strokeWidth="1.4" />
          <Kite x={44} y={24} s={0.56} r={-14} a={c.pink} b={c.yellow} c={c} />
          <At x={76} y={93} s={0.62}><Ball c={c} /></At>
          <At x={126} y={93} s={0.76}><Blocks c={c} /></At>
          <At x={186} y={89} s={0.76}><Top c={c} /></At>
          <At x={278} y={92} s={0.66}><Aparecida c={c} /></At>
          <Star x={222} y={30} r={4} color={c.yellow} /><Star x={338} y={34} r={4} color={c.yellow} />
        </>
      }
    />
  );
}

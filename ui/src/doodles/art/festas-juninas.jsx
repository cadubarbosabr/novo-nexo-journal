import React from 'react';
import { At, Bunting, Scene, palette } from '../kit';

/** Fogueira de toras cruzadas. Base em y=0. */
const Bonfire = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <g className="nn-sway">
      <path d="M0,-12 C-34,-14 -34,-44 -18,-58 C-18,-46 -10,-46 -10,-54 C-12,-72 2,-84 6,-98 C10,-82 28,-72 24,-50 C30,-52 30,-60 30,-64 C42,-42 34,-14 0,-12 Z" fill={c.orange} />
      <path d="M0,-12 C-18,-14 -18,-32 -8,-42 C-6,-34 0,-36 2,-54 C16,-42 22,-16 0,-12 Z" fill={c.yellow} />
    </g>
    {[[-1, 0], [1, 0]].map(([f]) => (
      <g key={f} transform={`rotate(${f * 14} 0 -8)`}><rect x="-42" y="-14" width="84" height="12" rx="5" fill={c.brown} /><ellipse cx={f * 38} cy="-8" rx="4" ry="6" fill={c.hill} /></g>
    ))}
  </g>
);

const Corn = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.4">
    <path d="M0,-82 C16,-70 16,-30 10,-8 H-10 C-16,-30 -16,-70 0,-82 Z" fill={c.yellow} />
    <path d="M-6,-72 V-10 M0,-80 V-10 M6,-72 V-10 M-13,-60 H13 M-14,-50 H14 M-14,-40 H14 M-13,-30 H13" opacity="0.45" strokeWidth="1" />
    <path d="M0,0 C-26,-8 -26,-40 -20,-58 C-14,-36 -4,-24 0,0 Z M0,0 C26,-8 26,-40 20,-58 C14,-36 4,-24 0,0 Z" fill={c.green} />
  </g>
);

const StrawHat = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <ellipse cy="-8" rx="56" ry="11" fill={c.yellow} />
    <path d="M-28,-10 C-30,-40 -16,-46 0,-42 C16,-46 30,-40 28,-10 Q0,-2 -28,-10 Z" fill={c.yellow} />
    <path d="M-29,-20 Q0,-11 29,-20 L28,-10 Q0,-2 -28,-10 Z" fill={c.red} />
    <path d="M-20,-32 l8,4 M-6,-34 l8,4 M8,-32 l8,3 M-46,-9 l8,3 M36,-6 l8,-3" opacity="0.5" strokeWidth="1" />
  </g>
);

export default function FestasJuninas({ side, darkMode }) {
  const c = palette(darkMode);
  const flags = [c.red, c.yellow, c.blue, c.green, c.pink, c.orange];
  return (
    <Scene
      side={side}
      left={
        <>
          <Bunting x0={-6} x1={196} y={12} sag={12} n={8} colors={flags} stroke={c.ink} />
          <Bunting x0={-6} x1={280} y={40} sag={9} n={11} colors={[...flags].reverse()} stroke={c.ink} />
          <path d="M0,168 H270" stroke={c.ink} strokeWidth="1.4" />
          <At x={80} y={168} s={0.98}><Bonfire c={c} /></At>
          <At x={172} y={168} r={-8} s={0.92}><Corn c={c} /></At><At x={204} y={168} r={12} s={0.8}><Corn c={c} /></At>
        </>
      }
      right={
        <>
          <Bunting x0={116} x1={318} y={12} sag={12} n={8} colors={flags} stroke={c.ink} />
          <Bunting x0={32} x1={318} y={40} sag={9} n={11} colors={[...flags].reverse()} stroke={c.ink} />
          <path d="M42,168 H312" stroke={c.ink} strokeWidth="1.4" />
          <At x={232} y={168} s={1.25}><StrawHat c={c} /></At>
          <At x={92} y={168} r={-10} s={0.8}><Corn c={c} /></At><At x={126} y={168} r={8} s={0.95}><Corn c={c} /></At>
        </>
      }
      strip={
        <>
          <Bunting x0={-200} x1={80} y={4} sag={9} n={13} colors={flags} stroke={c.ink} size={13} />
          <Bunting x0={80} x1={280} y={4} sag={8} n={10} colors={flags} stroke={c.ink} size={13} />
          <Bunting x0={280} x1={560} y={4} sag={9} n={13} colors={flags} stroke={c.ink} size={13} />
          <path d="M-400,90 H760" stroke={c.ink} strokeWidth="1.4" />
          <At x={180} y={90} s={0.6}><Bonfire c={c} /></At>
          <At x={286} y={90} s={0.86}><StrawHat c={c} /></At>
          <At x={62} y={90} s={0.64} r={-10}><Corn c={c} /></At><At x={90} y={90} s={0.68} r={8}><Corn c={c} /></At>
        </>
      }
    />
  );
}

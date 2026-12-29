import React from 'react';
import { At, Leaf, Scene, palette, range } from '../kit';

/** O planeta como copa de árvore: base do tronco em y=0. */
function EarthTree({ c }) {
  return (
    <g>
      <path d="M-26,0 C-10,-6 -8,-22 -8,-44 H8 C8,-22 10,-6 26,0 Z" fill={c.brown} stroke={c.ink} strokeWidth="1.5" />
      <g className="nn-sway">
        {range(18).map((i) => (
          <g key={i} transform={`translate(0 -86) rotate(${i * 20})`}><Leaf x={44} r={i % 2 ? 26 : -26} l={18} color={c.green} /></g>
        ))}
        <circle cy="-86" r="46" fill={c.blue} stroke={c.ink} strokeWidth="1.6" />
        <g fill={c.green}>
          <path d="M-32,-112 C-20,-126 -4,-126 2,-116 C-2,-108 -10,-108 -12,-100 C-18,-98 -14,-92 -8,-90 C4,-86 8,-78 2,-70 C-4,-62 -4,-52 -8,-48 C-16,-56 -14,-70 -20,-78 C-28,-86 -40,-96 -32,-112 Z" />
          <path d="M14,-120 C26,-122 36,-112 40,-100 C34,-98 30,-104 24,-100 C18,-104 12,-110 14,-120 Z" />
          <path d="M20,-92 C30,-96 42,-92 43,-84 C42,-70 34,-60 28,-56 C22,-64 24,-74 18,-80 C14,-86 16,-90 20,-92 Z" />
        </g>
        <path d="M-40,-96 Q0,-84 40,-96 M-40,-74 Q0,-62 40,-74" fill="none" stroke={c.paper} strokeWidth="1" opacity="0.45" />
      </g>
    </g>
  );
}

const Tree = ({ x, y, s, color, c }) => (
  <At x={x} y={y} s={s}>
    <path d="M0,0 V-26" stroke={c.brown} strokeWidth="4" />
    <path d="M0,-66 C20,-58 22,-26 0,-18 C-22,-26 -20,-58 0,-66 Z" fill={color} stroke={c.ink} strokeWidth="1.4" />
    <path d="M0,-20 V-52 M0,-34 l7,-6 M0,-28 l-7,-6" fill="none" stroke={c.ink} strokeWidth="1" opacity="0.6" />
  </At>
);

const Bird = ({ x, y, s = 1, c }) => <path d="M-12,-4 Q-6,-10 0,0 Q6,-10 12,-4" transform={`translate(${x} ${y}) scale(${s})`} fill="none" stroke={c.ink} strokeWidth="1.8" />;

export default function DiaDaTerra({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,172 V152 C70,132 170,140 290,172 Z" fill={c.hill} />
          <At x={104} y={156} s={1.08}><EarthTree c={c} /></At>
          <Tree x={24} y={160} s={0.9} color={c.teal} c={c} />
          <Tree x={190} y={160} s={0.8} color={c.green} c={c} />
          <Tree x={226} y={166} s={0.62} color={c.teal} c={c} />
          <Bird x={212} y={54} c={c} /><Bird x={244} y={72} s={0.7} c={c} />
        </>
      }
      right={
        <>
          <g className="nn-glow"><circle cx="248" cy="52" r="24" fill={c.yellow} /></g>
          <path d="M20,172 C110,140 220,120 312,140 V172 Z" fill={c.hill} />
          <Tree x={92} y={164} s={0.7} color={c.green} c={c} />
          <Tree x={132} y={160} s={1.05} color={c.teal} c={c} />
          <Tree x={176} y={156} s={1.4} color={c.green} c={c} />
          <Tree x={228} y={158} s={1.1} color={c.teal} c={c} />
          <Tree x={274} y={156} s={1.3} color={c.green} c={c} />
          <Bird x={112} y={58} c={c} /><Bird x={78} y={76} s={0.7} c={c} /><Bird x={196} y={34} s={0.8} c={c} />
        </>
      }
      strip={
        <>
          <path d="M-400,96 V90 Q180,72 760,90 V96 Z" fill={c.hill} />
          <At x={180} y={88} s={0.63}><EarthTree c={c} /></At>
          {[-150, -96, -40, 22, 58, 96, 264, 302, 340, 392, 446, 506].map((x, i) => (
            <Tree key={x} x={x} y={90} s={[0.7, 0.9, 0.6][i % 3]} color={i % 2 ? c.green : c.teal} c={c} />
          ))}
          <Bird x={122} y={24} s={0.8} c={c} /><Bird x={238} y={20} s={0.8} c={c} /><Bird x={262} y={32} s={0.6} c={c} />
        </>
      }
    />
  );
}

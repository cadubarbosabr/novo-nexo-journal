import React from 'react';
import { At, Scene, Star, palette, range } from '../kit';

/** Árvore enfeitada. Base em y=0. */
const Tree = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M-7,0 V-18 H7 V0 Z" fill={c.brown} />
    <path d="M0,-74 L46,-16 Q0,-6 -46,-16 Z" fill={c.green} />
    <path d="M0,-102 L36,-48 Q0,-38 -36,-48 Z" fill={c.green} />
    <path d="M0,-126 L26,-80 Q0,-72 -26,-80 Z" fill={c.green} />
    <path d="M-22,-82 Q4,-74 18,-94 M-32,-50 Q8,-42 25,-65 M-40,-20 Q10,-12 34,-32" fill="none" stroke={c.yellow} strokeWidth="2" />
    <g className="nn-glow" strokeWidth="1.1">
      {[[-10, -90, 0], [10, -76, 1], [-18, -58, 2], [12, -54, 0], [0, -66, 1], [-26, -28, 0], [-4, -26, 2], [20, -22, 1], [8, -38, 0]].map(([x, y, k]) => <circle key={`${x}${y}`} cx={x} cy={y} r="4" fill={[c.red, c.yellow, c.paper][k]} />)}
    </g>
    <Star y={-128} r={12} color={c.yellow} stroke={c.ink} strokeWidth="1.2" />
  </g>
);

const Gift = ({ w, h, color, ribbon, c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <rect x={-w / 2} y={-h} width={w} height={h} fill={color} />
    <path d={`M-4,${-h} H4 V0 H-4 Z`} fill={ribbon} strokeWidth="1" />
    <path d={`M0,${-h} C-18,${-h - 18} -22,${-h + 1} 0,${-h} C18,${-h - 18} 22,${-h + 1} 0,${-h} Z`} fill={ribbon} />
  </g>
);

/** Presépio em silhueta. Base em y=0. */
const Nativity = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M-54,0 V-52 L0,-84 L54,-52 V0 Z" fill={c.yellow} fillOpacity="0.4" stroke="none" />
    <path d="M-54,0 V-52 M54,0 V-52" stroke={c.brown} strokeWidth="6" />
    <path d="M-66,-46 L0,-88 L66,-46" fill="none" stroke={c.brown} strokeWidth="8" />
    <path d="M-40,0 C-42,-24 -34,-34 -26,-34 C-16,-32 -12,-18 -12,0 Z" fill={c.blue} /><circle cx="-24" cy="-38" r="7.5" fill={c.blue} /><circle cx="-21.5" cy="-37" r="4.6" fill={c.hill} />
    <path d="M40,0 C42,-30 34,-42 27,-42 C18,-40 13,-22 13,0 Z" fill={c.brown} /><circle cx="26" cy="-47" r="7" fill={c.hill} /><path d="M44,0 V-50 q0,-7 -6,-6" fill="none" strokeWidth="2" />
    <path d="M-11,-12 H13 L8,0 H-6 Z" fill={c.gold} /><ellipse cx="1" cy="-14" rx="10" ry="4.5" fill={c.paper} /><circle cx="-5" cy="-17" r="3.4" fill={c.hill} />
  </g>
);

/** Estrela-guia com cauda. */
const Guide = ({ c }) => (
  <g className="nn-glow">
    <path d="M4,-4 C40,-24 70,-26 104,-20 M6,0 C40,-12 66,-12 92,-6 M4,4 C30,0 50,2 70,8" fill="none" stroke={c.yellow} strokeWidth="1.8" />
    <Star r={20} n={8} inner={0.4} color={c.yellow} stroke={c.gold} strokeWidth="1.2" />
  </g>
);

const Sparkles = ({ pts, c }) => pts.map(([x, y]) => <Star key={`${x}${y}`} x={x} y={y} r={5} n={4} inner={0.3} color={c.gold} />);

export default function Natal({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,172 V150 C60,134 170,140 288,172 Z" fill={c.hill} />
          <At x={104} y={160} s={1.12}><Nativity c={c} /></At>
          <At x={106} y={30} s={1}><Guide c={c} /></At>
          <Sparkles c={c} pts={[[24, 56], [44, 24], [226, 66], [252, 112], [196, 96]]} />
        </>
      }
      right={
        <>
          <path d="M40,166 H312" stroke={c.ink} strokeWidth="1.4" />
          <At x={212} y={166} s={1.12}><Tree c={c} /></At>
          <At x={136} y={166}><Gift w={44} h={34} color={c.red} ribbon={c.yellow} c={c} /></At>
          <At x={96} y={166}><Gift w={30} h={48} color={c.blue} ribbon={c.paper} c={c} /></At>
          <At x={284} y={166}><Gift w={38} h={38} color={c.purple} ribbon={c.yellow} c={c} /></At>
          <Sparkles c={c} pts={[[104, 70], [132, 40], [152, 92], [284, 52], [296, 96]]} />
        </>
      }
      strip={
        <>
          <path d="M-400,96 V88 Q180,80 760,88 V96 Z" fill={c.hill} />
          <At x={104} y={91} s={0.72}><Nativity c={c} /></At>
          <At x={104} y={17} s={0.62}><Guide c={c} /></At>
          <At x={262} y={91} s={0.64}><Tree c={c} /></At>
          <At x={212} y={91} s={0.7}><Gift w={44} h={34} color={c.red} ribbon={c.yellow} c={c} /></At>
          <At x={312} y={91} s={0.7}><Gift w={34} h={46} color={c.blue} ribbon={c.paper} c={c} /></At>
          <Sparkles c={c} pts={[[-80, 40], [-30, 62], [24, 34], [40, 66], [208, 32], [306, 30], [344, 54], [400, 36], [440, 64]]} />
        </>
      }
    />
  );
}

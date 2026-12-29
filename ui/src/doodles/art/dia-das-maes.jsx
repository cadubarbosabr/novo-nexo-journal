import React from 'react';
import { At, Flower, Heart, Leaf, Scene, palette, range } from '../kit';

const Chick = ({ x, c }) => (
  <g transform={`translate(${x} 0)`} stroke={c.ink} strokeWidth="1.3">
    <circle cy="-8" r="9" fill={c.yellow} /><path d="M-4,-14 L0,-24 L4,-14 Z" fill={c.orange} /><circle cx="-4" cy="-9" r="1.1" fill={c.ink} /><circle cx="4" cy="-9" r="1.1" fill={c.ink} />
  </g>
);

/** Ave mãe na borda do ninho com 3 filhotes. Fundo do ninho em y=0. */
function Nest({ c }) {
  return (
    <g>
      <Chick x={-22} c={c} /><Chick x={0} c={c} /><Chick x={-42} c={c} />
      <g className="nn-float" stroke={c.ink} strokeWidth="1.6">
        <path d="M66,-18 L92,-34 L86,-12 Z" fill={c.blue} />
        <path d="M22,-40 C22,-58 44,-60 50,-44 C54,-34 72,-30 72,-14 C66,2 30,4 24,-14 C22,-24 26,-30 22,-40 Z" fill={c.blue} />
        <path d="M34,-22 C44,-32 62,-24 66,-12 C54,-6 40,-8 34,-22 Z" fill={c.teal} />
        <path d="M24,-46 L10,-38 L24,-36 Z" fill={c.orange} /><circle cx="33" cy="-46" r="2" fill={c.ink} />
      </g>
      <path d="M-62,-4 C-56,26 48,26 60,-4 Q0,10 -62,-4 Z" fill={c.brown} stroke={c.ink} strokeWidth="1.6" />
      <path d="M-52,4 Q0,20 50,4 M-44,11 Q0,24 42,10 M-30,3 l14,12 M0,5 l-12,12 M20,4 l12,9" fill="none" stroke={c.paper} strokeWidth="1.2" opacity="0.55" />
    </g>
  );
}

/** Vaso de flores com coração. Base em y=0. */
function Vase({ c }) {
  const flowers = [[-34, -76, c.pink], [0, -98, c.red], [34, -78, c.orange], [-16, -64, c.yellow], [18, -60, c.purple]];
  return (
    <g>
      <g className="nn-sway">
        {flowers.map(([x, y], i) => <path key={i} d={`M0,-30 Q${x * 0.3},${y * 0.7} ${x},${y}`} fill="none" stroke={c.green} strokeWidth="2.2" />)}
        {[[-20, -50, 200], [22, -48, -20], [-8, -52, 250], [10, -54, -60]].map(([x, y, r]) => <Leaf key={x} x={x} y={y} r={r} l={20} color={c.green} />)}
        {flowers.map(([x, y, color], i) => <Flower key={i} x={x} y={y} r={18} color={color} center={i === 3 ? c.orange : c.yellow} stroke={c.paper} />)}
      </g>
      <path d="M-20,-42 H20 C16,-32 26,-24 24,-10 Q22,0 14,0 H-14 Q-22,0 -24,-10 C-26,-24 -16,-32 -20,-42 Z" fill={c.paper} stroke={c.ink} strokeWidth="1.6" />
      <Heart y={-15} s={0.7} color={c.red} />
    </g>
  );
}

const Branch = ({ c, x1 }) => (
  <g>
    <path d={`M0,8 C40,-2 ${x1 * 0.6},8 ${x1},-10`} fill="none" stroke={c.brown} strokeWidth="6" />
    {range(6).map((i) => <Leaf key={i} x={(x1 / 6) * (i + 0.6)} y={i % 2 ? 5 : -1} r={i % 2 ? 50 : -50} l={22} color={c.green} />)}
  </g>
);

export default function DiaDasMaes({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <At y={150}><Branch c={c} x1={272} /></At>
          <At x={102} y={122} s={1.35}><Nest c={c} /></At>
          <Heart x={196} y={42} s={0.9} r={12} color={c.pink} /><Heart x={222} y={24} s={0.55} r={-10} color={c.red} />
        </>
      }
      right={
        <>
          <At x={214} y={170} s={1.3}><Vase c={c} /></At>
          <Heart x={112} y={74} s={1.1} r={-14} color={c.pink} /><Heart x={86} y={114} s={0.7} r={10} color={c.red} /><Heart x={134} y={122} s={0.6} color={c.orange} />
        </>
      }
      strip={
        <>
          <At x={-400} y={86}><path d="M0,0 H700" stroke={c.brown} strokeWidth="4.5" /></At>
          {range(24).map((i) => <Leaf key={i} x={-390 + i * 30} y={86} r={i % 2 ? 40 : -140} l={14} color={c.green} />)}
          <At x={106} y={68} s={0.95}><Nest c={c} /></At>
          <At x={286} y={95} s={0.8}><Vase c={c} /></At>
          <Heart x={210} y={34} s={0.8} r={10} color={c.pink} /><Heart x={232} y={56} s={0.5} r={-10} color={c.red} />
        </>
      }
    />
  );
}

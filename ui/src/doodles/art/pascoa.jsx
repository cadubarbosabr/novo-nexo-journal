import React from 'react';
import { At, Flower, Scene, palette, range } from '../kit';

function Egg({ color, band, c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.5">
      <path d="M0,-28 C13,-28 21,-8 21,6 C21,20 12,28 0,28 C-12,28 -21,20 -21,6 C-21,-8 -13,-28 0,-28 Z" fill={color} />
      <path d="M-20,-2 l7,-6 l7,6 l6,-6 l7,6 l6,-6 l7,6 V9 l-7,-6 l-6,6 l-7,-6 l-6,6 l-7,-6 l-7,6 Z" fill={band} strokeWidth="1.1" />
      <g fill={band} stroke="none"><circle cx="-7" cy="18" r="2.2" /><circle cx="7" cy="18" r="2.2" /><circle cy="-18" r="2.2" /></g>
    </g>
  );
}

function Rabbit({ c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.6" fill={c.paper}>
      <circle cx="-33" cy="-13" r="8" />
      <path d="M-32,0 C-38,-34 -8,-46 12,-34 L22,0 Z" />
      <g className="nn-sway">
        <path d="M12,-58 C-2,-76 -4,-98 4,-100 C13,-98 18,-78 18,-60 Z" />
        <path d="M22,-60 C20,-80 27,-100 35,-98 C41,-92 36,-72 29,-57 Z" />
        <path d="M11,-66 C5,-78 4,-88 6,-91 M27,-66 C28,-78 31,-88 33,-90" stroke={c.pink} strokeWidth="3" />
      </g>
      <ellipse cx="20" cy="-46" rx="17" ry="15" />
      <path d="M2,0 C-6,-20 12,-24 16,-12 M8,0 H34 Q34,-8 24,-8" fill="none" />
      <circle cx="26" cy="-49" r="2" fill={c.ink} />
      <path d="M36,-44 l-4,-2 l1,4 Z" fill={c.pink} strokeWidth="1" />
      <path d="M28,-41 l14,2 M28,-39 l12,6" strokeWidth="0.9" />
    </g>
  );
}

function Grass({ x0, x1, y, c }) {
  return <path d={range(Math.floor((x1 - x0) / 9)).map((i) => `M${x0 + i * 9},${y} l${(i % 3) - 3},-${7 + (i % 4) * 2} M${x0 + i * 9},${y} l4,-${6 + (i % 3) * 2}`).join(' ')} stroke={c.green} strokeWidth="1.5" fill="none" />;
}

function Dawn({ c }) {
  return (
    <g>
      <g className="nn-glow" stroke={c.yellow} strokeWidth="2">
        {range(11).map((i) => <path key={i} d={`M-${i % 2 ? 54 : 50},0 H-${i % 2 ? 64 : 74}`} transform={`rotate(${i * 18})`} />)}
      </g>
      <path d="M-42,0 A42,42 0 0 1 42,0 Z" fill={c.yellow} opacity="0.85" />
    </g>
  );
}

const Cross = ({ c }) => <path d="M-3,0 V-34 H-14 V-40 H-3 V-52 H3 V-40 H14 V-34 H3 V0 Z" fill={c.ink} />;

export default function Pascoa({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <At x={122} y={112} s={1.1}><Dawn c={c} /></At>
          <path d="M0,172 V140 C40,132 80,104 124,104 C170,104 210,140 290,172 Z" fill={c.hill} />
          <At x={122} y={106} s={1.15}><Cross c={c} /></At>
          <Flower x={36} y={150} r={11} color={c.paper} center={c.yellow} stroke={c.ink} />
          <Flower x={64} y={160} r={9} color={c.pink} center={c.yellow} stroke={c.ink} />
          <Flower x={190} y={156} r={10} color={c.paper} center={c.yellow} stroke={c.ink} />
          <Grass x0={4} x1={284} y={172} c={c} />
        </>
      }
      right={
        <>
          <At x={76} y={144} s={0.95} r={-10}><Egg color={c.teal} band={c.yellow} c={c} /></At>
          <At x={170} y={170} s={1.35}><Rabbit c={c} /></At>
          <At x={256} y={134} s={1.3} r={8}><Egg color={c.pink} band={c.paper} c={c} /></At>
          <Grass x0={34} x1={308} y={172} c={c} />
        </>
      }
      strip={
        <>
          <At x={66} y={62} s={0.68}><Dawn c={c} /></At>
          <path d="M-400,96 V88 H-20 C20,84 40,58 66,58 C94,58 120,84 160,88 H760 V96 Z" fill={c.hill} />
          <At x={66} y={59} s={0.72}><Cross c={c} /></At>
          <At x={186} y={95} s={0.85}><Rabbit c={c} /></At>
          <At x={256} y={72} s={0.78} r={-8}><Egg color={c.teal} band={c.yellow} c={c} /></At>
          <At x={304} y={68} s={0.92} r={8}><Egg color={c.pink} band={c.paper} c={c} /></At>
          <Grass x0={-400} x1={760} y={96} c={c} />
        </>
      }
    />
  );
}

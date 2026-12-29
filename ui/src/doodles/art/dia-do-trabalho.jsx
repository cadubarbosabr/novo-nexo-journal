import React from 'react';
import { At, Scene, palette, range } from '../kit';

function Gear({ r, n, color, c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.5" fill={color}>
      {range(n).map((i) => <path key={i} d={`M-5,${-r + 2} L-3.6,${-r - 8} H3.6 L5,${-r + 2} Z`} transform={`rotate(${(i * 360) / n})`} />)}
      <circle r={r} />
      <circle r={r * 0.68} fill="none" opacity="0.5" />
      <circle r={r * 0.3} fill={c.paper} />
    </g>
  );
}

/* Ferramentas em pé, centradas na origem, com cerca de 100 de altura */
const Pencil = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M-7,-38 V30 L0,50 L7,30 V-38 Z" fill={c.yellow} />
    <path d="M-7,30 L0,50 L7,30 Z" fill={c.paper} /><path d="M-2.4,43 L0,50 L2.4,43 Z" fill={c.ink} />
    <path d="M-7,-38 V-50 H7 V-38 Z" fill={c.pink} /><path d="M0,-36 V30" opacity="0.4" />
  </g>
);
const Wrench = ({ c }) => (
  <path
    d="M-6,46 V-16 C-18,-22 -20,-38 -10,-48 V-32 L0,-26 L10,-32 V-48 C20,-38 18,-22 6,-16 V46 Q0,54 -6,46 Z"
    fill={c.teal} stroke={c.ink} strokeWidth="1.5"
  />
);
const Trowel = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M0,-50 L18,-6 Q0,4 -18,-6 Z" fill={c.hill} /><path d="M0,0 V14" strokeWidth="4" />
    <path d="M-5,14 H5 L6,46 Q0,52 -6,46 Z" fill={c.brown} />
  </g>
);
const Spoon = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5" fill={c.orange}>
    <path d="M-3,-12 L-4,48 Q0,53 4,48 L3,-12 Z" /><ellipse cy="-30" rx="13" ry="20" /><ellipse cy="-30" rx="7" ry="13" fill="none" opacity="0.5" />
  </g>
);
const Brush = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M-13,-26 C-12,-42 -2,-44 2,-54 C6,-42 13,-40 13,-26 Z" fill={c.red} />
    <path d="M-13,-26 H13 V-10 H-13 Z" fill={c.hill} /><path d="M-8,-10 H8 L4,48 Q0,53 -4,48 Z" fill={c.brown} />
  </g>
);

export default function DiaDoTrabalho({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <At x={58} y={112}><Gear r={40} n={12} color={c.gold} c={c} /></At>
          <At x={122} y={52}><Gear r={26} n={9} color={c.blue} c={c} /></At>
          <At x={146} y={128} r={14}><Pencil c={c} /></At>
          <At x={192} y={116} r={-8}><Wrench c={c} /></At>
          <At x={240} y={126} r={10} s={0.85}><Spoon c={c} /></At>
        </>
      }
      right={
        <>
          <At x={254} y={112}><Gear r={40} n={12} color={c.red} c={c} /></At>
          <At x={190} y={52}><Gear r={26} n={9} color={c.green} c={c} /></At>
          <At x={164} y={128} r={-14} s={0.95}><Trowel c={c} /></At>
          <At x={118} y={116} r={8}><Brush c={c} /></At>
          <At x={70} y={126} r={-10} s={0.85}><Wrench c={c} /></At>
        </>
      }
      strip={
        <>
          <At x={180} y={54}><Gear r={28} n={12} color={c.gold} c={c} /></At>
          <At x={136} y={76}><Gear r={13} n={8} color={c.blue} c={c} /></At>
          <At x={224} y={30}><Gear r={13} n={8} color={c.red} c={c} /></At>
          <At x={96} y={50} s={0.76} r={-8}><Pencil c={c} /></At>
          <At x={62} y={50} s={0.76} r={8}><Wrench c={c} /></At>
          <At x={26} y={50} s={0.76} r={-10}><Spoon c={c} /></At>
          <At x={260} y={54} s={0.76} r={10}><Brush c={c} /></At>
          <At x={298} y={50} s={0.76} r={-8}><Trowel c={c} /></At>
          <At x={336} y={50} s={0.76} r={10}><Pencil c={c} /></At>
        </>
      }
    />
  );
}

import React from 'react';
import { At, Scene, palette, range } from '../kit';

/** Baobá. Base em y=0. */
const Baobab = ({ c }) => (
  <g>
    <path
      d="M-30,0 C-18,-12 -20,-50 -22,-70 C-32,-82 -46,-86 -60,-88 M30,0 C18,-12 20,-50 22,-70 C32,-82 46,-86 60,-88 M-12,-66 C-16,-84 -26,-98 -34,-104 M12,-66 C16,-84 26,-98 34,-104 M0,-66 V-110"
      fill="none" stroke={c.brown} strokeWidth="7"
    />
    <path d="M-32,0 C-20,-14 -20,-46 -24,-74 L0,-62 L24,-74 C20,-46 20,-14 32,0 Z" fill={c.brown} />
    <path d="M-10,-6 C-6,-24 -8,-40 -10,-54 M8,-4 C6,-24 8,-40 10,-54" fill="none" stroke={c.ink} strokeWidth="1.2" opacity="0.45" />
    <g className="nn-sway" fill={c.green} stroke={c.ink} strokeWidth="1.3">
      {[[-62, -92, 19, 10], [-36, -110, 22, 11], [62, -92, 19, 10], [36, -110, 22, 11], [0, -118, 24, 12]].map(([x, y, a, b]) => <ellipse key={x} cx={x} cy={y} rx={a} ry={b} />)}
    </g>
  </g>
);

/** Atabaque. Base em y=0. */
const Drum = ({ color, band, c }) => (
  <g stroke={c.ink} strokeWidth="1.5">
    <path d="M-24,-88 C-26,-52 -14,-28 -13,0 H13 C14,-28 26,-52 24,-88 Z" fill={color} />
    <path d="M-24.5,-76 L-16,-58 L-8,-76 L0,-58 L8,-76 L16,-58 L24.5,-76" fill="none" strokeWidth="1.3" />
    <path d="M-23,-54 H23 L20,-42 H-20 Z M-14,-14 H14 L13,-4 H-13 Z" fill={band} />
    <ellipse cy="-88" rx="25" ry="7.5" fill={c.paper} />
  </g>
);

/** Faixa de estampa geométrica, inspirada em tecidos africanos, de x0 a x1. */
const Cloth = ({ x0, x1, y, h = 18, c }) => {
  const colors = [c.red, c.yellow, c.green];
  return (
    <g stroke={c.ink} strokeWidth="1.1">
      <path d={`M${x0},${y} H${x1} V${y + h} H${x0} Z`} fill={c.orange} />
      {range(Math.floor((x1 - x0) / h)).map((i) => {
        const x = x0 + i * h;
        return i % 2 ? (
          <g key={i}><path d={`M${x},${y} H${x + h} L${x + h / 2},${y + h / 2} Z`} fill={c.ink} /><path d={`M${x},${y + h} H${x + h} L${x + h / 2},${y + h / 2} Z`} fill={c.yellow} /></g>
        ) : (
          <path key={i} d={`M${x + h / 2},${y} L${x + h},${y + h / 2} L${x + h / 2},${y + h} L${x},${y + h / 2} Z`} fill={colors[(i / 2) % 3]} />
        );
      })}
    </g>
  );
};

const Sun = ({ x, y, r, c }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill={c.yellow} />
    <circle className="nn-glow" r={r * 1.18} fill="none" stroke={c.orange} strokeWidth="2" strokeDasharray="1 7" />
  </g>
);

export default function ConscienciaNegra({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <Sun x={180} y={96} r={40} c={c} />
          <path d="M0,152 V140 Q130,126 288,152 Z" fill={c.hill} />
          <At x={106} y={150} s={1.1}><Baobab c={c} /></At>
          <Cloth x0={0} x1={288} y={152} c={c} />
        </>
      }
      right={
        <>
          <Sun x={208} y={72} r={52} c={c} />
          <At x={148} y={152} s={1.08}><Drum color={c.red} band={c.yellow} c={c} /></At>
          <At x={266} y={152} s={1.0}><Drum color={c.green} band={c.orange} c={c} /></At>
          <At x={208} y={152} s={1.36}><Drum color={c.brown} band={c.teal} c={c} /></At>
          <Cloth x0={24} x1={312} y={152} c={c} />
        </>
      }
      strip={
        <>
          <Sun x={180} y={50} r={34} c={c} />
          <path d="M-400,84 V80 Q180,66 760,80 V84 Z" fill={c.hill} />
          <At x={92} y={83} s={0.62}><Baobab c={c} /></At>
          <At x={232} y={83} s={0.66}><Drum color={c.red} band={c.yellow} c={c} /></At>
          <At x={306} y={83} s={0.62}><Drum color={c.green} band={c.orange} c={c} /></At>
          <At x={269} y={83} s={0.8}><Drum color={c.brown} band={c.teal} c={c} /></At>
          <Cloth x0={-396} x1={756} y={83} h={12} c={c} />
        </>
      }
    />
  );
}

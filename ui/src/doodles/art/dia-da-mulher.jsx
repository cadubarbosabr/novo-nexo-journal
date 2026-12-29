import React from 'react';
import { Flower, Leaf, Scene, palette, range } from '../kit';

/** Flor com caule e haste cruzada: forma o símbolo feminino. `h` é a altura do caule. */
function Venus({ x, y, h, r, color, c, delay = 0 }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <g className="nn-sway" style={{ animationDelay: `${delay}s` }}>
        <path d={`M0,0 V${-h}`} stroke={c.green} strokeWidth="3.4" />
        <Leaf y={-h * 0.45} r={-14} l={r * 0.95} color={c.green} />
        <Leaf y={-h * 0.45} r={194} l={r * 0.95} color={c.green} />
        <circle cy={-h - r} r={r * 1.02} fill="none" stroke={color} strokeWidth="2.6" />
        <Flower y={-h - r} r={r * 0.92} n={10} color={color} center={c.yellow} stroke={c.paper} />
      </g>
    </g>
  );
}

/** Ramo de mimosa, a flor tradicional da data. */
function Mimosa({ x, y, s = 1, flip = 1, c }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s * flip} ${s})`}>
      <path d="M0,0 C4,-30 16,-60 44,-84" fill="none" stroke={c.green} strokeWidth="2.2" />
      {range(6).map((i) => <Leaf key={i} x={2 + i * i * 0.9} y={-12 - i * 11} r={i % 2 ? 200 : -10} l={20} color={c.green} />)}
      {[[44, -84], [32, -80], [40, -70], [24, -68], [32, -60], [14, -54], [24, -48], [52, -76], [8, -42], [54, -90]].map(([a, b], i) => (
        <circle key={i} cx={a} cy={b} r={i % 3 ? 5.6 : 7} fill={c.yellow} stroke={c.paper} strokeWidth="1" />
      ))}
    </g>
  );
}

export default function DiaDaMulher({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <Mimosa x={196} y={172} s={1.1} c={c} />
          <Venus x={40} y={172} h={62} r={20} color={c.pink} c={c} />
          <Venus x={104} y={172} h={92} r={29} color={c.purple} c={c} delay={-2} />
          <Venus x={168} y={172} h={52} r={18} color={c.orange} c={c} delay={-3} />
        </>
      }
      right={
        <>
          <Mimosa x={112} y={172} s={1.1} flip={-1} c={c} />
          <Venus x={142} y={172} h={54} r={18} color={c.teal} c={c} delay={-1} />
          <Venus x={206} y={172} h={90} r={30} color={c.pink} c={c} delay={-2.5} />
          <Venus x={272} y={172} h={62} r={20} color={c.purple} c={c} />
        </>
      }
      strip={
        <>
          <Mimosa x={92} y={96} s={0.86} flip={-1} c={c} />
          <Mimosa x={268} y={96} s={0.86} c={c} />
          <Venus x={118} y={96} h={32} r={12} color={c.orange} c={c} />
          <Venus x={148} y={96} h={42} r={15} color={c.pink} c={c} delay={-2} />
          <Venus x={184} y={96} h={50} r={18} color={c.purple} c={c} delay={-1} />
          <Venus x={222} y={96} h={40} r={15} color={c.teal} c={c} delay={-3} />
          <Venus x={252} y={96} h={30} r={12} color={c.pink} c={c} />
        </>
      }
    />
  );
}

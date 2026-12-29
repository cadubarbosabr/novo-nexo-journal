import React from 'react';
import { At, Confetti, Scene, palette, range } from '../kit';

function Mask({ c }) {
  const colors = [c.pink, c.yellow, c.teal, c.orange, c.teal, c.yellow, c.pink];
  return (
    <g stroke={c.ink} strokeWidth="1.5">
      <g className="nn-sway">
        {colors.map((color, i) => (
          <g key={i} transform={`translate(0 -8) rotate(${(i - 3) * 21})`}>
            <path d="M0,0 C-15,-26 -13,-56 0,-72 C13,-56 15,-26 0,0 Z" fill={color} />
            <path d="M0,-6 V-60" fill="none" opacity="0.5" strokeWidth="1" />
          </g>
        ))}
      </g>
      <path d="M-52,-14 C-32,-28 -12,-22 0,-11 C12,-22 32,-28 52,-14 C54,10 36,27 18,22 C8,19 5,11 0,9 C-5,11 -8,19 -18,22 C-36,27 -54,10 -52,-14 Z" fill={c.purple} />
      <path d="M-38,1 Q-25,-12 -11,3 Q-25,12 -38,1 Z M38,1 Q25,-12 11,3 Q25,12 38,1 Z" fill={c.paper} />
      <g fill={c.yellow} stroke="none">
        {[[-42, -11], [-30, -15], [-17, -13], [17, -13], [30, -15], [42, -11], [0, -2]].map(([x, y]) => <circle key={x} cx={x} cy={y} r="2.2" />)}
      </g>
    </g>
  );
}

function Tambourine({ c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.5">
      <circle r="36" fill={c.orange} />
      <circle r="28" fill={c.paper} />
      {range(6).map((i) => (
        <g key={i} transform={`rotate(${i * 60 + 30}) translate(32 0)`}>
          <ellipse rx="3.4" ry="7.5" fill={c.yellow} />
          <path d="M0,-7 V7" strokeWidth="1" />
        </g>
      ))}
      <path d="M-16,8 Q0,18 16,8" fill="none" opacity="0.4" />
    </g>
  );
}

const Streamer = ({ d, color }) => <path d={d} fill="none" stroke={color} strokeWidth="3.4" />;

export default function Carnaval({ side, darkMode }) {
  const c = palette(darkMode);
  const colors = [c.pink, c.teal, c.yellow, c.purple, c.orange, c.green];
  return (
    <Scene
      side={side}
      left={
        <>
          <Streamer d="M0,24 q14,-16 24,0 t24,0 t24,0" color={c.teal} />
          <Streamer d="M200,150 q10,-18 20,0 t20,0 t20,0 t20,0" color={c.orange} />
          <Confetti x0={6} x1={290} y0={12} y1={164} n={46} colors={colors} />
          <At x={122} y={126} s={1.25}><Mask c={c} /></At>
        </>
      }
      right={
        <>
          <Streamer d="M206,16 q13,-16 26,0 t26,0 t26,0 t26,0" color={c.pink} />
          <Streamer d="M40,154 q10,-16 20,0 t20,0 t20,0" color={c.purple} />
          <Confetti x0={20} x1={306} y0={10} y1={164} n={46} colors={colors} />
          <At x={204} y={100} s={1.5} r={-14}><Tambourine c={c} /></At>
        </>
      }
      strip={
        <>
          <Confetti x0={-200} x1={560} y0={4} y1={92} n={96} colors={colors} />
          <Streamer d="M0,70 q9,-15 18,0 t18,0 t18,0" color={c.teal} />
          <At x={180} y={74} s={0.82}><Mask c={c} /></At>
          <At x={298} y={52} s={0.88} r={-14}><Tambourine c={c} /></At>
          <At x={66} y={40} s={0.6} r={12}><Tambourine c={c} /></At>
        </>
      }
    />
  );
}

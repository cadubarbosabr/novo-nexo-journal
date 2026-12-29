import React from 'react';
import { At, Leaf, Scene, Star, palette, range } from '../kit';

/** Coroa de louros aberta, com o ano no centro. */
const Laurel = ({ c }) => (
  <g>
    {[1, -1].map((f) => (
      <g key={f} transform={`scale(${f} 1)`}>
        <path d="M4,52 A54,54 0 0 0 30,-45" fill="none" stroke={c.green} strokeWidth="2.2" />
        {range(9).map((i) => {
          const a = ((78 - i * 15) * Math.PI) / 180;
          const [x, y] = [Math.cos(a) * 53, Math.sin(a) * 53];
          const t = -90 + 78 - i * 15;
          return <g key={i}><Leaf x={x} y={y} r={t + 34} l={19} color={c.green} /><Leaf x={x} y={y} r={t - 34} l={16} color={c.green} /></g>;
        })}
      </g>
    ))}
    <path d="M-12,60 L0,51 L12,60 M-9,46 L9,57 M9,46 L-9,57" fill="none" stroke={c.red} strokeWidth="3" />
    <Star y={-22} r={9} color={c.yellow} stroke={c.ink} strokeWidth="1.2" />
    <text y="16" textAnchor="middle" fontSize="27" fontWeight="700" letterSpacing="1" fill={c.ink} style={{ fontFamily: 'var(--font-display)' }}>1889</text>
  </g>
);

/** Globo da bandeira: céu azul com o Cruzeiro do Sul e a faixa. */
const Sky = ({ c }) => (
  <g>
    <path d="M0,-66 L98,0 L0,66 L-98,0 Z" fill={c.yellow} stroke={c.ink} strokeWidth="1.6" />
    <circle r="46" fill="#1f4f8a" stroke={c.ink} strokeWidth="1.6" />
    <path d="M-44,-15 Q4,-24 44,14" fill="none" stroke="#faf6ee" strokeWidth="8" strokeLinecap="butt" />
    <g className="nn-glow" fill="#faf6ee">
      {[[0, 2, 3.6], [0, 37, 4.4], [-13, 17, 3.8], [12, 14, 3.4], [6, 22, 2.2], [-28, 10, 2.6], [-24, 26, 2.8], [26, 26, 3], [30, 16, 0], [18, 34, 2.2], [14, -30, 3.6]].map(([x, y, r]) => <Star key={`${x}${y}`} x={x} y={y} r={r} color="#faf6ee" />)}
    </g>
  </g>
);

const Stars = ({ pts, c }) => pts.map(([x, y, r]) => <Star key={`${x}${y}`} x={x} y={y} r={r} color={c.yellow} />);

export default function ProclamacaoDaRepublica({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <At x={116} y={94} s={1.12}><Laurel c={c} /></At>
          <Stars c={c} pts={[[22, 44, 6], [30, 128, 4], [212, 48, 6], [236, 92, 4], [206, 136, 5]]} />
        </>
      }
      right={
        <>
          <At x={196} y={92} s={1.12}><Sky c={c} /></At>
          <Stars c={c} pts={[[100, 40, 5], [76, 96, 4], [106, 146, 6], [292, 40, 6], [286, 142, 4]]} />
        </>
      }
      strip={
        <>
          <At x={112} y={45} s={0.68}><Laurel c={c} /></At>
          <At x={256} y={48} s={0.68}><Sky c={c} /></At>
          <Stars c={c} pts={[[-60, 30, 5], [-20, 66, 4], [28, 28, 5], [42, 70, 4], [182, 24, 4], [184, 74, 5], [336, 26, 5], [342, 72, 4], [392, 40, 4], [430, 70, 5]]} />
        </>
      }
    />
  );
}

import React from 'react';
import { Heart, Kite, PaperBoat, Scene, Sea, palette } from '../kit';

export default function DiaDosPais({ side, darkMode }) {
  const c = palette(darkMode);
  const sun = (x, y, r) => <circle className="nn-glow" cx={x} cy={y} r={r} fill={c.yellow} />;
  return (
    <Scene
      side={side}
      left={
        <>
          {sun(248, 58, 20)}
          <PaperBoat x={86} y={154} scale={1.4} c={c} />
          <PaperBoat x={208} y={154} scale={0.68} c={c} />
          <Heart x={166} y={92} s={0.8} color={c.red} />
          <Sea x0={0} x1={270} y={154} color={c.blue} />
        </>
      }
      right={
        <>
          <path d="M80,172 C140,136 230,128 312,150 V172 Z" fill={c.hill} />
          <path d="M196,146 Q170,110 214,78" fill="none" stroke={c.ink} strokeWidth="1" strokeDasharray="4 3" />
          <Kite x={232} y={52} s={1.15} a={c.red} b={c.yellow} c={c} />
          <Kite x={120} y={66} s={0.68} r={-14} a={c.teal} b={c.orange} c={c} />
          <Heart x={176} y={40} s={0.6} r={10} color={c.pink} />
          <Sea x0={40} x1={300} y={156} color={c.blue} />
        </>
      }
      strip={
        <>
          {sun(40, 32, 14)}
          <PaperBoat x={150} y={80} scale={1.05} c={c} />
          <PaperBoat x={246} y={80} scale={0.56} c={c} />
          <Heart x={212} y={42} s={0.62} color={c.red} />
          <Kite x={316} y={26} s={0.56} a={c.red} b={c.yellow} c={c} />
          <Sea x0={-400} x1={760} y={80} color={c.blue} />
        </>
      }
    />
  );
}

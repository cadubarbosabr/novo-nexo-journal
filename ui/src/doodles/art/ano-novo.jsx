import React from 'react';
import { Firework, PaperBoat, Scene, Sea, palette } from '../kit';

/** Rastro do foguete subindo do horizonte até o fogo. */
function Trail({ d, color }) {
  return <path d={d} fill="none" stroke={color} strokeWidth="1.1" strokeDasharray="1 5" />;
}

export default function AnoNovo({ side, date, darkMode }) {
  const c = palette(darkMode);
  // Em dezembro o barco já traz o ano que vai chegar
  const year = Number(date.slice(0, 4)) + (date.slice(5, 7) === '12' ? 1 : 0);

  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,150 V116 C22,98 40,96 60,112 C76,84 98,70 116,92 C130,108 142,128 176,134 C206,139 226,146 240,150 Z" fill={c.hill} />
          <Trail d="M78,104 Q74,88 72,66" color={c.gold} />
          <Trail d="M178,134 Q174,96 166,74" color={c.red} />
          <Trail d="M246,146 Q250,124 246,108" color={c.green} />
          <Firework x={72} y={46} r={38} color={c.gold} rays={20} />
          <Firework x={166} y={54} r={30} color={c.red} delay={-1.4} />
          <Firework x={246} y={90} r={20} color={c.green} rays={12} delay={-2.6} />
          <Sea x0={0} x1={270} y={152} color={c.blue} />
        </>
      }
      right={
        <>
          <Trail d="M60,146 Q58,116 64,96" color={c.blue} />
          <Trail d="M268,144 Q270,90 262,66" color={c.gold} />
          <Firework x={64} y={78} r={20} color={c.blue} rays={12} delay={-0.8} />
          <Firework x={136} y={36} r={28} color={c.green} delay={-3.2} />
          <Firework x={262} y={44} r={36} color={c.gold} rays={20} delay={-2} />
          <PaperBoat x={186} y={152} scale={1.05} label={year} c={c} />
          <Sea x0={44} x1={300} y={154} color={c.blue} />
        </>
      }
      strip={
        <>
          <Trail d="M50,78 Q48,64 52,52" color={c.gold} />
          <Trail d="M310,78 Q314,64 308,52" color={c.red} />
          <Firework x={52} y={34} r={28} color={c.gold} />
          <Firework x={106} y={52} r={16} color={c.green} rays={12} delay={-2.4} />
          <Firework x={254} y={50} r={16} color={c.blue} rays={12} delay={-1.2} />
          <Firework x={308} y={34} r={28} color={c.red} delay={-3} />
          <PaperBoat x={180} y={78} scale={0.88} label={year} c={c} />
          <Sea x0={-400} x1={760} y={80} color={c.blue} />
        </>
      }
    />
  );
}

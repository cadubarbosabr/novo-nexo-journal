import React from 'react';
import { At, Bunting, Kite, Scene, Star, palette, range } from '../kit';

/** Bandeira do Brasil simplificada, no mastro, com as cores fixas nos 2 temas. Base em y=0. */
const BrazilFlag = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.6">
    <path d="M0,0 V-128" strokeWidth="3" /><circle cy="-130" r="3.2" fill={c.gold} />
    <path d="M2,-124 C30,-134 58,-114 104,-124 V-56 C58,-46 30,-66 2,-56 Z" fill="#1b6352" />
    <path d="M53,-117 L95,-90 L53,-63 L11,-90 Z" fill="#dba52c" stroke="none" />
    <circle cx="53" cy="-90" r="16" fill="#184e77" stroke="none" />
    <path d="M38,-95 Q54,-98 68,-85" fill="none" stroke="#faf6ee" strokeWidth="3.4" />
    {[[46, -85], [54, -82], [50, -78], [59, -79], [43, -80]].map(([x, y]) => <circle key={x} cx={x} cy={y} r="1.1" fill="#faf6ee" stroke="none" />)}
  </g>
);

const Palm = ({ x, y, s, c }) => (
  <At x={x} y={y} s={s}>
    <path d="M-3,0 C-1,-34 -1,-60 2,-92 H6 C5,-60 5,-34 7,0 Z" fill={c.brown} stroke={c.ink} strokeWidth="1.2" />
    <g className="nn-sway" transform="translate(4 -92)">
      {[-172, -140, -112, -68, -40, -8, 20, 160].map((r) => (
        <path key={r} d="M0,0 Q20,-12 42,6 Q20,2 0,0 Z" transform={`rotate(${r}) scale(1 ${Math.abs(r) > 90 ? -1 : 1})`} fill={c.green} stroke={c.ink} strokeWidth="1" />
      ))}
    </g>
  </At>
);

export default function Independencia({ side, darkMode }) {
  const c = palette(darkMode);
  const colors = [c.green, c.yellow, c.blue];
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,172 V136 C40,118 86,116 130,134 C180,152 230,152 292,172 Z" fill={c.hill} />
          <Palm x={30} y={146} s={1.15} c={c} /><Palm x={68} y={144} s={0.8} c={c} />
          <At x={122} y={156} s={1.08}><g className="nn-sway"><BrazilFlag c={c} /></g></At>
          <path d="M0,166 C50,152 90,170 140,162 S230,160 280,170" fill="none" stroke={c.blue} strokeWidth="4" />
          <path d="M20,160 C60,150 96,164 140,156" fill="none" stroke={c.blue} strokeWidth="1.4" opacity="0.6" />
        </>
      }
      right={
        <>
          <Bunting x0={60} x1={318} y={14} sag={12} n={11} colors={colors} stroke={c.ink} triangle />
          <path d="M20,172 C90,152 140,128 200,132 C250,136 280,128 312,120 V172 Z" fill={c.hill} />
          <Kite x={142} y={72} s={0.95} a={c.green} b={c.yellow} c={c} />
          <Palm x={222} y={146} s={0.8} c={c} /><Palm x={272} y={140} s={1} c={c} />
          <path d="M40,169 C100,156 150,170 200,160 S280,158 312,164" fill="none" stroke={c.blue} strokeWidth="4" />
        </>
      }
      strip={
        <>
          <path d="M-400,96 V84 Q-100,66 60,80 T360,78 T760,84 V96 Z" fill={c.hill} />
          <At x={148} y={88} s={0.66}><BrazilFlag c={c} /></At>
          {range(4).map((i) => <Palm key={i} x={[-60, 46, 82, 292][i]} y={86} s={[0.7, 0.72, 0.52, 0.72][i]} c={c} />)}
          <Palm x={420} y={86} s={0.7} c={c} />
          <Kite x={254} y={30} s={0.55} a={c.green} b={c.yellow} c={c} />
          <Star x={118} y={22} r={5} color={c.yellow} /><Star x={326} y={16} r={4} color={c.yellow} />
          <path d="M-400,92 C-100,84 60,98 180,90 S500,86 760,92" fill="none" stroke={c.blue} strokeWidth="3.4" />
        </>
      }
    />
  );
}

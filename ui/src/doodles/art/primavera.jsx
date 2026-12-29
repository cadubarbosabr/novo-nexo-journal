import React from 'react';
import { At, Flower, Leaf, Scene, palette, range } from '../kit';

/** Ipê-amarelo florido. Base em y=0. */
const Ipe = ({ c }) => (
  <g>
    <path d="M-9,0 C-5,-24 -6,-40 -4,-54 L-34,-86 M-4,-50 L6,-96 M-2,-44 L38,-82 M9,0 C5,-24 6,-36 2,-54" fill="none" stroke={c.brown} strokeWidth="5" />
    <path d="M-9,0 C-5,-24 -5,-40 -4,-54 H3 C4,-36 5,-24 9,0 Z" fill={c.brown} />
    <g className="nn-sway">
      {range(44).map((i) => {
        const d = Math.sqrt((i + 0.5) / 44);
        const a = i * 2.4;
        return <circle key={i} cx={Math.cos(a) * d * 58} cy={-96 + Math.sin(a) * d * 34} r={9} fill={c.yellow} stroke={c.gold} strokeWidth="0.9" />;
      })}
    </g>
    {[[-46, -34], [-30, -14], [28, -28], [48, -46], [38, -8], [-54, -4]].map(([x, y]) => <circle key={x} cx={x} cy={y} r="3" fill={c.yellow} />)}
  </g>
);

const Butterfly = ({ x, y, s = 1, r = 0, color, c }) => (
  <At x={x} y={y} s={s} r={r}>
    <g className="nn-float" stroke={c.ink} strokeWidth="1.3" fill={color}>
      <path d="M0,0 C-8,-20 -28,-18 -24,-4 C-22,4 -10,4 0,0 C-14,4 -18,16 -8,18 C-2,18 0,8 0,0 C8,-20 28,-18 24,-4 C22,4 10,4 0,0 C14,4 18,16 8,18 C2,18 0,8 0,0 Z" />
      <path d="M0,-6 V12 M0,-6 l-5,-8 M0,-6 l5,-8" strokeWidth="2" />
    </g>
  </At>
);

/** Beija-flor de bico para a esquerda. */
const Hummingbird = ({ c }) => (
  <g className="nn-float" stroke={c.ink} strokeWidth="1.4">
    <path d="M-52,2 L-20,-3" strokeWidth="2" />
    <path d="M26,14 L56,20 L46,30 L58,40 L22,24 Z" fill={c.blue} />
    <path d="M-22,-4 C-20,-16 -4,-16 0,-6 C16,-4 30,8 30,22 C14,28 -6,22 -10,8 C-18,6 -22,2 -22,-4 Z" fill={c.green} />
    <path d="M4,0 C2,-26 18,-44 38,-48 C38,-30 30,-8 14,8 Z" fill={c.teal} />
    <circle cx="-13" cy="-6" r="1.9" fill={c.ink} />
  </g>
);

const Stem = ({ x, y, h, r, color, center, c }) => (
  <g>
    <path d={`M${x},${y} V${y - h}`} stroke={c.green} strokeWidth="2.4" />
    <Leaf x={x} y={y - h * 0.3} r={-30} l={r} color={c.green} /><Leaf x={x} y={y - h * 0.45} r={210} l={r} color={c.green} />
    <Flower x={x} y={y - h} r={r} color={color} center={center} stroke={c.paper} />
  </g>
);

export default function Primavera({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,172 V160 Q130,144 286,172 Z" fill={c.hill} />
          <At x={84} y={160} s={1.12}><Ipe c={c} /></At>
          <Stem x={176} y={164} h={44} r={16} color={c.pink} center={c.yellow} c={c} />
          <Stem x={208} y={166} h={64} r={20} color={c.orange} center={c.yellow} c={c} />
          <Stem x={242} y={168} h={36} r={14} color={c.purple} center={c.yellow} c={c} />
          <Butterfly x={176} y={56} s={0.8} r={-16} color={c.pink} c={c} />
        </>
      }
      right={
        <>
          <path d="M26,172 Q180,144 312,160 V172 Z" fill={c.hill} />
          <Stem x={118} y={166} h={84} r={25} color={c.red} center={c.yellow} c={c} />
          <At x={206} y={62} s={1.2}><Hummingbird c={c} /></At>
          <Stem x={76} y={168} h={42} r={16} color={c.purple} center={c.yellow} c={c} />
          <Stem x={162} y={162} h={38} r={16} color={c.pink} center={c.yellow} c={c} />
          <Stem x={250} y={162} h={36} r={18} color={c.orange} center={c.yellow} c={c} />
          <Stem x={288} y={164} h={58} r={19} color={c.pink} center={c.yellow} c={c} />
          <Butterfly x={72} y={62} s={0.72} r={14} color={c.yellow} c={c} />
        </>
      }
      strip={
        <>
          <path d="M-400,96 V90 Q180,80 760,90 V96 Z" fill={c.hill} />
          <At x={66} y={90} s={0.66}><Ipe c={c} /></At>
          <Butterfly x={136} y={30} s={0.58} r={-14} color={c.pink} c={c} />
          <Stem x={134} y={90} h={24} r={11} color={c.purple} center={c.yellow} c={c} />
          <Stem x={166} y={90} h={48} r={16} color={c.red} center={c.yellow} c={c} />
          <At x={220} y={38} s={0.72}><Hummingbird c={c} /></At>
          <Stem x={200} y={90} h={20} r={11} color={c.orange} center={c.yellow} c={c} />
          <Stem x={288} y={90} h={34} r={14} color={c.pink} center={c.yellow} c={c} />
          <Stem x={322} y={90} h={52} r={16} color={c.orange} center={c.yellow} c={c} />
          <Stem x={350} y={90} h={26} r={11} color={c.purple} center={c.yellow} c={c} />
        </>
      }
    />
  );
}

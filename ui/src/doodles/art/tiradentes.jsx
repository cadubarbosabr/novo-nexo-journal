import React from 'react';
import { At, Scene, palette } from '../kit';

/** Igreja barroca mineira, com 2 torres. Base em y=0. */
function Church({ c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.5" fill={c.paper}>
      <path d="M-24,0 V-50 Q-14,-54 -10,-64 Q0,-74 10,-64 Q14,-54 24,-50 V0 Z" />
      {[-34, 34].map((x) => (
        <g key={x} transform={`translate(${x} 0)`}>
          <path d="M-11,0 V-66 H11 V0 Z" />
          <path d="M-13,-66 H13 Q10,-80 0,-88 Q-10,-80 -13,-66 Z" fill={c.red} />
          <path d="M-4,-46 V-54 Q0,-60 4,-54 V-46 Z" fill={c.blue} />
          <path d="M0,-88 V-95 M-3,-92 H3" />
        </g>
      ))}
      <path d="M-7,0 V-20 Q0,-28 7,-20 V0 Z" fill={c.brown} />
      <circle cy="-44" r="6" fill={c.blue} />
      <path d="M-18,-22 V-32 H-12 V-22 Z M12,-22 V-32 H18 V-22 Z" fill={c.blue} />
      <path d="M0,-70 V-82 M-4,-78 H4" strokeWidth="2" />
    </g>
  );
}

/** Casario colonial geminado, de `n` casas. */
function Houses({ c, colors }) {
  return colors.map((color, i) => (
    <g key={i} transform={`translate(${i * 26} ${(i % 2) * 2})`} stroke={c.ink} strokeWidth="1.3">
      <path d="M0,2 V-22 H26 V2 Z" fill={c.paper} />
      <path d="M-2,-22 L4,-33 H22 L28,-22 Z" fill={c.orange} />
      <path d="M5,2 V-13 H11 V2 Z M16,-6 V-14 H22 V-6 Z" fill={color} />
    </g>
  ));
}

/** Bandeira dos inconfidentes, com o triângulo vermelho. Mastro em x=0. */
function Flag({ c }) {
  return (
    <g stroke={c.ink} strokeWidth="1.6">
      <path d="M0,0 V-122" strokeWidth="3" />
      <circle cy="-124" r="3" fill={c.gold} />
      <path d="M2,-118 C26,-128 46,-106 88,-116 V-58 C46,-48 26,-70 2,-60 Z" fill={c.paper} />
      <path d="M45,-105 L65,-71 H25 Z" fill={c.red} stroke="none" />
    </g>
  );
}

export default function Tiradentes({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,172 V104 L34,74 L62,96 L108,52 L146,90 L176,72 L226,124 L300,172 Z" fill={c.hill} />
          <path d="M0,172 V150 C60,132 150,136 290,172 Z" fill={c.green} opacity="0.85" />
          <At x={96} y={148} s={1.05}><Church c={c} /></At>
          <At x={158} y={154}><Houses c={c} colors={[c.blue, c.green, c.red]} /></At>
          <At x={2} y={152}><Houses c={c} colors={[c.yellow, c.blue]} /></At>
        </>
      }
      right={
        <>
          <path d="M20,172 L84,122 L116,140 L170,84 L212,118 L246,92 L312,140 V172 Z" fill={c.hill} />
          <path d="M20,172 C130,136 220,140 312,152 V172 Z" fill={c.green} opacity="0.85" />
          <At x={156} y={156} s={1.12}><g className="nn-sway"><Flag c={c} /></g></At>
          <At x={74} y={164}><Houses c={c} colors={[c.red, c.blue]} /></At>
        </>
      }
      strip={
        <>
          <path d="M-400,96 V70 L-120,40 L-30,62 L30,30 L78,58 L130,24 L186,56 L240,28 L300,60 L352,36 L470,66 L760,50 V96 Z" fill={c.hill} />
          <path d="M-400,96 V86 Q180,72 760,86 V96 Z" fill={c.green} opacity="0.85" />
          <At x={110} y={84} s={0.78}><Church c={c} /></At>
          <At x={12} y={85} s={0.9}><Houses c={c} colors={[c.yellow, c.blue]} /></At>
          <At x={154} y={83} s={0.9}><Houses c={c} colors={[c.blue, c.green, c.red]} /></At>
          <At x={262} y={86} s={0.66}><Flag c={c} /></At>
        </>
      }
    />
  );
}

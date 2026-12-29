import React from 'react';
import { At, Heart, Scene, palette } from '../kit';

/** Passarinho pousado, olhando para a direita. Pés em y=0. */
const Bird = ({ color, wing, c }) => (
  <g stroke={c.ink} strokeWidth="1.6">
    <path d="M-4,-4 V2 M4,-4 V2" />
    <path d="M-20,-12 L-44,6 L-34,-20 Z" fill={wing} />
    <path d="M24,-40 C24,-54 2,-58 -4,-42 C-8,-32 -30,-28 -26,-12 C-20,0 14,0 20,-16 C24,-26 24,-32 24,-40 Z" fill={color} />
    <path d="M-20,-16 C-12,-30 4,-26 8,-14 C-2,-6 -14,-6 -20,-16 Z" fill={wing} />
    <path d="M23,-44 L35,-39 L23,-35 Z" fill={c.yellow} /><circle cx="13" cy="-43" r="2.1" fill={c.ink} />
  </g>
);

const Couple = ({ c }) => (
  <>
    <At x={-37}><Bird color={c.blue} wing={c.teal} c={c} /></At>
    <g transform="translate(37 0) scale(-1 1)"><Bird color={c.red} wing={c.orange} c={c} /></g>
    <g className="nn-float"><Heart y={-66} s={1.15} color={c.pink} /></g>
  </>
);

/** Carta aberta com um coração saindo. Base em y=0. */
const Letter = ({ c }) => (
  <g stroke={c.ink} strokeWidth="1.6">
    <path d="M-54,-54 L0,-92 L54,-54 V0 H-54 Z" fill={c.hill} />
    <g className="nn-float"><path d="M-40,-78 H40 V-10 H-40 Z" fill={c.paper} /><Heart y={-56} s={1.3} color={c.red} /><path d="M-24,-34 H24" opacity="0.5" /></g>
    <path d="M-54,-54 L0,-16 L54,-54 V0 H-54 Z" fill={c.paper} />
    <path d="M-54,0 L-10,-24 M54,0 L10,-24" fill="none" />
  </g>
);

export default function DiaDosNamorados({ side, darkMode }) {
  const c = palette(darkMode);
  return (
    <Scene
      side={side}
      left={
        <>
          <path d="M0,134 Q130,160 290,128" fill="none" stroke={c.ink} strokeWidth="2" />
          <At x={122} y={144} s={1.3}><Couple c={c} /></At>
          <Heart x={218} y={68} s={0.7} r={14} color={c.red} /><Heart x={244} y={96} s={0.5} r={-8} color={c.pink} /><Heart x={24} y={72} s={0.6} r={-14} color={c.pink} />
        </>
      }
      right={
        <>
          <At x={210} y={168} s={1.32}><Letter c={c} /></At>
          <Heart x={112} y={52} s={1.05} r={-14} color={c.pink} /><Heart x={86} y={100} s={0.65} r={10} color={c.red} /><Heart x={120} y={124} s={0.5} color={c.orange} /><Heart x={292} y={34} s={0.6} r={14} color={c.pink} />
        </>
      }
      strip={
        <>
          <path d="M-400,70 Q180,104 760,70" fill="none" stroke={c.ink} strokeWidth="1.8" />
          <At x={136} y={87} s={0.98}><Couple c={c} /></At>
          <At x={278} y={92} s={0.82}><Letter c={c} /></At>
          <Heart x={44} y={40} s={0.7} r={-12} color={c.red} /><Heart x={22} y={58} s={0.45} r={10} color={c.pink} /><Heart x={212} y={36} s={0.6} r={12} color={c.orange} /><Heart x={344} y={34} s={0.6} r={12} color={c.pink} />
        </>
      }
    />
  );
}

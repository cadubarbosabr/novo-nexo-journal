import React from 'react';
import { BookOpen, Sparkles } from 'lucide-react';

const DARK_ACCENTS = {
  '#5e2c6d': '#c394d6',
  '#8b1e24': '#ee7b82',
  '#9a2658': '#e07aa6',
  '#935a12': '#e7b05f',
  '#1b6352': '#4fd1a5',
};

function getLiturgicalColorStyle(colorName) {
  const key = String(colorName || '').toLowerCase();
  if (key.includes('roxo') || key.includes('violeta')) {
    return { accent: '#5e2c6d', bg: 'rgba(94, 44, 109, 0.1)', label: 'Roxo' };
  }
  if (key.includes('vermelh')) {
    return { accent: '#8b1e24', bg: 'rgba(139, 30, 36, 0.1)', label: 'Vermelho' };
  }
  if (key.includes('rosa')) {
    return { accent: '#9a2658', bg: 'rgba(154, 38, 88, 0.1)', label: 'Rosa' };
  }
  if (key.includes('branc') || key.includes('dourad')) {
    return { accent: '#935a12', bg: 'rgba(147, 90, 18, 0.1)', label: 'Branco' };
  }
  if (key.includes('verd')) {
    return { accent: '#1b6352', bg: 'rgba(27, 99, 82, 0.1)', label: 'Verde' };
  }
  return { accent: '#5e2c6d', bg: 'rgba(94, 44, 109, 0.08)', label: colorName || 'Liturgia' };
}

/**
 * Folhinha Católica tradicional inspirada na clássica Folhinha do Sagrado Coração de Jesus:
 * estampa superior devocional com ilhós de parede + bloco diário destacável com
 * cor litúrgica, Santo do Dia, Leituras da Missa, Oração Coleta e Fase da Lua.
 */
export default function FolhinhaCatolica({ data, darkMode = false }) {
  if (!data || (!data.celebration && !data.saint_title && !data.readings?.length)) {
    return null;
  }

  const lit = getLiturgicalColorStyle(data.liturgical_color);
  if (darkMode) lit.accent = DARK_ACCENTS[lit.accent] || lit.accent;

  return (
    <aside
      aria-label="Folhinha Católica do dia"
      className="w-full max-w-[360px] mx-auto lg:mx-0 lg:w-[340px] shrink-0 select-text"
    >
      <div className="bg-[#faf6ee] border-2 border-[#5e2c6d] shadow-md overflow-hidden">
        {/* Estampa superior tradicional da folhinha física */}
        <div
          className="relative px-4 pt-5 pb-4 text-center border-b-2 border-[#c9a252]"
          style={{
            backgroundImage: 'linear-gradient(180deg, #5b1d26 0%, #3d1219 100%)',
          }}
        >
          {/* Furo / ilhós metálico de parede */}
          <span
            aria-hidden="true"
            className="mx-auto mb-2.5 flex items-center justify-center w-4 h-4 rounded-full border-2 border-[#c9a252] bg-[#f5f0e6]"
          />

          {/* Cruz devocional minimalista em SVG */}
          <svg
            viewBox="0 0 36 36"
            className="w-7 h-7 mx-auto mb-1.5 text-[#e6c473]"
            aria-hidden="true"
            fill="currentColor"
          >
            <rect x="15.5" y="3" width="5" height="30" rx="1" />
            <rect x="7" y="11.5" width="22" height="5" rx="1" />
          </svg>

          <div className="text-[0.75rem] font-editorial-sans uppercase tracking-[0.24em] text-[#e6c473] font-semibold">
            Folhinha Católica
          </div>
          <p className="mt-1 font-editorial-display italic text-[15px] leading-snug text-[#faf6ee]">
            “Coração de Jesus, abençoai este lar!”
          </p>
        </div>

        {/* Bloco diário destacável (linha serrilhada no topo) */}
        <div className="border-t-2 border-dashed border-[#cbc2af] px-4 pt-4 pb-3 text-center">
          <div className="text-[0.75rem] font-editorial-sans font-bold uppercase tracking-[0.2em] text-[#666055]">
            {data.month_name} · {data.year}
          </div>

          <div
            className="mt-1 font-editorial-display text-6xl font-bold leading-none tabular-nums"
            style={{ color: lit.accent }}
          >
            {data.day}
          </div>

          <div className="mt-1 text-xs font-editorial-sans font-bold uppercase tracking-[0.18em] text-[#141413]">
            {data.weekday}
          </div>

          {data.liturgical_color && (
            <div
              className="mt-2.5 inline-flex items-center gap-1.5 px-2.5 py-0.5 border text-[0.75rem] font-editorial-sans font-bold uppercase tracking-[0.12em]"
              style={{
                color: lit.accent,
                backgroundColor: lit.bg,
                borderColor: lit.accent,
              }}
            >
              <span
                className="w-2 h-2 rounded-full shrink-0"
                style={{ backgroundColor: lit.accent }}
              />
              Cor litúrgica: {lit.label}
            </div>
          )}

          {data.celebration && (
            <p className="mt-2.5 font-editorial-display text-[15px] font-bold leading-snug text-[#141413]">
              {data.celebration}
            </p>
          )}
        </div>

        {/* Santo do Dia */}
        {data.saint_title && (
          <div className="px-4 py-3 border-t border-[#d6cfc2] bg-[#f5f0e6]">
            <div className="flex items-center gap-1.5 text-[0.75rem] font-editorial-sans font-bold uppercase tracking-[0.16em] text-[#5e2c6d] mb-1">
              <Sparkles className="w-3 h-3 shrink-0" />
              Santo do Dia
            </div>
            <div className="font-editorial-serif text-[13.5px] font-bold text-[#141413] leading-snug">
              {data.saint_title}
            </div>
            {data.saint_summary && (
              <p className="mt-1 font-editorial-serif text-[0.75rem] leading-relaxed text-[#4d4840]">
                {data.saint_summary}
              </p>
            )}
          </div>
        )}

        {/* Leituras da Missa (expansíveis para manter o formato compacto da folhinha física) */}
        {Array.isArray(data.readings) && data.readings.length > 0 && (
          <div className="px-4 py-3 border-t border-[#d6cfc2]">
            <div className="flex items-center gap-1.5 text-[0.75rem] font-editorial-sans font-bold uppercase tracking-[0.16em] text-[#5e2c6d] mb-2">
              <BookOpen className="w-3 h-3 shrink-0" />
              Liturgia Diária
            </div>
            <div className="divide-y divide-[#ddd6c8]">
              {data.readings.map((rd, idx) => (
                <details key={`${rd.label}-${idx}`} className="py-1.5 group">
                  <summary className="cursor-pointer list-none flex items-baseline justify-between gap-2 text-left">
                    <span className="text-[0.75rem] font-editorial-sans font-bold text-[#141413] group-hover:text-[#5e2c6d]">
                      {rd.label}
                    </span>
                    <span className="text-[0.75rem] font-editorial-mono text-[#666055] shrink-0">
                      {rd.ref}
                    </span>
                  </summary>
                  {rd.title && (
                    <p className="mt-1 text-[0.75rem] font-editorial-serif italic text-[#3a3731]">
                      {rd.title}
                    </p>
                  )}
                  {rd.text && (
                    <p className="mt-1 text-[0.75rem] font-editorial-serif leading-relaxed text-[#2c2a26]">
                      {rd.text}
                    </p>
                  )}
                </details>
              ))}
            </div>
          </div>
        )}

        {/* Oração do Dia (Coleta) */}
        {data.coleta && (
          <details className="px-4 py-2.5 border-t border-[#d6cfc2] bg-[#f5f0e6]">
            <summary className="cursor-pointer list-none text-[0.75rem] font-editorial-sans font-bold uppercase tracking-[0.16em] text-[#5e2c6d]">
              Oração do Dia (Coleta) ▾
            </summary>
            <p className="mt-1.5 font-editorial-serif italic text-[0.75rem] leading-relaxed text-[#2c2a26]">
              {data.coleta}
            </p>
          </details>
        )}

        {/* Rodapé tradicional: Fase da Lua + Fontes */}
        <div className="px-4 py-2.5 border-t-2 border-[#cbc2af] bg-[#efe9dc] flex items-center justify-between gap-2 text-[0.75rem] font-editorial-sans text-[#4d4840]">
          <span className="font-semibold inline-flex items-center gap-1">
            <span aria-hidden="true">{data.moon_symbol}</span>
            {data.moon_name}
          </span>
          <span className="text-[0.75rem] text-[#666055] truncate text-right">
            {[data.liturgy_source, data.saint_source].filter(Boolean).join(' · ')}
          </span>
        </div>
      </div>
    </aside>
  );
}

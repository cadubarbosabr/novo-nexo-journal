import React, { useMemo, useState } from 'react';
import { Archive, ArrowUpRight } from 'lucide-react';
import { getCategoryPalette, fixHeadlineBreaks } from '../data/edition';

const PAGE_SIZE = 20;

const MONTH_NAMES = {
  '01': 'Jan',
  '02': 'Fev',
  '03': 'Mar',
  '04': 'Abr',
  '05': 'Mai',
  '06': 'Jun',
  '07': 'Jul',
  '08': 'Ago',
  '09': 'Set',
  '10': 'Out',
  '11': 'Nov',
  '12': 'Dez',
};

function formatMonthLabel(ym) {
  const [y, m] = ym.split('-');
  return `${MONTH_NAMES[m] || m}/${y}`;
}

export default function ArchiveSearchResults({
  query,
  results,
  loading,
  rootPrefix,
  darkMode,
}) {
  const [monthFilter, setMonthFilter] = useState('all');
  const [visibleCount, setVisibleCount] = useState(PAGE_SIZE);

  const monthOptions = useMemo(() => {
    const counts = new Map();
    for (const item of results) {
      if (item.y && item.m) {
        const key = `${item.y}-${item.m}`;
        counts.set(key, (counts.get(key) || 0) + 1);
      }
    }
    return Array.from(counts.entries()).sort((a, b) => b[0].localeCompare(a[0]));
  }, [results]);

  const effectiveMonth =
    monthFilter !== 'all' && monthOptions.some(([k]) => k === monthFilter)
      ? monthFilter
      : 'all';

  const filtered = useMemo(() => {
    if (effectiveMonth === 'all') return results;
    return results.filter((item) => `${item.y}-${item.m}` === effectiveMonth);
  }, [results, effectiveMonth]);

  if (!query || query.trim().length < 2) return null;
  if (!loading && results.length === 0) return null;

  const shown = filtered.slice(0, visibleCount);
  const remaining = filtered.length - shown.length;

  return (
    <section
      aria-label="Resultados no arquivo e em edições anteriores"
      className="mt-8 pt-7 border-t-[2px] border-[#141413]"
    >
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 pb-3 mb-5 border-b border-[#cbc2af]">
        <div className="flex items-center gap-2">
          <Archive className="w-4 h-4 text-[#1b2a41] shrink-0" />
          <h2 className="font-editorial-display text-xl sm:text-2xl font-bold text-[#141413]">
            Em edições anteriores e arquivo
          </h2>
        </div>
        <span className="text-[0.75rem] font-editorial-mono uppercase tracking-[0.1em] text-[#666055]">
          {loading
            ? 'Buscando no arquivo...'
            : `${filtered.length} ${filtered.length === 1 ? 'registro' : 'registros'}`}
        </span>
      </div>

      {monthOptions.length > 1 && (
        <div className="flex flex-wrap items-center gap-1.5 mb-5">
          <button
            type="button"
            onClick={() => {
              setMonthFilter('all');
              setVisibleCount(PAGE_SIZE);
            }}
            className={[
              'px-2.5 py-1 text-[0.75rem] font-editorial-sans font-semibold border cursor-pointer transition-colors',
              effectiveMonth === 'all'
                ? 'bg-[#141413] text-[#faf6ee] border-[#141413]'
                : 'bg-[#faf6ee] text-[#4d4840] border-[#cbc2af] hover:border-[#141413]',
            ].join(' ')}
          >
            Todos ({results.length})
          </button>
          {monthOptions.map(([ym, count]) => (
            <button
              key={ym}
              type="button"
              onClick={() => {
                setMonthFilter(ym);
                setVisibleCount(PAGE_SIZE);
              }}
              className={[
                'px-2.5 py-1 text-[0.75rem] font-editorial-sans font-semibold border cursor-pointer transition-colors',
                effectiveMonth === ym
                  ? 'bg-[#141413] text-[#faf6ee] border-[#141413]'
                  : 'bg-[#faf6ee] text-[#4d4840] border-[#cbc2af] hover:border-[#141413]',
              ].join(' ')}
            >
              {formatMonthLabel(ym)} ({count})
            </button>
          ))}
        </div>
      )}

      {!loading && shown.length > 0 && (
        <div className="divide-y divide-[#d6cfc2]">
          {shown.map((item) => {
            const pal = getCategoryPalette(item.c, darkMode ? 'dark' : 'light');
            const href = `${rootPrefix}/${item.p}#materia=${encodeURIComponent(item.id)}`;
            return (
              <article key={`${item.d}-${item.id}`} className="py-4 first:pt-0">
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1 mb-1 text-[0.75rem] font-editorial-sans">
                  <span
                    className="w-1.5 h-1.5 rounded-full shrink-0"
                    style={{ backgroundColor: pal.accent }}
                  />
                  <span
                    className="font-bold uppercase tracking-[0.12em]"
                    style={{ color: pal.accent }}
                  >
                    {item.cn || pal.label}
                  </span>
                  <span className="text-[#a89f8e]">·</span>
                  <span className="font-editorial-mono text-[#565047]">{item.l}</span>
                  {item.a && (
                    <span className="px-1.5 py-0.5 text-[0.7rem] font-semibold uppercase tracking-[0.08em] bg-[#efe9dc] border border-[#cbc2af] text-[#565047]">
                      Arquivo
                    </span>
                  )}
                </div>
                <h3 className="font-editorial-display text-lg font-bold leading-snug text-[#141413] mb-1">
                  <a
                    href={href}
                    className="hover:underline decoration-1 underline-offset-4 inline-flex items-baseline gap-1.5"
                  >
                    <span>{fixHeadlineBreaks(item.h)}</span>
                    <ArrowUpRight className="w-3.5 h-3.5 shrink-0 opacity-60" />
                  </a>
                </h3>
                {item.s && (
                  <p className="font-editorial-serif text-[0.9rem] leading-relaxed text-[#4f4a42] line-clamp-2 mb-1.5">
                    {item.s}
                  </p>
                )}
                {Array.isArray(item.src) && item.src.length > 0 && (
                  <div className="text-[0.75rem] font-editorial-sans text-[#6b655a]">
                    {item.src.join(', ')}
                  </div>
                )}
              </article>
            );
          })}
        </div>
      )}

      {!loading && remaining > 0 && (
        <div className="mt-5 text-center">
          <button
            type="button"
            onClick={() => setVisibleCount((prev) => prev + PAGE_SIZE)}
            className="px-4 py-2 border border-[#141413] bg-[#faf6ee] text-[#141413] text-xs font-editorial-sans font-semibold uppercase tracking-[0.12em] hover:bg-[#141413] hover:text-[#faf6ee] transition-colors cursor-pointer"
          >
            Ver mais resultados ({remaining} restantes)
          </button>
        </div>
      )}
    </section>
  );
}

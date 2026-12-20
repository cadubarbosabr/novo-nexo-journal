import React, { useEffect, useMemo, useState } from 'react';
import {
  Search,
  ArrowUpRight,
  Clock,
  ShieldCheck,
  Compass,
  TrendingUp,
  X,
  Menu,
  ChevronUp,
  Minus,
  Plus,
  Printer,
  AlertTriangle,
} from 'lucide-react';
import {
  getCategoryPalette,
  getConfidenceMeta,
  groupStoriesByCategory,
  formatDateBR,
  formatLongDateBR,
  estimateReadMinutes,
  formatScore,
  splitTrendField,
  fixHeadlineBreaks,
} from '../data/edition';

function Sparkline({ points, positive, slug }) {
  if (!Array.isArray(points) || points.length < 2) return null;
  const w = 104;
  const h = 32;
  const min = Math.min(...points);
  const max = Math.max(...points);
  const range = max - min || 1;
  const coords = points.map((p, idx) => {
    const x = (idx / (points.length - 1)) * w;
    const y = h - 3 - ((p - min) / range) * (h - 6);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const linePath = `M${coords.join(' L')}`;
  const areaPath = `${linePath} L${w},${h} L0,${h} Z`;
  const stroke = positive ? '#1b6352' : '#a6232b';
  const fill = positive ? 'rgba(27, 99, 82, 0.14)' : 'rgba(166, 35, 43, 0.14)';
  return (
    <svg
      viewBox={`0 0 ${w} ${h}`}
      className="w-full h-8 overflow-visible"
      preserveAspectRatio="none"
      aria-hidden="true"
      data-spark={slug}
    >
      <path d={areaPath} fill={fill} />
      <path d={linePath} fill="none" stroke={stroke} strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
  );
}

export default function AtlasBroadsheet({
  edition,
  fontScale,
  onDecreaseFont,
  onIncreaseFont,
  onOpenStory,
}) {
  const [activeCategory, setActiveCategory] = useState('all');
  const [query, setQuery] = useState('');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [mobileSearchOpen, setMobileSearchOpen] = useState(false);
  const [scrollProgress, setScrollProgress] = useState(0);
  const [showBackToTop, setShowBackToTop] = useState(false);

  const tz = edition.timezone || 'America/Sao_Paulo';
  const longDate = formatLongDateBR(edition.created_at, tz);
  const isDemo = edition.edition_type === 'demo';
  const allStories = edition.stories || [];
  const headlines = edition.headlines?.length ? edition.headlines : allStories.slice(0, 5);
  const leadStory = headlines[0] || allStories[0] || null;
  const secondaryHeadlines = headlines.slice(1, 5).filter((s) => !leadStory || s.id !== leadStory.id);
  const sections = useMemo(() => groupStoriesByCategory(allStories), [allStories]);

  useEffect(() => {
    const onScroll = () => {
      const doc = document.documentElement;
      const max = doc.scrollHeight - doc.clientHeight;
      const pct = max > 0 ? Math.min(100, Math.max(0, (doc.scrollTop / max) * 100)) : 0;
      setScrollProgress(pct);
      setShowBackToTop(doc.scrollTop > 480);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  useEffect(() => {
    if (!mobileMenuOpen) return;
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (e) => {
      if (e.key === 'Escape') setMobileMenuOpen(false);
    };
    window.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prev;
      window.removeEventListener('keydown', onKey);
    };
  }, [mobileMenuOpen]);

  const filteredSections = useMemo(() => {
    const q = query.trim().toLowerCase();
    return sections
      .filter((sec) => activeCategory === 'all' || sec.slug === activeCategory)
      .map((sec) => ({
        ...sec,
        stories: q
          ? sec.stories.filter(
              (s) =>
                s.headline.toLowerCase().includes(q) ||
                (s.subtitle || '').toLowerCase().includes(q) ||
                (s.body || '').toLowerCase().includes(q) ||
                (s.sources || []).some((src) => src.name.toLowerCase().includes(q))
            )
          : sec.stories,
      }))
      .filter((sec) => sec.stories.length > 0);
  }, [sections, activeCategory, query]);

  const showFrontPage = activeCategory === 'all' && !query.trim() && Boolean(leadStory);
  const totalVisible = filteredSections.reduce((acc, s) => acc + s.stories.length, 0);
  const hasRadar = (edition.discoveries?.length || 0) > 0 || (edition.trends?.length || 0) > 0;

  const handleSelectCategory = (slug) => {
    setActiveCategory(slug);
    setMobileMenuOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-[#f5f0e6] paper-grain text-[#141413] overflow-x-clip">
      {/* Barra de progresso ultrafina no topo */}
      <div className="no-print fixed top-0 left-0 right-0 z-40 h-[2px] bg-black/5">
        <div
          id="reading-progress-fill"
          className="h-full bg-[#1b2a41] transition-[width] duration-100"
          style={{ width: `${scrollProgress}%` }}
        />
      </div>

      {/* Aviso explícito para edições de demonstração */}
      {isDemo && (
        <div className="demo-banner bg-[#f6e7c1] border-b-2 border-[#8a4b08] text-[#573004] px-4 py-2.5 text-center text-xs font-editorial-sans font-semibold flex items-center justify-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>EDIÇÃO DE DEMONSTRAÇÃO: dados locais ilustrativos para validação de layout.</span>
        </div>
      )}

      {/* Faixa superior institucional (desktop) */}
      <div className="hidden md:block border-b border-[#cbc2af] bg-[#efe9dc]">
        <div className="max-w-7xl mx-auto px-6 lg:px-8 py-2 flex items-center justify-between gap-4 text-[11px] font-editorial-sans tracking-[0.06em] uppercase text-[#565047]">
          <div className="flex items-center gap-3">
            <span className="font-semibold text-[#1b2a41]">{longDate}</span>
            <span className="text-[#a89f8e]">|</span>
            <span>Edição digital</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1">
              <button
                type="button"
                id="btn-font-dec"
                onClick={onDecreaseFont}
                disabled={fontScale <= 0.88}
                aria-label="Diminuir tamanho da fonte"
                className="w-6 h-6 inline-flex items-center justify-center hover:bg-black/8 rounded disabled:opacity-30 cursor-pointer"
              >
                <Minus className="w-3 h-3" />
              </button>
              <span className="font-editorial-mono text-[10px] w-8 text-center">
                {Math.round(fontScale * 100)}%
              </span>
              <button
                type="button"
                id="btn-font-inc"
                onClick={onIncreaseFont}
                disabled={fontScale >= 1.24}
                aria-label="Aumentar tamanho da fonte"
                className="w-6 h-6 inline-flex items-center justify-center hover:bg-black/8 rounded disabled:opacity-30 cursor-pointer"
              >
                <Plus className="w-3 h-3" />
              </button>
              <button
                type="button"
                onClick={() => window.print()}
                aria-label="Imprimir edição"
                title="Imprimir edição"
                className="w-6 h-6 inline-flex items-center justify-center hover:bg-black/8 rounded cursor-pointer ml-1"
              >
                <Printer className="w-3 h-3" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Barra superior compacta fixa (mobile) */}
      <div
        className="md:hidden sticky top-0 z-30 bg-[#f5f0e6]/95 backdrop-blur-md border-b border-[#141413]/20"
        style={{ paddingTop: 'env(safe-area-inset-top)' }}
      >
        <div className="px-4 h-12 flex items-center justify-between gap-2">
          <button
            type="button"
            onClick={() => setMobileMenuOpen(true)}
            aria-label="Abrir índice de cadernos"
            className="w-10 h-10 -ml-2 inline-flex items-center justify-center rounded-full active:bg-black/10 text-[#141413] cursor-pointer"
          >
            <Menu className="w-5 h-5" />
          </button>

          <button
            type="button"
            onClick={() => handleSelectCategory('all')}
            className="font-editorial-display text-lg font-bold tracking-[0.08em] text-[#141413] cursor-pointer"
          >
            NOVO NEXO
          </button>

          <button
            type="button"
            onClick={() => setMobileSearchOpen((v) => !v)}
            aria-label="Buscar na edição"
            className="w-10 h-10 -mr-2 inline-flex items-center justify-center rounded-full active:bg-black/10 text-[#141413] cursor-pointer"
          >
            {mobileSearchOpen ? <X className="w-5 h-5" /> : <Search className="w-5 h-5" />}
          </button>
        </div>

        {/* Campo de busca retrátil no mobile */}
        {mobileSearchOpen && (
          <div className="px-4 pb-3">
            <div className="relative">
              <Search className="w-4 h-4 text-[#756e62] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="search"
                autoFocus
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Buscar matérias ou fontes..."
                aria-label="Buscar matérias nesta edição"
                className="w-full bg-[#faf6ee] border border-[#b9af9c] pl-9 pr-9 py-2.5 text-sm font-editorial-sans text-[#141413] placeholder:text-[#847c6e] focus:outline-none focus:border-[#141413]"
              />
              {query && (
                <button
                  type="button"
                  onClick={() => setQuery('')}
                  aria-label="Limpar busca"
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 w-6 h-6 inline-flex items-center justify-center text-[#756e62]"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Masthead clássico: título à esquerda + cards de cotação à direita */}
      <header className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-5 md:pt-8 pb-4">
        <div className="border-b-[2px] md:border-b-[3px] border-[#141413] pb-4 md:pb-5 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4 lg:gap-8">
          <div className="text-center lg:text-left shrink-0">
            <div className="flex items-center justify-center lg:justify-start gap-2 sm:gap-3 mb-1.5 md:mb-2">
              <span className="h-px w-6 sm:w-10 bg-[#9c9280]" />
              <span className="text-[10px] sm:text-[11px] font-editorial-sans uppercase tracking-[0.2em] sm:tracking-[0.24em] text-[#666055] font-semibold">
                Curadoria Factual Sem Política
              </span>
              <span className="h-px w-6 sm:w-10 bg-[#9c9280] lg:hidden" />
            </div>
            <h1
              onClick={() => handleSelectCategory('all')}
              className="hidden md:block font-editorial-display text-5xl xl:text-6xl font-bold tracking-[0.05em] leading-none text-[#141413] cursor-pointer"
            >
              NOVO NEXO
            </h1>
            <div className="md:hidden text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.1em] text-[#1b2a41] mb-1">
              {longDate} · {allStories.length} matérias
            </div>
            <p className="mt-1.5 md:mt-2 text-xs sm:text-sm font-editorial-serif italic text-[#4d4840] max-w-md mx-auto lg:mx-0">
              Ciência, tecnologia, mercados, energia e cultura com fontes primárias e zero ruído partidário.
            </p>
          </div>

          {Array.isArray(edition.market_quotes) && edition.market_quotes.length > 0 && (
            <div
              aria-label="Cotações de moedas, commodities e bolsas"
              className="w-full lg:w-auto lg:flex-1 lg:max-w-[600px] grid grid-cols-2 sm:grid-cols-5 gap-1.5"
            >
              {edition.market_quotes.map((q) => {
                const up = q.change_pct > 0;
                const down = q.change_pct < 0;
                const sign = up ? '+' : '';
                const pctStr = `${sign}${Number(q.change_pct || 0).toFixed(2).replace('.', ',')}%`;
                return (
                  <div
                    key={q.slug}
                    className="px-2.5 py-2 bg-[#faf6ee] border border-[#cbc2af] flex flex-col justify-between min-w-0"
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="text-[9px] font-editorial-sans font-bold uppercase tracking-[0.1em] text-[#666055] truncate">
                        {q.label}
                      </span>
                      <span
                        className={[
                          'text-[9px] font-editorial-mono font-semibold tabular-nums shrink-0',
                          up ? 'text-[#1b6352]' : down ? 'text-[#a6232b]' : 'text-[#666055]',
                        ].join(' ')}
                      >
                        {up ? '▲' : down ? '▼' : '•'} {pctStr}
                      </span>
                    </div>
                    <div className="mt-0.5 text-[12px] font-editorial-mono font-bold text-[#141413] tabular-nums truncate">
                      {q.value}
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Barra de cadernos horizontal (scroll fluido no mobile) + busca desktop */}
        <div className="border-b border-[#141413] py-2 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
          <nav
            className="flex items-center gap-1 overflow-x-auto no-scrollbar -mx-1 px-1"
            aria-label="Cadernos da edição"
          >
            <button
              type="button"
              onClick={() => handleSelectCategory('all')}
              className={[
                'px-3 py-1.5 min-h-[36px] text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.12em] transition-colors whitespace-nowrap cursor-pointer border-b-2',
                activeCategory === 'all'
                  ? 'border-[#141413] text-[#141413]'
                  : 'border-transparent text-[#666055] hover:text-[#141413]',
              ].join(' ')}
            >
              Capa ({allStories.length})
            </button>
            {sections.map((sec) => {
              const pal = getCategoryPalette(sec.slug);
              const active = activeCategory === sec.slug;
              return (
                <button
                  key={sec.slug}
                  type="button"
                  onClick={() => handleSelectCategory(sec.slug)}
                  className="px-3 py-1.5 min-h-[36px] text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.1em] transition-colors whitespace-nowrap cursor-pointer border-b-2 flex items-center gap-1.5"
                  style={{
                    borderBottomColor: active ? pal.accent : 'transparent',
                    color: active ? pal.accent : '#5c564c',
                  }}
                >
                  <span
                    className="w-1.5 h-1.5 rounded-full shrink-0"
                    style={{ backgroundColor: pal.accent }}
                  />
                  {sec.short}
                </button>
              );
            })}
            {hasRadar && (() => {
              const radarPal = getCategoryPalette('radar');
              return (
                <a
                  href="#atlas-radar"
                  onClick={() => setActiveCategory('all')}
                  className="px-3 py-1.5 min-h-[36px] inline-flex items-center gap-1.5 text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.1em] hover:underline whitespace-nowrap border-b-2 border-transparent"
                  style={{ color: radarPal.accent }}
                >
                  <span
                    className="w-1.5 h-1.5 rounded-full shrink-0"
                    style={{ backgroundColor: radarPal.accent }}
                  />
                  Radar
                </a>
              );
            })()}
          </nav>

          {/* Seletor de edições anteriores + Busca inline */}
          <div className="flex items-center gap-2 shrink-0 w-full lg:w-auto">
            {Array.isArray(edition.metadata?.archive) && edition.metadata.archive.length > 0 && (
              <label className="relative inline-flex items-center shrink-0">
                <span className="sr-only">Edições anteriores</span>
                <select
                  aria-label="Selecionar edição anterior"
                  value={edition.metadata.archive_current || edition.metadata.archive[0].date}
                  onChange={(e) => {
                    const selected = e.target.value;
                    if (!selected) return;
                    const inEditionsDir = window.location.pathname.includes('/editions/');
                    window.location.href = inEditionsDir
                      ? `./${selected}.html`
                      : `./editions/${selected}.html`;
                  }}
                  className="bg-[#faf6ee] border border-[#c8bfad] px-2.5 py-1.5 min-h-[36px] text-[11px] font-editorial-sans font-semibold text-[#141413] focus:outline-none focus:border-[#141413] cursor-pointer"
                >
                  {edition.metadata.archive.map((item, i) => (
                    <option key={item.date} value={item.date}>
                      {i === 0 ? `Hoje · ${item.label}` : item.label} ({item.stories_count})
                    </option>
                  ))}
                </select>
              </label>
            )}

            <div className="hidden md:block relative flex-1 lg:w-56 shrink-0">
              <Search className="w-3.5 h-3.5 text-[#756e62] absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Buscar na edição..."
                aria-label="Buscar matérias nesta edição"
                className="w-full bg-[#faf6ee] border border-[#c8bfad] pl-8 pr-8 py-1.5 min-h-[36px] text-xs font-editorial-sans text-[#141413] placeholder:text-[#847c6e] focus:outline-none focus:border-[#141413]"
              />
              {query && (
                <button
                  type="button"
                  onClick={() => setQuery('')}
                  aria-label="Limpar busca"
                  className="absolute right-2 top-1/2 -translate-y-1/2 text-[#756e62] hover:text-[#141413] cursor-pointer"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-24 md:pb-14">
        {/* Estado vazio quando não há matérias aprovadas na edição */}
        {allStories.length === 0 ? (
          <section className="py-20 text-center max-w-xl mx-auto">
            <h2 className="font-editorial-display text-2xl sm:text-3xl font-bold text-[#141413] mb-3">
              Nenhum conteúdo aprovado nesta edição
            </h2>
            <p className="font-editorial-serif text-base leading-relaxed text-[#4d4840]">
              A apuração deste período não retornou matérias verificadas e livres de política para publicação automática.
            </p>
          </section>
        ) : (
          <>
            {/* PRIMEIRA PÁGINA (7 / 5 no desktop, empilhamento editorial limpo no mobile) */}
            {showFrontPage && leadStory && (
              <section aria-label="Primeira página" className="pb-8 md:pb-10 border-b-[2px] md:border-b-[3px] border-[#141413]">
                {(leadStory || edition.editorial_summary) && (
                  <div className="mb-6 md:mb-7 py-3.5 px-4 sm:px-5 bg-[#faf6ee] border-y border-[#cbc2af] flex flex-col md:flex-row md:items-baseline gap-1.5 md:gap-5">
                    <span className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.2em] text-[#8b1e24] shrink-0">
                      Destaque dessa edição
                    </span>
                    {leadStory ? (
                      <button
                        type="button"
                        onClick={() => onOpenStory(leadStory)}
                        className="text-left font-editorial-serif text-[0.93rem] sm:text-[0.95rem] leading-relaxed text-[#2c2a26] hover:text-[#1b2a41] transition-colors cursor-pointer"
                      >
                        <strong className="font-semibold text-[#141413]">
                          {fixHeadlineBreaks(leadStory.headline)}
                        </strong>
                        <span className="ml-2 font-editorial-sans text-[10px] uppercase tracking-[0.12em] text-[#6e675b]">
                          {leadStory.category_name || getCategoryPalette(leadStory.category).label} · Score {formatScore(leadStory.editorial_score)}
                        </span>
                        {(leadStory.subtitle || leadStory.why_it_matters) && (
                          <span className="block text-[0.88rem] text-[#4d4840] mt-0.5">
                            {leadStory.subtitle || leadStory.why_it_matters}
                          </span>
                        )}
                      </button>
                    ) : (
                      <p className="font-editorial-serif text-[0.93rem] sm:text-[0.95rem] leading-relaxed text-[#2c2a26]">
                        {edition.editorial_summary}
                      </p>
                    )}
                  </div>
                )}

                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-0">
                  {/* Manchete principal */}
                  <article className="lg:col-span-7 lg:pr-9 lg:border-r border-[#cbc2af]">
                    {(() => {
                      const pal = getCategoryPalette(leadStory.category);
                      const conf = getConfidenceMeta(leadStory.confidence_level);
                      return (
                        <>
                          <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 mb-2.5 sm:mb-3 text-[11px] font-editorial-sans">
                            <span
                              className="font-bold uppercase tracking-[0.15em]"
                              style={{ color: pal.accent }}
                            >
                              Manchete · {leadStory.category_name || pal.label}
                            </span>
                            <span className="hidden sm:inline text-[#a89f8e]">•</span>
                            <span className="font-editorial-mono text-[10px] px-1.5 py-0.5 border border-[#c8bfad] text-[#4d4840]">
                              Score {formatScore(leadStory.editorial_score)}
                            </span>
                            <span
                              className="inline-flex items-center gap-1 text-[10px] font-semibold uppercase tracking-[0.08em]"
                              style={{ color: conf.text }}
                            >
                              <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: conf.dot }} />
                              {conf.short}
                            </span>
                          </div>

                          <h2
                            onClick={() => onOpenStory(leadStory)}
                            className="font-editorial-display text-[1.8rem] sm:text-[2.3rem] lg:text-[2.65rem] font-bold leading-[1.12] sm:leading-[1.09] tracking-[-0.015em] text-[#141413] hover:text-[#1b2a41] transition-colors cursor-pointer mb-3.5 sm:mb-4 text-balance break-words"
                          >
                            {fixHeadlineBreaks(leadStory.headline)}
                          </h2>

                          {leadStory.subtitle && (
                            <p className="font-editorial-serif text-[1.04rem] sm:text-[1.16rem] leading-[1.54] text-[#3a3731] mb-4 sm:mb-5">
                              {leadStory.subtitle}
                            </p>
                          )}

                          {leadStory.image_url && (
                            <figure className="mb-5 overflow-hidden border border-[#cbc2af] bg-[#ebe4d5]">
                              <img
                                src={leadStory.image_url}
                                alt={leadStory.headline}
                                loading="lazy"
                                decoding="async"
                                referrerPolicy="no-referrer"
                                onError={(e) => {
                                  e.currentTarget.parentElement.style.display = 'none';
                                }}
                                onClick={() => onOpenStory(leadStory)}
                                className="retro-photo w-full aspect-[16/9] object-cover cursor-pointer block"
                              />
                            </figure>
                          )}

                          <p className="dropcap font-editorial-serif text-[0.99rem] sm:text-[1rem] leading-[1.74] text-[#262420] mb-5 sm:mb-6">
                            {leadStory.body}
                          </p>

                          {leadStory.why_it_matters && (
                            <div
                              className="p-4 sm:p-5 border-l-[3px] mb-5"
                              style={{ backgroundColor: pal.bg, borderLeftColor: pal.accent }}
                            >
                              <div
                                className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.18em] mb-1.5"
                                style={{ color: pal.accent }}
                              >
                                Por que importa
                              </div>
                              <p className="font-editorial-serif text-[0.93rem] sm:text-[0.95rem] leading-relaxed text-[#1d1c19]">
                                {leadStory.why_it_matters}
                              </p>
                            </div>
                          )}

                          <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-[#d6cfc2] text-xs font-editorial-sans">
                            <div className="flex flex-wrap items-center gap-2.5">
                              {(leadStory.sources || []).map((src, i) => (
                                <a
                                  key={i}
                                  href={src.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className={[
                                    'inline-flex items-center gap-1.5 px-3.5 py-2 min-h-[38px] font-bold uppercase tracking-[0.08em] text-[11px] transition-colors',
                                    i === 0
                                      ? 'bg-[#1b2a41] text-[#faf6ee] hover:bg-[#141413]'
                                      : 'border border-[#1b2a41]/35 bg-[#faf6ee] text-[#1b2a41] hover:bg-[#1b2a41] hover:text-[#faf6ee]',
                                  ].join(' ')}
                                >
                                  <span>{i === 0 ? `Ler na fonte: ${src.name}` : src.name}</span>
                                  <span
                                    className={[
                                      'text-[10px] font-editorial-mono',
                                      i === 0 ? 'text-[#d8d0bf]' : 'text-[#6e675a]',
                                    ].join(' ')}
                                  >
                                    ({src.quality})
                                  </span>
                                  <ArrowUpRight className="w-3.5 h-3.5 shrink-0" />
                                </a>
                              ))}
                            </div>

                            <button
                              type="button"
                              onClick={() => onOpenStory(leadStory)}
                              className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-[0.12em] text-[#141413] border-b border-[#141413] py-1 hover:opacity-70 cursor-pointer"
                            >
                              Abrir leitura completa
                              <Clock className="w-3 h-3" />
                            </button>
                          </div>
                        </>
                      );
                    })()}
                  </article>

                  {/* Destaques numerados */}
                  <aside className="lg:col-span-5 lg:pl-9 flex flex-col pt-2 lg:pt-0 border-t lg:border-t-0 border-[#141413]">
                    <div className="flex items-center justify-between border-b border-[#141413] pb-2 mb-4 sm:mb-5">
                      <span className="text-[11px] font-editorial-sans font-bold uppercase tracking-[0.18em] text-[#141413]">
                        Destaques do dia
                      </span>
                      <span className="text-[11px] font-editorial-mono text-[#666055]">
                        01 a 0{secondaryHeadlines.length}
                      </span>
                    </div>

                    <div className="divide-y divide-[#d6cfc2] flex-1">
                      {secondaryHeadlines.map((story, idx) => {
                        const pal = getCategoryPalette(story.category);
                        return (
                          <article
                            key={story.id}
                            className="py-4 first:pt-0 last:pb-0 group cursor-pointer active:bg-black/4"
                            onClick={() => onOpenStory(story)}
                          >
                            <div className="flex items-start gap-3.5">
                              <span
                                className="font-editorial-display text-2xl font-bold leading-none mt-0.5 opacity-85 tabular-nums shrink-0"
                                style={{ color: pal.accent }}
                              >
                                0{idx + 1}
                              </span>
                              <div className="min-w-0">
                                <div
                                  className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.14em] mb-1"
                                  style={{ color: pal.accent }}
                                >
                                  {story.category_name || pal.label}
                                </div>
                                <h3 className="font-editorial-display text-[1.12rem] sm:text-[1.16rem] font-bold leading-[1.24] text-[#141413] group-hover:underline decoration-1 underline-offset-4 mb-1.5 text-balance break-words">
                                  {fixHeadlineBreaks(story.headline)}
                                </h3>
                                <p className="font-editorial-serif text-[0.88rem] leading-relaxed text-[#4f4a42] line-clamp-2 mb-2">
                                  {story.subtitle || story.body}
                                </p>
                                <div className="flex flex-wrap items-center gap-2 text-[11px] font-editorial-sans text-[#6b655a]">
                                  <span>{(story.sources || []).map((s) => s.name).join(', ')}</span>
                                  <span>·</span>
                                  <span>{estimateReadMinutes(story)} min</span>
                                </div>
                              </div>
                            </div>
                          </article>
                        );
                      })}
                    </div>
                  </aside>
                </div>
              </section>
            )}

            {/* Indicador de filtro ativo */}
            {!showFrontPage && (
              <div className="py-4 mb-2 border-b border-[#cbc2af] flex flex-wrap items-center justify-between gap-2 text-xs font-editorial-sans text-[#524d45]">
                <span>
                  Exibindo <strong>{totalVisible}</strong> {totalVisible === 1 ? 'matéria' : 'matérias'}
                  {query.trim() ? ` para "${query.trim()}"` : ''}
                </span>
                <button
                  type="button"
                  onClick={() => {
                    setActiveCategory('all');
                    setQuery('');
                  }}
                  className="font-semibold underline cursor-pointer text-[#141413] py-1"
                >
                  Voltar para a capa
                </button>
              </div>
            )}

            {/* PORTFÓLIO FINANCEIRO (estilo topo do Yahoo Finance na paleta Novo Nexo) */}
            {showFrontPage && Array.isArray(edition.metadata?.portfolio_quotes) && edition.metadata.portfolio_quotes.length > 0 && (
              <section
                id="atlas-portfolio"
                aria-label="Portfólio financeiro"
                className="py-7 md:py-9 border-b-[2px] border-[#141413]"
              >
                <div className="flex flex-wrap items-baseline justify-between gap-2 mb-4 pb-2 border-b-2 border-[#935a12]">
                  <div className="flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-[#935a12]" />
                    <h2 className="font-editorial-display text-2xl sm:text-[1.65rem] font-bold text-[#935a12]">
                      Portfólio Financeiro
                    </h2>
                  </div>
                  <a
                    href="https://finance.yahoo.com/"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-[11px] font-editorial-sans font-semibold uppercase tracking-[0.12em] text-[#666055] hover:text-[#1b2a41] hover:underline"
                  >
                    Dados: Yahoo Finance (5 dias)
                    <ArrowUpRight className="w-3 h-3" />
                  </a>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2.5 sm:gap-3">
                  {edition.metadata.portfolio_quotes.map((q) => {
                    const up = q.change_pct > 0;
                    const down = q.change_pct < 0;
                    const sign = up ? '+' : '';
                    const pctStr = `${sign}${Number(q.change_pct || 0).toFixed(2).replace('.', ',')}%`;
                    return (
                      <a
                        key={q.slug}
                        href={q.url || 'https://finance.yahoo.com/'}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="group p-3 sm:p-3.5 bg-[#faf6ee] border border-[#cbc2af] border-t-2 hover:border-[#935a12] transition-colors flex flex-col justify-between gap-2 min-w-0"
                        style={{
                          borderTopColor: up ? '#1b6352' : down ? '#a6232b' : '#935a12',
                        }}
                      >
                        <div className="flex items-start justify-between gap-2 min-w-0">
                          <div className="min-w-0">
                            <div className="text-[11px] font-editorial-sans font-bold text-[#141413] truncate group-hover:text-[#935a12] transition-colors">
                              {q.label}
                            </div>
                            <div className="text-[9px] font-editorial-mono uppercase tracking-[0.08em] text-[#756e62] truncate">
                              {q.symbol}
                            </div>
                          </div>
                          <ArrowUpRight className="w-3 h-3 shrink-0 text-[#9c9280] group-hover:text-[#1b2a41] transition-colors mt-0.5" />
                        </div>

                        <Sparkline points={q.sparkline} positive={q.change_pct >= 0} slug={q.slug} />

                        <div className="flex flex-wrap items-baseline justify-between gap-x-2 gap-y-0.5">
                          <span className="text-[13px] sm:text-sm font-editorial-mono font-bold text-[#141413] tabular-nums">
                            {q.value}
                          </span>
                          <span
                            className={[
                              'text-[10px] font-editorial-mono font-semibold tabular-nums',
                              up ? 'text-[#1b6352]' : down ? 'text-[#a6232b]' : 'text-[#666055]',
                            ].join(' ')}
                          >
                            {q.change_abs ? `${q.change_abs} ` : ''}({pctStr})
                          </span>
                        </div>
                      </a>
                    );
                  })}
                </div>
              </section>
            )}

            {/* CADERNOS */}
            <div className="divide-y-[2px] divide-[#141413]">
              {filteredSections.map((sec) => {
                const pal = getCategoryPalette(sec.slug);
                return (
                  <section key={sec.slug} id={`sec-${sec.slug}`} className="py-8 sm:py-10">
                    <div className="flex items-end justify-between gap-4 pb-3 mb-6 sm:mb-7 border-b border-[#cbc2af]">
                      <div className="min-w-0">
                        <div
                          className="h-1 w-12 sm:w-14 mb-2"
                          style={{ backgroundColor: pal.accent }}
                        />
                        <h2
                          className="font-editorial-display text-2xl sm:text-3xl font-bold tracking-[-0.01em] break-words"
                          style={{ color: pal.accent }}
                        >
                          {sec.name}
                        </h2>
                      </div>
                      <span className="text-[10px] sm:text-[11px] font-editorial-mono uppercase tracking-[0.12em] text-[#666055] shrink-0">
                        {sec.stories.length} {sec.stories.length === 1 ? 'registro' : 'registros'}
                      </span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-8">
                      {sec.stories.map((story, idx) => {
                        const conf = getConfidenceMeta(story.confidence_level);
                        const isBorderLeftLg = idx % 3 !== 0;
                        return (
                          <article
                            key={story.id}
                            className={[
                              'flex flex-col h-full group pb-6 md:pb-0 border-b md:border-b-0 border-[#ddd6c8] last:border-b-0 last:pb-0',
                              isBorderLeftLg ? 'lg:border-l lg:border-[#d6cfc2] lg:pl-8' : '',
                            ].join(' ')}
                          >
                            <div className="flex items-center justify-between gap-2 mb-2 text-[10px] font-editorial-sans">
                              <span
                                className="font-bold uppercase tracking-[0.12em]"
                                style={{ color: conf.text }}
                              >
                                {conf.label}
                              </span>
                              <span className="font-editorial-mono text-[#736c5f]">
                                {story.published_at ? formatDateBR(story.published_at, tz) : 'S/ data'}
                              </span>
                            </div>

                            {story.image_url && (
                              <figure className="mb-3 overflow-hidden border border-[#cbc2af] bg-[#ebe4d5]">
                                <img
                                  src={story.image_url}
                                  alt={story.headline}
                                  loading="lazy"
                                  decoding="async"
                                  referrerPolicy="no-referrer"
                                  onError={(e) => {
                                    e.currentTarget.parentElement.style.display = 'none';
                                  }}
                                  onClick={() => onOpenStory(story)}
                                  className="retro-photo w-full aspect-[16/10] object-cover cursor-pointer block"
                                />
                              </figure>
                            )}

                            <h3
                              onClick={() => onOpenStory(story)}
                              className="font-editorial-display text-[1.24rem] sm:text-[1.28rem] font-bold leading-[1.23] text-[#141413] group-hover:underline decoration-1 underline-offset-4 cursor-pointer mb-2.5 text-balance break-words"
                            >
                              {fixHeadlineBreaks(story.headline)}
                            </h3>

                            <p className="font-editorial-serif text-[0.92rem] leading-[1.62] text-[#3c3832] mb-3.5 line-clamp-4 flex-1">
                              {story.subtitle || story.body}
                            </p>

                            {story.why_it_matters && (
                              <div
                                className="text-[0.83rem] leading-relaxed font-editorial-sans px-3 py-2.5 mb-4 border-l-2 text-[#2c2a26]"
                                style={{ borderLeftColor: pal.accent, backgroundColor: pal.bg }}
                              >
                                <span
                                  className="font-bold uppercase tracking-[0.06em] text-[10px] mr-1.5"
                                  style={{ color: pal.accent }}
                                >
                                  Impacto:
                                </span>
                                {story.why_it_matters}
                              </div>
                            )}

                            <div className="mt-auto pt-3 border-t border-[#ddd6c8] flex items-center justify-between gap-2.5 text-[11px] font-editorial-sans">
                              <div className="flex flex-wrap items-center gap-1.5 min-w-0">
                                {(story.sources || []).slice(0, 2).map((src, sIdx) => (
                                  <a
                                    key={sIdx}
                                    href={src.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className={[
                                      'inline-flex items-center gap-1 px-2.5 py-1.5 min-h-[32px] font-bold truncate transition-colors',
                                      sIdx === 0
                                        ? 'bg-[#1b2a41] text-[#faf6ee] hover:bg-[#141413]'
                                        : 'border border-[#1b2a41]/35 bg-[#faf6ee] text-[#1b2a41] hover:bg-[#1b2a41] hover:text-[#faf6ee]',
                                    ].join(' ')}
                                  >
                                    <span className="truncate">{src.name}</span>
                                    <ArrowUpRight className="w-3 h-3 shrink-0" />
                                  </a>
                                ))}
                              </div>
                              <button
                                type="button"
                                onClick={() => onOpenStory(story)}
                                className="shrink-0 font-bold uppercase tracking-[0.1em] text-[10px] text-[#141413] hover:opacity-65 cursor-pointer py-1.5 px-1"
                              >
                                Resumo →
                              </button>
                            </div>
                          </article>
                        );
                      })}
                    </div>
                  </section>
                );
              })}
            </div>

            {/* Busca sem resultados */}
            {filteredSections.length === 0 && (
              <div className="py-16 text-center">
                <p className="font-editorial-display text-2xl font-bold text-[#141413] mb-2">
                  Nenhuma matéria encontrada
                </p>
                <p className="font-editorial-sans text-sm text-[#666055] mb-5">
                  Tente outro termo ou limpe os filtros ativos.
                </p>
                <button
                  type="button"
                  onClick={() => {
                    setQuery('');
                    setActiveCategory('all');
                  }}
                  className="px-5 py-2.5 bg-[#141413] text-[#faf6ee] text-xs font-editorial-sans font-semibold uppercase tracking-[0.12em] cursor-pointer"
                >
                  Limpar filtros
                </button>
              </div>
            )}

            {/* RADAR DE DESCOBERTAS & TENDÊNCIAS */}
            {showFrontPage && hasRadar && (
              <section
                id="atlas-radar"
                className="mt-4 pt-8 sm:pt-10 pb-8 border-t-[2px] md:border-t-[3px] border-[#141413]"
              >
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10">
                  {edition.discoveries?.length > 0 && (
                    <div className={edition.trends?.length > 0 ? 'lg:col-span-6' : 'lg:col-span-12'}>
                      <div className="flex items-center gap-2 mb-5 pb-2 border-b border-[#22485c]">
                        <Compass className="w-4 h-4 text-[#22485c]" />
                        <h2 className="font-editorial-display text-2xl font-bold text-[#22485c]">
                          Radar de Descobertas
                        </h2>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {edition.discoveries.map((disc, idx) => {
                          const pal = getCategoryPalette(disc.category);
                          return (
                            <div
                              key={idx}
                              className="p-4 sm:p-5 bg-[#faf6ee] border border-[#d6cfc2] border-l-[3px] flex flex-col h-full"
                              style={{ borderLeftColor: pal.accent }}
                            >
                              <div
                                className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.14em] mb-1"
                                style={{ color: pal.accent }}
                              >
                                {disc.category_name || pal.label}
                              </div>
                              <h3 className="font-editorial-display text-lg font-bold leading-snug text-[#141413] mb-1.5 text-balance">
                                {fixHeadlineBreaks(disc.title)}
                              </h3>
                              <p className="font-editorial-serif text-[0.9rem] leading-relaxed text-[#3c3832] mb-3 flex-1">
                                {disc.summary}
                              </p>
                              <div className="mt-auto">
                                <a
                                  href={disc.source_url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="inline-flex items-center gap-1.5 px-3 py-1.5 min-h-[32px] text-[11px] font-editorial-sans font-bold bg-[#1b2a41] text-[#faf6ee] hover:bg-[#141413] transition-colors"
                                >
                                  <span>Ler na fonte: {disc.source_name}</span>
                                  <ArrowUpRight className="w-3.5 h-3.5 shrink-0" />
                                </a>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {edition.trends?.length > 0 && (
                    <div className="lg:col-span-6">
                      <div className="flex items-center gap-2 mb-5 pb-2 border-b border-[#1b2a41]">
                        <TrendingUp className="w-4 h-4 text-[#1b2a41]" />
                        <h2 className="font-editorial-display text-2xl font-bold text-[#1b2a41]">
                          Tendências da Edição
                        </h2>
                      </div>
                      <div className="space-y-4">
                        {edition.trends.map((trend, idx) => (
                          <div key={idx} className="p-4 sm:p-5 bg-[#faf6ee] border border-[#d6cfc2]">
                            <h3 className="font-editorial-display text-lg sm:text-xl font-bold leading-snug text-[#141413] mb-3.5 text-balance">
                              {fixHeadlineBreaks(trend.title)}
                            </h3>
                            <dl className="space-y-2.5 text-[0.89rem] leading-relaxed">
                              <div>
                                <dt className="inline font-editorial-sans font-bold uppercase text-[10px] tracking-[0.12em] text-[#1b6352] mr-2">
                                  Fato:
                                </dt>
                                <dd className="inline font-editorial-serif text-[#2a2824]">
                                  {splitTrendField(trend.fact_basis, 'Fato')}
                                </dd>
                              </div>
                              <div>
                                <dt className="inline font-editorial-sans font-bold uppercase text-[10px] tracking-[0.12em] text-[#184e77] mr-2">
                                  Análise:
                                </dt>
                                <dd className="inline font-editorial-serif text-[#2a2824]">
                                  {splitTrendField(trend.analysis, 'Análise')}
                                </dd>
                              </div>
                              <div className="pt-2 border-t border-[#e2dbce]">
                                <dt className="inline font-editorial-sans font-bold uppercase text-[10px] tracking-[0.12em] text-[#935a12] mr-2">
                                  Implicação prática:
                                </dt>
                                <dd className="inline font-editorial-serif text-[#2a2824]">
                                  {splitTrendField(trend.practical_implication, 'Implicação prática')}
                                </dd>
                              </div>
                            </dl>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </section>
            )}
          </>
        )}

        {/* Rodapé limpo (sem página de expediente) */}
        <footer className="mt-8 pt-5 border-t border-[#cbc2af] flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 text-[11px] font-editorial-sans text-[#666055]">
          <span className="font-semibold tracking-[0.12em] uppercase text-[#141413]">
            Novo Nexo · {formatDateBR(edition.created_at, tz)}
          </span>
          <span>
            Feito por{' '}
            <a
              href="https://x.com/CaduBarbosaBR"
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-[#1b2a41] hover:underline"
            >
              @CaduBarbosaBR
            </a>
          </span>
        </footer>
      </main>

      {/* Barra inferior fixa de apoio no mobile (safe-area aware) */}
      <div
        className="no-print md:hidden fixed bottom-0 left-0 right-0 z-30 bg-[#171614]/95 backdrop-blur-md text-[#faf6ee] border-t border-white/10"
        style={{ paddingBottom: 'env(safe-area-inset-bottom)' }}
      >
        <div className="px-3 h-14 flex items-center justify-between gap-2">
          <button
            type="button"
            onClick={() => setMobileMenuOpen(true)}
            className="inline-flex items-center gap-1.5 min-h-[44px] px-3.5 text-xs font-editorial-sans font-semibold active:bg-white/10 rounded-full cursor-pointer"
          >
            <Menu className="w-4 h-4" />
            Cadernos
          </button>

          <div className="flex items-center gap-0.5 bg-white/10 rounded-full px-1">
            <button
              type="button"
              onClick={onDecreaseFont}
              disabled={fontScale <= 0.88}
              aria-label="Diminuir fonte"
              className="w-10 h-10 inline-flex items-center justify-center rounded-full disabled:opacity-30 cursor-pointer"
            >
              <Minus className="w-3.5 h-3.5" />
            </button>
            <span className="text-[11px] font-editorial-mono w-9 text-center">
              {Math.round(fontScale * 100)}%
            </span>
            <button
              type="button"
              onClick={onIncreaseFont}
              disabled={fontScale >= 1.24}
              aria-label="Aumentar fonte"
              className="w-10 h-10 inline-flex items-center justify-center rounded-full disabled:opacity-30 cursor-pointer"
            >
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>

          <button
            type="button"
            onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
            className="inline-flex items-center gap-1 min-h-[44px] px-3.5 text-xs font-editorial-sans font-semibold active:bg-white/10 rounded-full cursor-pointer"
          >
            <ChevronUp className="w-4 h-4" />
            Topo
          </button>
        </div>
      </div>

      {/* Botão flutuante discreto de voltar ao topo (apenas desktop quando rolado) */}
      {showBackToTop && (
        <button
          type="button"
          onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
          aria-label="Voltar ao topo"
          className="no-print hidden md:inline-flex fixed bottom-6 right-6 z-30 w-10 h-10 items-center justify-center rounded-full bg-[#171614] text-[#faf6ee] shadow-lg hover:bg-[#2c2a26] transition-colors cursor-pointer"
        >
          <ChevronUp className="w-5 h-5" />
        </button>
      )}

      {/* Drawer de índice de cadernos (mobile) */}
      {mobileMenuOpen && (
        <div
          id="cadernos-drawer"
          className="md:hidden fixed inset-0 z-50 bg-[#141413]/55 backdrop-blur-[2px] flex"
          onClick={() => setMobileMenuOpen(false)}
          role="dialog"
          aria-modal="true"
          aria-label="Índice de cadernos"
        >
          <div
            className="w-[82vw] max-w-xs h-full bg-[#faf6ee] text-[#141413] border-r-2 border-[#141413] flex flex-col shadow-2xl"
            style={{
              paddingTop: 'max(1rem, env(safe-area-inset-top))',
              paddingBottom: 'max(1rem, env(safe-area-inset-bottom))',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            <div className="px-5 pb-4 border-b border-[#141413] flex items-center justify-between">
              <div>
                <div className="font-editorial-display text-xl font-bold tracking-[0.06em]">
                  NOVO NEXO
                </div>
                <div className="text-[11px] font-editorial-sans text-[#666055]">
                  {longDate}
                </div>
              </div>
              <button
                type="button"
                onClick={() => setMobileMenuOpen(false)}
                aria-label="Fechar índice"
                className="w-9 h-9 inline-flex items-center justify-center rounded-full active:bg-black/10 cursor-pointer"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
              <button
                type="button"
                onClick={() => handleSelectCategory('all')}
                className={[
                  'w-full flex items-center justify-between px-3 py-3 text-left text-sm font-editorial-sans rounded transition-colors cursor-pointer',
                  activeCategory === 'all'
                    ? 'bg-[#141413] text-[#faf6ee] font-semibold'
                    : 'text-[#141413] active:bg-black/6',
                ].join(' ')}
              >
                <span>Primeira Página e Todos</span>
                <span className="font-editorial-mono text-xs opacity-75">{allStories.length}</span>
              </button>

              {sections.map((sec) => {
                const pal = getCategoryPalette(sec.slug);
                const active = activeCategory === sec.slug;
                return (
                  <button
                    key={sec.slug}
                    type="button"
                    onClick={() => handleSelectCategory(sec.slug)}
                    className={[
                      'w-full flex items-center justify-between px-3 py-3 text-left text-sm font-editorial-sans rounded transition-colors cursor-pointer',
                      active ? 'bg-black/8 font-semibold' : 'active:bg-black/6',
                    ].join(' ')}
                    style={{ color: active ? pal.accent : '#1f1d1a' }}
                  >
                    <span className="flex items-center gap-2.5 min-w-0">
                      <span
                        className="w-2.5 h-2.5 rounded-full shrink-0"
                        style={{ backgroundColor: pal.accent }}
                      />
                      <span className="truncate">{sec.name}</span>
                    </span>
                    <span className="font-editorial-mono text-xs text-[#666055] shrink-0">
                      {sec.stories.length}
                    </span>
                  </button>
                );
              })}

              {hasRadar && (
                <a
                  href="#atlas-radar"
                  onClick={() => {
                    setActiveCategory('all');
                    setMobileMenuOpen(false);
                  }}
                  className="w-full flex items-center justify-between px-3 py-3 text-left text-sm font-editorial-sans text-[#22485c] font-semibold border-t border-[#d6cfc2] mt-2 pt-3"
                >
                  <span className="flex items-center gap-2.5">
                    <Compass className="w-4 h-4" />
                    Radar e Tendências
                  </span>
                </a>
              )}
            </nav>

            <div className="px-5 pt-3 border-t border-[#d6cfc2] flex items-center justify-between text-[11px] font-editorial-sans text-[#666055]">
              <span className="inline-flex items-center gap-1.5 text-[#1b6352] font-semibold">
                <ShieldCheck className="w-3.5 h-3.5" />
                Sem política
              </span>
              <button
                type="button"
                onClick={() => {
                  setMobileMenuOpen(false);
                  window.print();
                }}
                className="inline-flex items-center gap-1 text-[#141413] font-medium cursor-pointer"
              >
                <Printer className="w-3.5 h-3.5" />
                Imprimir
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

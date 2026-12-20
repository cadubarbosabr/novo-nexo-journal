import React, { useEffect } from 'react';
import {
  X,
  ArrowLeft,
  ArrowUpRight,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  Clock,
  ShieldCheck,
  Calendar,
  Minus,
  Plus,
} from 'lucide-react';
import {
  getCategoryPalette,
  getConfidenceMeta,
  formatDateTimeBR,
  estimateReadMinutes,
  getSourceQualityLabel,
  formatScore,
  fixHeadlineBreaks,
} from '../data/edition';

export default function StoryReaderModal({
  story,
  stories,
  timezone,
  fontScale,
  onDecreaseFont,
  onIncreaseFont,
  onClose,
  onSelectStory,
}) {
  const currentIdx = story ? stories.findIndex((s) => s.id === story.id) : -1;
  const prevStory = currentIdx > 0 ? stories[currentIdx - 1] : null;
  const nextStory =
    currentIdx >= 0 && currentIdx < stories.length - 1 ? stories[currentIdx + 1] : null;

  useEffect(() => {
    if (!story) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';

    const onKey = (e) => {
      if (e.key === 'Escape') onClose();
      if (e.key === 'ArrowLeft' && prevStory) onSelectStory(prevStory);
      if (e.key === 'ArrowRight' && nextStory) onSelectStory(nextStory);
    };
    window.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prevOverflow;
      window.removeEventListener('keydown', onKey);
    };
  }, [story, prevStory, nextStory, onClose, onSelectStory]);

  if (!story) return null;

  const cat = getCategoryPalette(story.category);
  const conf = getConfidenceMeta(story.confidence_level);
  const readMin = estimateReadMinutes(story);

  return (
    <div
      className="fixed inset-0 z-50 flex justify-end bg-[#141413]/58 backdrop-blur-[2px]"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label={story.headline}
    >
      <div
        className="relative h-full w-full sm:max-w-2xl overflow-y-auto overscroll-contain bg-[#faf6ee] text-[#141413] sm:border-l-2 sm:border-[#1a222d] shadow-2xl animate-drawer-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Barra superior fixa: tela cheia no mobile com botão Voltar; drawer no desktop */}
        <div
          className="sticky top-0 z-10 flex items-center justify-between gap-2 px-4 sm:px-8 py-3 sm:py-4 border-b border-[#d6cfc2] bg-[#faf6ee]/95 backdrop-blur-md"
          style={{ paddingTop: 'max(0.75rem, env(safe-area-inset-top))' }}
        >
          <div className="flex items-center gap-2 min-w-0">
            <button
              type="button"
              onClick={onClose}
              aria-label="Voltar para o jornal"
              className="sm:hidden inline-flex items-center justify-center w-11 h-11 -ml-2 rounded-full text-[#141413] active:bg-black/10 cursor-pointer shrink-0"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <span
              className="inline-block w-2.5 h-2.5 rounded-full shrink-0"
              style={{ backgroundColor: cat.accent }}
            />
            <span
              className="text-[11px] sm:text-xs font-editorial-sans font-semibold uppercase tracking-[0.12em] truncate"
              style={{ color: cat.accent }}
            >
              {story.category_name || cat.label}
            </span>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            {/* Controles rápidos de fonte acessíveis dentro da leitura */}
            <div className="flex items-center rounded-full border border-[#cfc6b5] bg-[#f3ecde] px-1">
              <button
                type="button"
                onClick={onDecreaseFont}
                disabled={fontScale <= 0.88}
                aria-label="Diminuir fonte"
                className="w-10 h-10 sm:w-8 sm:h-8 inline-flex items-center justify-center text-[#3a3731] disabled:opacity-30 cursor-pointer"
              >
                <Minus className="w-3.5 h-3.5" />
              </button>
              <span className="text-[10px] font-editorial-mono w-9 text-center text-[#4a453d]">
                {Math.round(fontScale * 100)}%
              </span>
              <button
                type="button"
                onClick={onIncreaseFont}
                disabled={fontScale >= 1.24}
                aria-label="Aumentar fonte"
                className="w-10 h-10 sm:w-8 sm:h-8 inline-flex items-center justify-center text-[#3a3731] disabled:opacity-30 cursor-pointer"
              >
                <Plus className="w-3.5 h-3.5" />
              </button>
            </div>

            <button
              type="button"
              onClick={onClose}
              aria-label="Fechar leitura"
              className="hidden sm:inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-editorial-sans font-medium bg-black/6 hover:bg-black/12 text-[#2b2926] cursor-pointer transition-colors"
            >
              <span>Fechar</span>
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* Conteúdo da matéria */}
        <article
          className="px-5 sm:px-10 py-6 sm:py-10"
          style={{ paddingBottom: 'max(2.5rem, calc(1.5rem + env(safe-area-inset-bottom)))' }}
        >
          <div className="flex flex-wrap items-center gap-x-3 gap-y-2 mb-4 sm:mb-5 text-[11px] sm:text-xs font-editorial-sans">
            <span
              className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 font-medium border"
              style={{ color: conf.text, backgroundColor: conf.bg, borderColor: conf.border }}
            >
              <ShieldCheck className="w-3.5 h-3.5 shrink-0" />
              {conf.label}
            </span>

            <span className="inline-flex items-center gap-1.5 text-[#666055]">
              <Calendar className="w-3.5 h-3.5 shrink-0" />
              {story.published_at
                ? formatDateTimeBR(story.published_at, timezone)
                : 'Data não informada'}
            </span>

            <span className="inline-flex items-center gap-1.5 text-[#666055]">
              <Clock className="w-3.5 h-3.5 shrink-0" />
              {readMin} min
            </span>

            <span className="font-editorial-mono text-[10px] sm:text-[11px] px-2 py-0.5 rounded border border-[#d6cfc2] text-[#4a453d] bg-black/3">
              Score {formatScore(story.editorial_score)}
            </span>
          </div>

          <h2 className="font-editorial-display text-[1.65rem] sm:text-3xl font-bold leading-[1.16] text-balance mb-3.5 sm:mb-4 break-words">
            {fixHeadlineBreaks(story.headline)}
          </h2>

          {story.subtitle && (
            <p className="text-[0.98rem] sm:text-lg leading-relaxed mb-6 pb-5 border-b text-[#3a3731] border-[#d6cfc2] font-editorial-serif italic">
              {story.subtitle}
            </p>
          )}

          {story.image_url && (
            <figure className="mb-6 overflow-hidden border border-[#cbc2af] bg-[#ebe4d5]">
              <img
                src={story.image_url}
                alt={story.headline}
                loading="lazy"
                decoding="async"
                referrerPolicy="no-referrer"
                onError={(e) => {
                  e.currentTarget.parentElement.style.display = 'none';
                }}
                className="retro-photo w-full aspect-[16/9] object-cover block"
              />
            </figure>
          )}

          {/* Bloco Fato */}
          <div className="mb-6 sm:mb-7">
            <div
              className="text-[11px] font-editorial-sans font-bold uppercase tracking-[0.14em] mb-2.5"
              style={{ color: cat.accent }}
            >
              Fato e contexto
            </div>
            <p className="text-[1.02rem] sm:text-[1.05rem] leading-[1.78] font-editorial-serif dropcap text-[#21201c]">
              {story.body}
            </p>
          </div>

          {/* Bloco Por que importa */}
          {story.why_it_matters && (
            <div
              className="p-4 sm:p-6 mb-6 sm:mb-7 border-l-4"
              style={{
                backgroundColor: cat.bg,
                borderLeftColor: cat.accent,
                borderTop: `1px solid ${cat.border}`,
                borderRight: `1px solid ${cat.border}`,
                borderBottom: `1px solid ${cat.border}`,
              }}
            >
              <div
                className="text-[11px] font-editorial-sans font-bold uppercase tracking-[0.14em] mb-1.5"
                style={{ color: cat.accent }}
              >
                Por que importa
              </div>
              <p className="text-[0.96rem] sm:text-[0.98rem] leading-[1.68] font-editorial-serif text-[#1d1c19]">
                {story.why_it_matters}
              </p>
            </div>
          )}

          {/* Nota de verificação */}
          {story.confirmation_limitation && (
            <div className="flex items-start gap-2.5 p-3.5 sm:p-4 mb-6 sm:mb-7 text-xs leading-relaxed font-editorial-sans border bg-[#f4ecdc] border-[#d6c39c] text-[#5e4318]">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <div>
                <span className="font-semibold">Nota de verificação: </span>
                {story.confirmation_limitation}
              </div>
            </div>
          )}

          {/* Fontes verificadas */}
          <div className="pt-5 border-t border-[#d6cfc2]">
            <div className="text-[11px] font-editorial-sans font-bold uppercase tracking-[0.14em] mb-3 text-[#666055]">
              Fontes verificadas ({story.sources?.length || 0})
            </div>
            <div className="space-y-2.5">
              {(story.sources || []).map((src, idx) => (
                <a
                  key={`${src.url}-${idx}`}
                  href={src.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className={[
                    'group flex items-center justify-between gap-4 px-4 py-3.5 min-h-[48px] border transition-all',
                    idx === 0
                      ? 'bg-[#1b2a41] border-[#1b2a41] text-[#faf6ee] hover:bg-[#141413]'
                      : 'bg-white/75 border-[#d9d2c5] text-[#171614] hover:border-[#141413]/40 hover:bg-white',
                  ].join(' ')}
                >
                  <div className="min-w-0">
                    <div className="text-sm font-editorial-sans font-bold truncate">
                      {idx === 0 ? `Acessar matéria original em ${src.name}` : src.name}
                    </div>
                    <div
                      className={[
                        'text-xs font-editorial-sans mt-0.5 truncate',
                        idx === 0 ? 'text-[#d8d0bf]' : 'text-[#666055]',
                      ].join(' ')}
                    >
                      {src.domain} · {getSourceQualityLabel(src.quality)}
                    </div>
                  </div>
                  <ArrowUpRight
                    className={[
                      'w-4 h-4 shrink-0 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5',
                      idx === 0 ? 'text-[#faf6ee]' : 'text-[#666055] group-hover:text-[#141413]',
                    ].join(' ')}
                  />
                </a>
              ))}
            </div>
          </div>

          {/* Navegação anterior / próxima com alvos de toque >= 44px */}
          <div className="mt-8 pt-6 border-t border-[#d6cfc2] grid grid-cols-1 sm:grid-cols-2 gap-3">
            {prevStory ? (
              <button
                type="button"
                onClick={() => onSelectStory(prevStory)}
                className="text-left p-3.5 min-h-[52px] border border-[#d6cfc2] hover:bg-black/4 active:bg-black/8 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-1 text-[10px] font-editorial-sans uppercase tracking-[0.12em] mb-1 text-[#666055]">
                  <ChevronLeft className="w-3.5 h-3.5" />
                  Anterior
                </div>
                <div className="text-xs font-editorial-sans font-medium line-clamp-2 text-[#141413]">
                  {fixHeadlineBreaks(prevStory.headline)}
                </div>
              </button>
            ) : (
              <div className="hidden sm:block" />
            )}

            {nextStory ? (
              <button
                type="button"
                onClick={() => onSelectStory(nextStory)}
                className="text-left sm:text-right p-3.5 min-h-[52px] border border-[#d6cfc2] hover:bg-black/4 active:bg-black/8 transition-colors cursor-pointer"
              >
                <div className="flex items-center sm:justify-end gap-1 text-[10px] font-editorial-sans uppercase tracking-[0.12em] mb-1 text-[#666055]">
                  Próxima
                  <ChevronRight className="w-3.5 h-3.5" />
                </div>
                <div className="text-xs font-editorial-sans font-medium line-clamp-2 text-[#141413]">
                  {fixHeadlineBreaks(nextStory.headline)}
                </div>
              </button>
            ) : (
              <div className="hidden sm:block" />
            )}
          </div>
        </article>
      </div>
    </div>
  );
}

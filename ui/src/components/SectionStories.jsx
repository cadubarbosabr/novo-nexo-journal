import React from 'react';
import { ArrowUpRight } from 'lucide-react';
import StoryMedia from './StoryMedia';
import { fixHeadlineBreaks, formatDateBR, getCategoryPalette } from '../data/edition';

const HEADLINE =
  'font-editorial-display font-bold text-[#141413] group-hover:underline decoration-1 underline-offset-4 break-words';

function Headline({ story, onOpenStory, className }) {
  return (
    <h3 className={`${HEADLINE} ${className}`}>
      <button type="button" onClick={() => onOpenStory(story)} className="text-left text-pretty cursor-pointer">
        {fixHeadlineBreaks(story.headline)}
      </button>
    </h3>
  );
}

/** Linha fina + corpo, sem o corpo quando ele só repete a manchete. */
function leadText(story) {
  const plain = (t) => (t || '').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const body = plain(story.body) === plain(story.headline) ? '' : story.body;
  return [story.subtitle, body].filter(Boolean).join(' ');
}

function SourceLine({ story, tz, maxSources = 1 }) {
  // Duas reportagens do mesmo veículo apareciam como dois botões iguais
  const sources = (story.sources || []).filter(
    (src, idx, all) => all.findIndex((other) => other.name === src.name) === idx
  );
  return (
    <div className="flex flex-wrap items-center gap-x-2.5 gap-y-1.5 min-w-0 text-[0.75rem] font-editorial-sans">
      {sources.slice(0, maxSources).map((src, idx) => (
        <a
          key={idx}
          href={src.url}
          target="_blank"
          rel="noopener noreferrer"
          className={[
            'inline-flex items-center gap-1 px-2.5 py-1.5 min-h-[32px] max-w-full font-bold transition-colors border bg-transparent text-[#1b2a41] hover:bg-[#1b2a41] hover:text-[#faf6ee]',
            idx === 0 ? 'border-[#1b2a41]' : 'border-[#1b2a41]/35',
          ].join(' ')}
        >
          <span className="truncate">{src.name}</span>
          <ArrowUpRight className="w-3 h-3 shrink-0" />
        </a>
      ))}
      <span className="font-editorial-mono text-[#6b655a] whitespace-nowrap">
        {story.published_at ? formatDateBR(story.published_at, tz) : 'S/ data'}
      </span>
    </div>
  );
}

function Impact({ story, pal }) {
  if (!story.why_it_matters) return null;
  return (
    <div
      className="text-[0.83rem] leading-relaxed font-editorial-sans px-3 py-2.5 mb-4 border-l-2 text-[#2c2a26]"
      style={{ borderLeftColor: pal.accent, backgroundColor: pal.bg }}
    >
      <span className="font-bold uppercase tracking-[0.06em] text-[0.75rem] mr-1.5" style={{ color: pal.accent }}>
        Impacto:
      </span>
      {story.why_it_matters}
    </div>
  );
}

/** Matéria principal do caderno. `wide` põe a foto (se houver) ao lado do texto a partir do tablet. */
function LeadStory({ story, wide, className, ...shared }) {
  const { tz, pal, darkMode, onOpenStory } = shared;
  return (
    <article className={`group ${wide ? 'md:has-[figure]:grid md:grid-cols-2 md:gap-7 items-start' : ''} ${className}`}>
      <StoryMedia
        story={story}
        darkMode={darkMode}
        aspect="aspect-[16/9]"
        onClick={() => onOpenStory(story)}
        className="mb-3.5"
      />
      <div className="min-w-0">
        <Headline
          story={story}
          onOpenStory={onOpenStory}
          className="text-[1.45rem] sm:text-[1.7rem] leading-[1.16] tracking-[-0.01em] mb-2.5"
        />
        <p className="font-editorial-serif text-[0.98rem] leading-[1.64] text-[#3c3832] mb-4 line-clamp-5">
          {leadText(story)}
        </p>
        <Impact story={story} pal={pal} />
        <SourceLine story={story} tz={tz} maxSources={2} />
      </div>
    </article>
  );
}

/** Matéria média: linha com miniatura no celular, card com foto a partir do tablet. */
function MediumStory({ story, className, ...shared }) {
  const { tz, pal, darkMode, onOpenStory } = shared;
  return (
    <article className={`group flex flex-row-reverse md:flex-col gap-3.5 md:gap-0 ${className}`}>
      <StoryMedia
        story={story}
        darkMode={darkMode}
        aspect="aspect-[4/3] md:aspect-[16/10]"
        onClick={() => onOpenStory(story)}
        className="w-28 shrink-0 self-start md:w-full md:mb-3"
        imageOnly
      />
      <div className="flex-1 min-w-0">
        <Headline
          story={story}
          onOpenStory={onOpenStory}
          className="text-[1.08rem] md:text-[1.22rem] leading-[1.24] mb-2.5"
        />
        <p className="hidden md:line-clamp-4 font-editorial-serif text-[0.92rem] leading-[1.62] text-[#3c3832] mb-3.5">
          {story.subtitle || story.body}
        </p>
        <div className="hidden md:block">
          <Impact story={story} pal={pal} />
        </div>
        <SourceLine story={story} tz={tz} />
      </div>
    </article>
  );
}

/** Linha compacta: manchete, fonte e miniatura (quando a fonte fornece imagem). */
function CompactStory({ story, ...shared }) {
  const { tz, darkMode, onOpenStory } = shared;
  return (
    <article className="group flex flex-row-reverse gap-3.5 py-4 border-t border-[#d6cfc2]">
      <StoryMedia
        story={story}
        darkMode={darkMode}
        aspect="aspect-[4/3]"
        onClick={() => onOpenStory(story)}
        className="w-28 shrink-0 self-start"
        imageOnly
      />
      <div className="flex-1 min-w-0">
        <Headline story={story} onOpenStory={onOpenStory} className="text-[1.08rem] leading-[1.24] mb-2.5" />
        <SourceLine story={story} tz={tz} />
      </div>
    </article>
  );
}

/**
 * Matérias de um caderno em 3 níveis: 1 principal, até 2 médias e o restante em lista.
 * `narrow` é o caderno que divide a largura com a Folhinha: sem médias e lista em menos colunas.
 */
export default function SectionStories({ stories, narrow = false, slug, tz, darkMode, onOpenStory }) {
  const [lead, ...others] = stories;
  if (!lead) return null;
  const medium = narrow ? [] : others.slice(0, 2);
  const compact = others.slice(medium.length);
  const shared = { tz, darkMode, onOpenStory, pal: getCategoryPalette(slug, darkMode ? 'dark' : 'light') };
  const divider = 'pt-4 border-t border-[#d6cfc2] md:pt-0 md:border-t-0 lg:pl-7 lg:border-l';

  return (
    <div className="min-w-0">
      {medium.length === 0 ? (
        <LeadStory story={lead} wide {...shared} />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-y-5 md:gap-y-8 md:gap-x-7">
          <LeadStory
            story={lead}
            className={`md:col-span-2 ${medium.length === 1 ? 'lg:col-span-7' : 'lg:col-span-6'}`}
            {...shared}
          />
          {medium.map((story) => (
            <MediumStory
              key={story.id}
              story={story}
              className={`${divider} ${medium.length === 1 ? 'md:col-span-2 lg:col-span-5' : 'lg:col-span-3'}`}
              {...shared}
            />
          ))}
        </div>
      )}

      {compact.length > 0 && (
        <div
          className={`mt-5 md:mt-8 grid grid-cols-1 md:grid-cols-2 gap-x-8 ${narrow ? '' : 'lg:grid-cols-3'}`}
        >
          {compact.map((story) => (
            <CompactStory key={story.id} story={story} {...shared} />
          ))}
        </div>
      )}
    </div>
  );
}

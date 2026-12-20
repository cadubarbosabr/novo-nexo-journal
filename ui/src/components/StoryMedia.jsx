import React, { useState } from 'react';
import { getCategoryPalette } from '../data/edition';

/**
 * Componente editorial global de mídia:
 * - Exibe foto real com classe .retro-photo (P&B retrô que revela cor no hover).
 * - Se não houver URL ou se a imagem falhar, exibe gravura/halftone SVG retrô
 *   no padrão do jornal para garantir que nenhuma matéria fique sem imagem.
 */
export default function StoryMedia({
  story,
  aspect = 'aspect-[16/10]',
  onClick,
  className = '',
}) {
  const [failed, setFailed] = useState(false);
  const pal = getCategoryPalette(story.category);
  const hasRealImage = Boolean(story.image_url) && !failed;
  const domain = story.sources?.[0]?.domain || story.sources?.[0]?.name || 'Novo Nexo';
  const shortCat = pal.short || story.category_name || 'Caderno';

  if (hasRealImage) {
    return (
      <figure className={`overflow-hidden border border-[#cbc2af] bg-[#ebe4d5] ${className}`}>
        <img
          src={story.image_url}
          alt={story.headline}
          loading="lazy"
          decoding="async"
          referrerPolicy="no-referrer"
          onError={() => setFailed(true)}
          onClick={onClick}
          className={`retro-photo w-full ${aspect} object-cover block ${onClick ? 'cursor-pointer' : ''}`}
        />
      </figure>
    );
  }

  return (
    <figure
      onClick={onClick}
      className={`group/fallback relative overflow-hidden border border-[#cbc2af] bg-[#e9e1d0] ${aspect} flex flex-col items-center justify-center p-4 text-center select-none ${onClick ? 'cursor-pointer' : ''} ${className}`}
      style={{
        backgroundImage:
          'radial-gradient(rgba(20, 20, 19, 0.12) 1px, transparent 1px), linear-gradient(135deg, #efe8d8 0%, #e1d6c1 100%)',
        backgroundSize: '10px 10px, 100% 100%',
      }}
    >
      <div
        className="w-full h-full border border-[#141413]/20 flex flex-col items-center justify-center px-3 py-2 transition-colors duration-300"
        style={{ backgroundColor: 'rgba(250, 246, 238, 0.72)' }}
      >
        <span
          className="w-2 h-2 rounded-full mb-2 transition-all duration-300 grayscale group-hover/fallback:grayscale-0"
          style={{ backgroundColor: pal.accent }}
        />
        <span
          className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.2em] text-[#3a3731] transition-colors duration-300"
        >
          {shortCat}
        </span>
        <span className="mt-1 font-editorial-display text-sm sm:text-base font-bold text-[#141413]/85 line-clamp-2 leading-tight max-w-[90%]">
          {domain}
        </span>
        <span className="mt-1.5 h-px w-10 bg-[#141413]/25" />
      </div>
    </figure>
  );
}

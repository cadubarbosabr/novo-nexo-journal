import React, { useState } from 'react';
import { getCategoryPalette } from '../data/edition';

/**
 * Componente editorial global de mídia:
 * Exibe exclusivamente a imagem original da matéria com .retro-photo
 * (P&B retrô que revela cor ao passar o mouse).
 * Quando a fonte bloqueia acesso automatizado à imagem, exibe apenas
 * um selo tipográfico discreto sem fotos genéricas de banco.
 */
export default function StoryMedia({
  story,
  darkMode = false,
  aspect = 'aspect-[16/10]',
  onClick,
  className = '',
  imageOnly = false,
}) {
  const [failed, setFailed] = useState(false);
  const pal = getCategoryPalette(story.category, darkMode ? 'dark' : 'light');
  const hasRealImage = Boolean(story.image_url) && !failed;
  const sourceName = story.sources?.[0]?.name || 'Novo Nexo';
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

  if (imageOnly) return null;

  return (
    <div
      onClick={onClick}
      className={`mb-2 inline-flex items-center gap-1.5 text-[0.75rem] font-editorial-sans uppercase tracking-[0.14em] text-[#6b655a] ${onClick ? 'cursor-pointer' : ''}`}
    >
      <span
        className="w-1.5 h-1.5 rounded-full shrink-0"
        style={{ backgroundColor: pal.accent }}
      />
      <span>{shortCat} · {sourceName}</span>
    </div>
  );
}

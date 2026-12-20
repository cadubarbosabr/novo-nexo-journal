import React, { useMemo, useState } from 'react';
import { getCategoryPalette } from '../data/edition';

/**
 * Fotos públicas verificadas (Wikimedia Commons) usadas como fallback temático
 * quando a matéria não traz imagem ou o CDN da fonte bloqueia carregamento externo.
 * Todas são exibidas em P&B retrô (.retro-photo) e revelam cor no hover.
 */
const THEMATIC_FALLBACKS = {
  technology: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1b/Integrated_circuit_on_microchip.jpg/960px-Integrated_circuit_on_microchip.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/09/Extron_DMP_128_-_board_-_Microchip_24LC512-9701.jpg/960px-Extron_DMP_128_-_board_-_Microchip_24LC512-9701.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f1/HP_1820-0250.jpg/960px-HP_1820-0250.jpg',
  ],
  science: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/18/Hale_Telescope%2C_Palomar_Observatory_007.jpg/960px-Hale_Telescope%2C_Palomar_Observatory_007.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/9/94/Kitt_Peak_National_Observatory_Beneath_Star_Trails_%28noirlab2512ae%29.jpg/960px-Kitt_Peak_National_Observatory_Beneath_Star_Trails_%28noirlab2512ae%29.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f8/At_Jodrell_Bank_Observatory_2025_010.jpg/960px-At_Jodrell_Bank_Observatory_2025_010.jpg',
  ],
  markets: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/0a/Frankfurt_Stock_Exchange_%28Ank_Kumar%2C_Infosys%29_01.jpg/960px-Frankfurt_Stock_Exchange_%28Ank_Kumar%2C_Infosys%29_01.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/1c/Brussels_Stock_Exchange_%283%29.jpg/960px-Brussels_Stock_Exchange_%283%29.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f6/Brussels_Stock_Exchange_%286%29.jpg/960px-Brussels_Stock_Exchange_%286%29.jpg',
  ],
  energy: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3d/Wind_Turbines_%5E_Solar_Panels_at_Upper_Holton_Wind_%5E_Solar_Farm_-_geograph.org.uk_-_4618332.jpg/960px-Wind_Turbines_%5E_Solar_Panels_at_Upper_Holton_Wind_%5E_Solar_Farm_-_geograph.org.uk_-_4618332.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/04/Afsluitdijk_-_wind_turbines.jpg/960px-Afsluitdijk_-_wind_turbines.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/03/Barn_wind_turbines_0504.jpg/960px-Barn_wind_turbines_0504.jpg',
  ],
  health: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3a/Close-up_of_a_lab_technitian_adjusting_a_microscope_glass_slide.jpg/960px-Close-up_of_a_lab_technitian_adjusting_a_microscope_glass_slide.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ea/Close-up_of_the_ocular_lenses_of_a_microscope_with_a_blurry_background.jpg/960px-Close-up_of_the_ocular_lenses_of_a_microscope_with_a_blurry_background.jpg',
  ],
  sports_entertainment: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d5/Allianz_arena_daylight_Richard_Bartz.jpg/960px-Allianz_arena_daylight_Richard_Bartz.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f3/Anfield_Football_Stadium_-_geograph.org.uk_-_6297559.jpg/960px-Anfield_Football_Stadium_-_geograph.org.uk_-_6297559.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/37/Anfield_Football_Stadium_-_geograph.org.uk_-_6297560.jpg/960px-Anfield_Football_Stadium_-_geograph.org.uk_-_6297560.jpg',
  ],
  world_events: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/f4/Energetic_live_concert_performance_at_an_outdoor_music_festival_in_the_evening_with_vibrant_lights.jpg/960px-Energetic_live_concert_performance_at_an_outdoor_music_festival_in_the_evening_with_vibrant_lights.jpg',
    'https://upload.wikimedia.org/wikipedia/commons/3/30/BAALS_Music_Festival_2014_-_Crowd.png',
  ],
  other: [
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/0/01/Millennium_Bridge_from_Tate_Modern_-_2011-10-10.jpg/960px-Millennium_Bridge_from_Tate_Modern_-_2011-10-10.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b9/Canberra_%28AU%29%2C_Commonwealth_Avenue_Bridge_--_2019_--_1811.jpg/960px-Canberra_%28AU%29%2C_Commonwealth_Avenue_Bridge_--_2019_--_1811.jpg',
    'https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d9/London_Cityscape_%2C_The_Millennium_Bridge_And_Tate_Modern_-_geograph.org.uk_-_4194311.jpg/960px-London_Cityscape_%2C_The_Millennium_Bridge_And_Tate_Modern_-_geograph.org.uk_-_4194311.jpg',
  ],
};

function pickFallbackUrl(story) {
  const pool = THEMATIC_FALLBACKS[story.category] || THEMATIC_FALLBACKS.other;
  if (!pool || pool.length === 0) return null;
  const key = String(story.id || story.headline || '');
  let hash = 0;
  for (let i = 0; i < key.length; i += 1) {
    hash = (hash * 31 + key.charCodeAt(i)) >>> 0;
  }
  return pool[hash % pool.length];
}

/**
 * Componente editorial global de mídia:
 * 1. Tenta foto real da matéria (.retro-photo, P&B -> colorida no hover).
 * 2. Se faltar URL ou o CDN bloquear, exibe foto pública temática do Wikimedia Commons.
 * 3. Se ambos falharem offline, exibe gravura halftone SVG retrô do caderno.
 */
export default function StoryMedia({
  story,
  aspect = 'aspect-[16/10]',
  onClick,
  className = '',
}) {
  const [stage, setStage] = useState(story.image_url ? 0 : 1);
  const fallbackUrl = useMemo(() => pickFallbackUrl(story), [story]);
  const pal = getCategoryPalette(story.category);
  const domain = story.sources?.[0]?.domain || story.sources?.[0]?.name || 'Novo Nexo';
  const shortCat = pal.short || story.category_name || 'Caderno';

  const currentSrc =
    stage === 0 && story.image_url
      ? story.image_url
      : stage === 1 && fallbackUrl
        ? fallbackUrl
        : null;

  if (currentSrc) {
    const isIllustrative = stage === 1;
    return (
      <figure className={`relative overflow-hidden border border-[#cbc2af] bg-[#ebe4d5] ${className}`}>
        <img
          src={currentSrc}
          alt={story.headline}
          loading="lazy"
          decoding="async"
          referrerPolicy="no-referrer"
          onError={() => setStage((prev) => prev + 1)}
          onClick={onClick}
          className={`retro-photo w-full ${aspect} object-cover block ${onClick ? 'cursor-pointer' : ''}`}
        />
        {isIllustrative && (
          <figcaption className="pointer-events-none absolute bottom-1.5 right-1.5 px-1.5 py-0.5 bg-[#141413]/72 text-[#faf6ee] text-[8.5px] font-editorial-sans uppercase tracking-[0.08em]">
            Foto ilustrativa · {shortCat}
          </figcaption>
        )}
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
        <span className="text-[10px] font-editorial-sans font-bold uppercase tracking-[0.2em] text-[#3a3731]">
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

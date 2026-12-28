const WEEKDAYS = [
  'Domingo',
  'Segunda-feira',
  'Terça-feira',
  'Quarta-feira',
  'Quinta-feira',
  'Sexta-feira',
  'Sábado',
];

export const CATEGORY_ORDER = [
  'technology',
  'science',
  'markets',
  'energy',
  'health',
  'sports_entertainment',
  'world_events',
  'catholic',
];

/**
 * Identidade cromática por caderno, alinhada às diretrizes editoriais do Novo Nexo.
 * Tokens pensados para alto contraste tanto em temas claros quanto em tema escuro.
 */
export const CATEGORY_META = {
  technology: {
    label: 'Tecnologia e IA',
    short: 'Tecnologia',
    light: { accent: '#184e77', bg: 'rgba(24, 78, 119, 0.08)', border: 'rgba(24, 78, 119, 0.28)' },
    dark: { accent: '#60b0e8', bg: 'rgba(96, 176, 232, 0.12)', border: 'rgba(96, 176, 232, 0.30)' },
    soft: { accent: '#1d5678', bg: '#ebf2f6', border: '#c5d7e2' },
  },
  science: {
    label: 'Ciência e pesquisa',
    short: 'Ciência',
    light: { accent: '#1b6352', bg: 'rgba(27, 99, 82, 0.08)', border: 'rgba(27, 99, 82, 0.28)' },
    dark: { accent: '#4fd1a5', bg: 'rgba(79, 209, 165, 0.12)', border: 'rgba(79, 209, 165, 0.30)' },
    soft: { accent: '#1f6152', bg: '#eaf3f0', border: '#c4dcd5' },
  },
  markets: {
    label: 'Mercados e economia',
    short: 'Mercados',
    light: { accent: '#935a12', bg: 'rgba(147, 90, 18, 0.08)', border: 'rgba(147, 90, 18, 0.28)' },
    dark: { accent: '#e7b05f', bg: 'rgba(231, 176, 95, 0.12)', border: 'rgba(231, 176, 95, 0.30)' },
    soft: { accent: '#875414', bg: '#f7f0e6', border: '#e3d2b9' },
  },
  energy: {
    label: 'Energia e meio ambiente',
    short: 'Energia',
    light: { accent: '#a2431d', bg: 'rgba(162, 67, 29, 0.08)', border: 'rgba(162, 67, 29, 0.28)' },
    dark: { accent: '#ed8d64', bg: 'rgba(237, 141, 100, 0.12)', border: 'rgba(237, 141, 100, 0.30)' },
    soft: { accent: '#99411e', bg: '#f7ede8', border: '#e3cabf' },
  },
  health: {
    label: 'Saúde e medicina',
    short: 'Saúde',
    light: { accent: '#1f6f78', bg: 'rgba(31, 111, 120, 0.08)', border: 'rgba(31, 111, 120, 0.28)' },
    dark: { accent: '#56c4cf', bg: 'rgba(86, 196, 207, 0.12)', border: 'rgba(86, 196, 207, 0.30)' },
    soft: { accent: '#206870', bg: '#e9f3f4', border: '#c1dbde' },
  },
  sports_entertainment: {
    label: 'Esportes e entretenimento',
    short: 'Esportes',
    light: { accent: '#a6232b', bg: 'rgba(166, 35, 43, 0.08)', border: 'rgba(166, 35, 43, 0.28)' },
    dark: { accent: '#ee7b82', bg: 'rgba(238, 123, 130, 0.12)', border: 'rgba(238, 123, 130, 0.30)' },
    soft: { accent: '#99252c', bg: '#f8ecec', border: '#e6c5c7' },
  },
  world_events: {
    label: 'Festas, shows, eventos esportivos, feiras e eventos culturais',
    short: 'Eventos',
    light: { accent: '#9a2658', bg: 'rgba(154, 38, 88, 0.08)', border: 'rgba(154, 38, 88, 0.28)' },
    dark: { accent: '#e07aa6', bg: 'rgba(224, 122, 166, 0.12)', border: 'rgba(224, 122, 166, 0.30)' },
    soft: { accent: '#8c2652', bg: '#f7ecf1', border: '#e3c3d1' },
  },
  catholic: {
    label: 'Religião Católica',
    short: 'Fé Católica',
    light: { accent: '#5e2c6d', bg: 'rgba(94, 44, 109, 0.08)', border: 'rgba(94, 44, 109, 0.28)' },
    dark: { accent: '#c394d6', bg: 'rgba(195, 148, 214, 0.12)', border: 'rgba(195, 148, 214, 0.30)' },
    soft: { accent: '#592c66', bg: '#f2ecf4', border: '#d8c8de' },
  },
  radar: {
    label: 'Radar de Descobertas',
    short: 'Radar',
    light: { accent: '#22485c', bg: 'rgba(34, 72, 92, 0.08)', border: 'rgba(34, 72, 92, 0.28)' },
    dark: { accent: '#79b2cf', bg: 'rgba(121, 178, 207, 0.12)', border: 'rgba(121, 178, 207, 0.30)' },
    soft: { accent: '#244659', bg: '#ebf0f3', border: '#c5d3db' },
  },
};

export function getCategoryPalette(slug, mode = 'light') {
  const meta = CATEGORY_META[slug] || CATEGORY_META.radar;
  return {
    ...meta,
    ...(meta[mode] || meta.light),
  };
}

export function getConfidenceMeta(level, dark = false) {
  const key = (level || 'média').toLowerCase();
  if (key === 'alta') {
    return {
      label: 'Confiança alta',
      short: 'Alta',
      dot: dark ? '#4fd1a5' : '#1b6352',
      text: dark ? '#7be3be' : '#154f41',
      bg: dark ? 'rgba(79, 209, 165, 0.12)' : 'rgba(27, 99, 82, 0.09)',
      border: dark ? 'rgba(79, 209, 165, 0.28)' : 'rgba(27, 99, 82, 0.25)',
    };
  }
  if (key === 'limitada') {
    return {
      label: 'Confiança limitada',
      short: 'Limitada',
      dot: dark ? '#9ca3af' : '#6c665c',
      text: dark ? '#c2c8d1' : '#524d45',
      bg: dark ? 'rgba(156, 163, 175, 0.11)' : 'rgba(108, 102, 92, 0.09)',
      border: dark ? 'rgba(156, 163, 175, 0.26)' : 'rgba(108, 102, 92, 0.24)',
    };
  }
  return {
    label: 'Confiança média',
    short: 'Média',
    dot: dark ? '#e7b05f' : '#935a12',
    text: dark ? '#f0c684' : '#73450b',
    bg: dark ? 'rgba(231, 176, 95, 0.12)' : 'rgba(147, 90, 18, 0.09)',
    border: dark ? 'rgba(231, 176, 95, 0.28)' : 'rgba(147, 90, 18, 0.25)',
  };
}

export function loadEditionData() {
  // Adapter local (100% offline). Na futura versão online, esta função pode
  // ser substituída por uma chamada fetch('/api/editions/latest') ou JSON em CDN.
  const el = document.getElementById('novo-nexo-edition-data');
  if (!el) {
    throw new Error('Bloco de dados #novo-nexo-edition-data não encontrado.');
  }
  const raw = el.textContent?.trim() || '{}';
  // Não repetir o marcador inteiro aqui: o gerador troca todas as ocorrências pelo JSON.
  if (!raw || raw.startsWith('__EDITION_')) {
    return { stories: [], headlines: [], discoveries: [], trends: [] };
  }
  return JSON.parse(raw);
}

/**
 * Link público da matéria. `shareBase` só existe no site publicado (scripts/build_pages.py);
 * no arquivo local, compartilha a matéria original da fonte.
 */
export function getShareUrl(story, shareBase) {
  return shareBase ? `${shareBase}/${story.id}.html` : story.sources?.[0]?.url || '';
}

/** Matéria pedida no endereço (#materia=ID), usada por quem chega por um link compartilhado. */
export function getStoryFromHash(stories) {
  const id = window.location.hash.match(/^#materia=(.+)$/)?.[1];
  return (id && stories.find((s) => s.id === id)) || null;
}

/** Prefixo relativo para a raiz do site ('.', '..' ou '../../..'). */
export function getSiteRootPrefix(metadata) {
  if (typeof metadata?.archive_root_prefix === 'string' && metadata.archive_root_prefix.length > 0) {
    return metadata.archive_root_prefix;
  }
  const path = window.location.pathname || '';
  if (/\/editions\/\d{4}\/\d{2}\//.test(path)) return '../../..';
  if (path.includes('/editions/')) return '..';
  return '.';
}

/** URL relativa para abrir uma edição a partir da página atual. */
export function getEditionHref(entryOrSlug, metadata) {
  const root = getSiteRootPrefix(metadata);
  if (entryOrSlug && typeof entryOrSlug === 'object' && entryOrSlug.path) {
    return `${root}/${entryOrSlug.path}`;
  }
  const slug = typeof entryOrSlug === 'string' ? entryOrSlug : '';
  const match = slug.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (match) {
    return `${root}/editions/${match[1]}/${match[2]}/${slug}.html`;
  }
  return `${root}/editions/${slug}.html`;
}

/** Verifica se a página atual está dentro de /editions/ (e não na capa index.html). */
export function isInEditionsDir() {
  return (window.location.pathname || '').includes('/editions/');
}

export function formatDateBR(isoString, tz = 'America/Sao_Paulo') {
  if (!isoString) return 'Data não informada';
  const d = new Date(isoString);
  if (Number.isNaN(d.getTime())) return 'Data não informada';
  try {
    return new Intl.DateTimeFormat('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      timeZone: tz,
    }).format(d);
  } catch {
    return d.toLocaleDateString('pt-BR');
  }
}

export function formatDateTimeBR(isoString, tz = 'America/Sao_Paulo') {
  if (!isoString) return 'Não informado';
  const d = new Date(isoString);
  if (Number.isNaN(d.getTime())) return 'Não informado';
  try {
    const date = new Intl.DateTimeFormat('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      timeZone: tz,
    }).format(d);
    const time = new Intl.DateTimeFormat('pt-BR', {
      hour: '2-digit',
      minute: '2-digit',
      timeZone: tz,
    }).format(d);
    return `${date} · ${time}`;
  } catch {
    return d.toLocaleString('pt-BR');
  }
}

export function formatLongDateBR(isoString, tz = 'America/Sao_Paulo') {
  if (!isoString) return '';
  const d = new Date(isoString);
  if (Number.isNaN(d.getTime())) return '';
  try {
    const weekday = new Intl.DateTimeFormat('pt-BR', {
      weekday: 'long',
      timeZone: tz,
    }).format(d);
    const cap = weekday.charAt(0).toUpperCase() + weekday.slice(1);
    const dateStr = formatDateBR(isoString, tz);
    return `${cap}, ${dateStr}`;
  } catch {
    return `${WEEKDAYS[d.getDay()]}, ${formatDateBR(isoString, tz)}`;
  }
}

export function estimateReadMinutes(story) {
  const words = [story.headline, story.subtitle, story.body, story.why_it_matters]
    .filter(Boolean)
    .join(' ')
    .trim()
    .split(/\s+/).length;
  return Math.max(1, Math.ceil(words / 180));
}

export function groupStoriesByCategory(stories) {
  const buckets = new Map();
  for (const s of stories) {
    if (!buckets.has(s.category)) {
      buckets.set(s.category, {
        slug: s.category,
        name: s.category_name || (CATEGORY_META[s.category]?.label ?? s.category),
        short: CATEGORY_META[s.category]?.short ?? s.category_name ?? s.category,
        stories: [],
      });
    }
    buckets.get(s.category).stories.push(s);
  }

  const ordered = [];
  for (const slug of CATEGORY_ORDER) {
    if (buckets.has(slug)) {
      ordered.push(buckets.get(slug));
      buckets.delete(slug);
    }
  }
  for (const rest of buckets.values()) {
    ordered.push(rest);
  }
  return ordered;
}

export function getSourceQualityLabel(q) {
  if (q === 'A') return 'Nível A · Primária / referência';
  if (q === 'B') return 'Nível B · Veículo consolidado';
  if (q === 'C') return 'Nível C · Especializada';
  return `Nível ${q || '?'}`;
}

export function formatScore(score) {
  if (typeof score !== 'number' || Number.isNaN(score)) return '0,0';
  return score.toFixed(1).replace('.', ',');
}

export function splitTrendField(text, prefix) {
  if (!text) return '';
  const regex = new RegExp(`^${prefix}:\\s*`, 'i');
  return text.replace(regex, '').trim();
}

export function fixHeadlineBreaks(text) {
  if (!text) return '';
  return text
    .replace(/(\d)\s+(°C|°F|%|milhões|bilhões|trilhões|mil)\b/gi, '$1\u00A0$2')
    .replace(/\b(US\$|R\$)\s+(\d)/g, '$1\u00A0$2');
}

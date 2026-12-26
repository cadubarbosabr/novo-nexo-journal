import React, { useEffect, useState } from 'react';
import { loadEditionData, formatDateBR, getStoryFromHash } from './data/edition';
import StoryReaderModal from './components/StoryReaderModal';
import AtlasBroadsheet from './themes/AtlasBroadsheet';

function getInitialFontScale() {
  try {
    const saved = Number(window.localStorage.getItem('novo-nexo-font-scale'));
    if (saved >= 0.88 && saved <= 1.24) return saved;
  } catch {
    // silencia em ambientes sem storage
  }
  return 1;
}

function getInitialDarkMode() {
  try {
    return window.localStorage.getItem('novo-nexo-theme') === 'dark';
  } catch {
    return false;
  }
}

export default function App() {
  const [edition] = useState(() => loadEditionData());
  const [fontScale, setFontScale] = useState(getInitialFontScale);
  const [darkMode, setDarkMode] = useState(getInitialDarkMode);
  const [selectedStory, setSelectedStory] = useState(() => getStoryFromHash(edition.stories || []));

  const stories = edition.stories || [];
  const timezone = edition.timezone || 'America/Sao_Paulo';

  useEffect(() => {
    document.documentElement.style.setProperty('--font-scale', String(fontScale));
    try {
      window.localStorage.setItem('novo-nexo-font-scale', String(fontScale));
    } catch {
      // ignora
    }
  }, [fontScale]);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
    try {
      window.localStorage.setItem('novo-nexo-theme', darkMode ? 'dark' : 'light');
    } catch {
      // ignora se storage estiver indisponível
    }
  }, [darkMode]);

  useEffect(() => {
    const dateLabel = formatDateBR(edition.created_at, timezone);
    const demoSuffix = edition.edition_type === 'demo' ? ' (EDIÇÃO DE DEMONSTRAÇÃO)' : '';
    document.title = `NOVO NEXO | ${dateLabel}${demoSuffix}`;
  }, [edition.created_at, edition.edition_type, timezone]);

  const handleCloseStory = () => {
    setSelectedStory(null);
    // Sem isto, recarregar a página reabriria a matéria que veio no link compartilhado
    if (window.location.hash.startsWith('#materia=')) {
      window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
  };

  const handleDecreaseFont = () =>
    setFontScale((s) => Math.max(0.88, Math.round((s - 0.08) * 100) / 100));
  const handleIncreaseFont = () =>
    setFontScale((s) => Math.min(1.24, Math.round((s + 0.08) * 100) / 100));

  return (
    <>
      {/* inert: com a leitura aberta, o Tab não passeia pela página de trás */}
      <div inert={Boolean(selectedStory)}>
        <AtlasBroadsheet
          edition={edition}
          fontScale={fontScale}
          onDecreaseFont={handleDecreaseFont}
          onIncreaseFont={handleIncreaseFont}
          darkMode={darkMode}
          onToggleDarkMode={() => setDarkMode((prev) => !prev)}
          onOpenStory={setSelectedStory}
        />
      </div>

      <StoryReaderModal
        story={selectedStory}
        stories={stories}
        timezone={timezone}
        shareBase={edition.metadata?.share_base}
        darkMode={darkMode}
        fontScale={fontScale}
        onDecreaseFont={handleDecreaseFont}
        onIncreaseFont={handleIncreaseFont}
        onClose={handleCloseStory}
        onSelectStory={setSelectedStory}
      />
    </>
  );
}

import React, { useEffect, useState } from 'react';
import { loadEditionData, formatDateBR } from './data/edition';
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

export default function App() {
  const [edition] = useState(() => loadEditionData());
  const [fontScale, setFontScale] = useState(getInitialFontScale);
  const [selectedStory, setSelectedStory] = useState(null);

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
    const dateLabel = formatDateBR(edition.created_at, timezone);
    const demoSuffix = edition.edition_type === 'demo' ? ' (EDIÇÃO DE DEMONSTRAÇÃO)' : '';
    document.title = `NOVO NEXO | ${dateLabel}${demoSuffix}`;
  }, [edition.created_at, edition.edition_type, timezone]);

  const handleDecreaseFont = () =>
    setFontScale((s) => Math.max(0.88, Math.round((s - 0.08) * 100) / 100));
  const handleIncreaseFont = () =>
    setFontScale((s) => Math.min(1.24, Math.round((s + 0.08) * 100) / 100));

  return (
    <>
      <AtlasBroadsheet
        edition={edition}
        fontScale={fontScale}
        onDecreaseFont={handleDecreaseFont}
        onIncreaseFont={handleIncreaseFont}
        onOpenStory={setSelectedStory}
      />

      <StoryReaderModal
        story={selectedStory}
        stories={stories}
        timezone={timezone}
        fontScale={fontScale}
        onDecreaseFont={handleDecreaseFont}
        onIncreaseFont={handleIncreaseFont}
        onClose={() => setSelectedStory(null)}
        onSelectStory={setSelectedStory}
      />
    </>
  );
}

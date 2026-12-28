import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Calendar, ChevronLeft, ChevronRight } from 'lucide-react';
import { getEditionHref } from '../data/edition';

const MONTH_NAMES = [
  'Janeiro',
  'Fevereiro',
  'Março',
  'Abril',
  'Maio',
  'Junho',
  'Julho',
  'Agosto',
  'Setembro',
  'Outubro',
  'Novembro',
  'Dezembro',
];

const WEEKDAY_LABELS = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S'];

function parseMonthKey(dateStr) {
  if (!dateStr || dateStr.length < 7) return null;
  const year = Number(dateStr.slice(0, 4));
  const month = Number(dateStr.slice(5, 7));
  if (!year || !month) return null;
  return `${String(year).padStart(4, '0')}-${String(month).padStart(2, '0')}`;
}

function buildCalendarCells(year, monthIndex) {
  const firstDay = new Date(year, monthIndex, 1);
  const startWeekday = firstDay.getDay();
  const daysInMonth = new Date(year, monthIndex + 1, 0).getDate();
  const cells = [];

  for (let i = 0; i < startWeekday; i += 1) {
    cells.push(null);
  }
  for (let day = 1; day <= daysInMonth; day += 1) {
    const key = `${String(year).padStart(4, '0')}-${String(monthIndex + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    cells.push({ day, key });
  }
  return cells;
}

export default function EditionCalendarPicker({
  archiveList,
  currentDate,
  metadata,
  hasOlderArchived = false,
  archiveWindowDays = 20,
  inline = false,
}) {
  const [open, setOpen] = useState(inline);
  const containerRef = useRef(null);

  const byDate = useMemo(() => {
    const map = new Map();
    for (const item of archiveList) {
      map.set(item.date, item);
    }
    return map;
  }, [archiveList]);

  const monthKeys = useMemo(() => {
    const set = new Set();
    for (const item of archiveList) {
      const mk = parseMonthKey(item.date);
      if (mk) set.add(mk);
    }
    return Array.from(set).sort();
  }, [archiveList]);

  const initialMonth = parseMonthKey(currentDate) || monthKeys[monthKeys.length - 1] || '';
  const [activeMonth, setActiveMonth] = useState(initialMonth);

  useEffect(() => {
    if (initialMonth && !monthKeys.includes(activeMonth)) {
      setActiveMonth(initialMonth);
    }
  }, [initialMonth, monthKeys, activeMonth]);

  useEffect(() => {
    if (inline || !open) return;
    const onPointerDown = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    const onKeyDown = (e) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('mousedown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [inline, open]);

  if (!Array.isArray(archiveList) || archiveList.length === 0) return null;

  const currentItem = byDate.get(currentDate) || archiveList[0];
  const latestItem = archiveList.find((item) => !item.archived) || archiveList[0];
  const triggerLabel = currentItem.archived
    ? `Arquivo · ${currentItem.label}`
    : currentItem.date === latestItem.date
      ? `Hoje · ${currentItem.label}`
      : currentItem.label;

  const monthIdx = Math.max(0, monthKeys.indexOf(activeMonth));
  const selectedMonthKey = monthKeys[monthIdx] || activeMonth;
  const [yStr, mStr] = (selectedMonthKey || '').split('-');
  const year = Number(yStr) || new Date().getFullYear();
  const monthNumber = (Number(mStr) || 1) - 1;
  const cells = buildCalendarCells(year, monthNumber);
  const canPrev = monthIdx > 0;
  const canNext = monthIdx < monthKeys.length - 1;

  const handlePick = (item) => {
    if (!item) return;
    setOpen(false);
    window.location.href = getEditionHref(item, metadata);
  };

  const calendarCard = (
    <div
      className={[
        'bg-[#faf6ee] border border-[#141413] text-[#141413] normal-case tracking-normal',
        inline
          ? 'w-full p-2.5'
          : 'absolute right-0 top-full mt-1.5 z-50 w-64 p-3 shadow-xl',
      ].join(' ')}
      role="dialog"
      aria-label="Calendário de edições"
    >
      <div className="flex items-center justify-between gap-2 pb-2 mb-2 border-b border-[#cbc2af]">
        <button
          type="button"
          onClick={() => canPrev && setActiveMonth(monthKeys[monthIdx - 1])}
          disabled={!canPrev}
          aria-label="Mês anterior"
          className="w-6 h-6 inline-flex items-center justify-center border border-[#c8bfad] hover:bg-[#efe9dc] disabled:opacity-30 disabled:cursor-not-allowed cursor-pointer"
        >
          <ChevronLeft className="w-3.5 h-3.5" />
        </button>
        <span className="font-editorial-display text-sm font-bold text-[#141413]">
          {MONTH_NAMES[monthNumber]} {year}
        </span>
        <button
          type="button"
          onClick={() => canNext && setActiveMonth(monthKeys[monthIdx + 1])}
          disabled={!canNext}
          aria-label="Próximo mês"
          className="w-6 h-6 inline-flex items-center justify-center border border-[#c8bfad] hover:bg-[#efe9dc] disabled:opacity-30 disabled:cursor-not-allowed cursor-pointer"
        >
          <ChevronRight className="w-3.5 h-3.5" />
        </button>
      </div>

      <div className="grid grid-cols-7 gap-1 mb-1">
        {WEEKDAY_LABELS.map((w, idx) => (
          <span
            key={`${w}-${idx}`}
            className="text-center text-[0.68rem] font-editorial-sans font-bold uppercase text-[#6e675b]"
          >
            {w}
          </span>
        ))}
      </div>

      <div className="grid grid-cols-7 gap-1">
        {cells.map((cell, idx) => {
          if (!cell) {
            return <span key={`empty-${idx}`} aria-hidden="true" className="h-7" />;
          }
          const item = byDate.get(cell.key);
          const isCurrent = cell.key === currentItem.date;
          const isAvailable = Boolean(item);
          return (
            <button
              key={cell.key}
              type="button"
              disabled={!isAvailable}
              onClick={() => handlePick(item)}
              aria-label={isAvailable ? `Abrir edição de ${item.label}` : undefined}
              aria-current={isCurrent ? 'date' : undefined}
              title={
                isAvailable
                  ? item.archived
                    ? `Arquivo · ${item.label}`
                    : item.label
                  : undefined
              }
              className={[
                'h-7 w-full text-[0.75rem] font-editorial-mono tabular-nums inline-flex items-center justify-center transition-colors border',
                isCurrent
                  ? 'bg-[#141413] text-[#faf6ee] border-[#141413] font-bold cursor-pointer'
                  : isAvailable
                    ? 'bg-[#efe9dc] text-[#141413] border-[#c8bfad] hover:bg-[#1b2a41] hover:text-[#faf6ee] hover:border-[#1b2a41] font-semibold cursor-pointer'
                    : 'bg-transparent text-[#b0a899] border-transparent cursor-default',
              ].join(' ')}
            >
              {cell.day}
            </button>
          );
        })}
      </div>

      <div className="mt-2.5 pt-2 border-t border-[#d6cfc2] flex flex-col gap-1.5">
        {latestItem && latestItem.date !== currentItem.date && (
          <button
            type="button"
            onClick={() => handlePick(latestItem)}
            className="w-full py-1 text-[0.72rem] font-editorial-sans font-bold uppercase tracking-[0.08em] bg-[#1b2a41] text-[#faf6ee] hover:bg-[#141413] transition-colors cursor-pointer"
          >
            Ir para hoje ({latestItem.label})
          </button>
        )}
        {hasOlderArchived && (
          <p className="text-[0.68rem] font-editorial-sans leading-snug text-[#666055] text-center">
            Últimos {archiveWindowDays} dias. Use a busca para edições anteriores.
          </p>
        )}
      </div>
    </div>
  );

  if (inline) {
    return calendarCard;
  }

  return (
    <div ref={containerRef} className="relative inline-flex items-center shrink-0">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-haspopup="dialog"
        aria-expanded={open}
        aria-label="Selecionar edição no calendário"
        title={
          hasOlderArchived
            ? `Mostrando os últimos ${archiveWindowDays} dias. Edições mais antigas podem ser encontradas pela busca.`
            : 'Abrir calendário de edições'
        }
        className="inline-flex items-center gap-1.5 bg-[#faf6ee] border border-[#c8bfad] hover:border-[#141413] px-2.5 h-6 text-[0.75rem] font-editorial-sans font-semibold normal-case tracking-normal text-[#141413] focus:outline-none focus:border-[#141413] cursor-pointer"
      >
        <Calendar className="w-3 h-3 text-[#1b2a41] shrink-0" />
        <span>{triggerLabel}</span>
      </button>
      {open && calendarCard}
    </div>
  );
}

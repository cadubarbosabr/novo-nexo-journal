import React from 'react';

const ARTS = import.meta.glob('./art/*.jsx', { eager: true, import: 'default' });

/**
 * Arte do doodle dentro do banner. No desktop ocupa as laterais livres do logotipo;
 * em telas menores vira uma faixa acima dos textos. Nunca intercepta cliques.
 *
 * A arte recebe `side` ('left' | 'right' | 'strip'), `date` (YYYY-MM-DD) e `darkMode`.
 */
export default function Doodle({ doodle, date, darkMode }) {
  const Art = ARTS[`./art/${doodle.id}.jsx`];
  if (!Art) return null;
  const sideClass = 'hidden lg:block absolute -top-6 bottom-0 w-[calc((100%-37rem)/2)]';
  return (
    <div role="img" aria-label={doodle.alt} data-doodle={doodle.id} className="no-print pointer-events-none">
      <div className={`${sideClass} left-0`}>
        <Art side="left" date={date} darkMode={darkMode} />
      </div>
      <div className={`${sideClass} right-0`}>
        <Art side="right" date={date} darkMode={darkMode} />
      </div>
      <div className="lg:hidden h-24 md:h-32 mb-3 overflow-hidden">
        <Art side="strip" date={date} darkMode={darkMode} />
      </div>
    </div>
  );
}

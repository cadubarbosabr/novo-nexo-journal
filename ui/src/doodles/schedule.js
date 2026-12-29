import { DOODLES } from './config.js';

/** Dia corrente em São Paulo (YYYY-MM-DD), qualquer que seja o fuso do leitor. */
export function todayInSaoPaulo(now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/Sao_Paulo',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).formatToParts(now);
  const get = (type) => parts.find((p) => p.type === type).value;
  return `${get('year')}-${get('month')}-${get('day')}`;
}

/** Data usada pelo banner. `?data=YYYY-MM-DD` no endereço simula outro dia. */
export function resolveDate(search = '', now = new Date()) {
  const simulated = new URLSearchParams(search).get('data');
  return /^\d{4}-\d{2}-\d{2}$/.test(simulated || '') ? simulated : todayInSaoPaulo(now);
}

function inPeriod(date, [start, end]) {
  const day = date.slice(-start.length); // compara MM-DD com MM-DD e YYYY-MM-DD com YYYY-MM-DD
  return start <= end ? day >= start && day <= end : day >= start || day <= end;
}

/** Doodle do dia, ou null para manter o banner normal. */
export function pickDoodle(date, doodles = DOODLES) {
  return doodles.find((d) => d.periods.some((period) => inPeriod(date, period))) || null;
}

/** Períodos móveis, já calculados para os próximos anos. Usados em config.js. */

const YEARS = Array.from({ length: 40 }, (_, i) => 2026 + i);
const iso = (year, month, day) => new Date(Date.UTC(year, month - 1, day)).toISOString().slice(0, 10);

/** Domingo de Páscoa (cálculo gregoriano): [mês, dia]. */
function easter(y) {
  const a = y % 19;
  const b = Math.floor(y / 100);
  const c = y % 100;
  const h = (19 * a + b - (b >> 2) - Math.floor((8 * b + 13) / 25) + 15) % 30;
  const l = (32 + 2 * (b % 4) + 2 * (c >> 2) - h - (c % 4)) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const n = h + l - 7 * m + 114;
  return [Math.floor(n / 31), (n % 31) + 1];
}

/** De `from` a `to` dias em relação à Páscoa (negativo = antes). */
export const aroundEaster = (from, to) =>
  YEARS.map((y) => {
    const [month, day] = easter(y);
    return [iso(y, month, day + from), iso(y, month, day + to)];
  });

/** Véspera e 2º domingo do mês (Dia das Mães e Dia dos Pais). */
export const secondSundayWeekend = (month) =>
  YEARS.map((y) => {
    const day = 14 - ((new Date(Date.UTC(y, month - 1, 1)).getUTCDay() + 6) % 7);
    return [iso(y, month, day - 1), iso(y, month, day)];
  });

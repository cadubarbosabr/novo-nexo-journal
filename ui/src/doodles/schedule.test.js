import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { DOODLES } from './config.js';
import { pickDoodle, resolveDate, todayInSaoPaulo } from './schedule.js';

const idOn = (date, doodles) => pickDoodle(date, doodles)?.id ?? null;

for (const date of ['2026-12-29', '2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02', '2030-12-31']) {
  test(`${date}: doodle de Ano Novo`, () => assert.equal(idOn(date), 'ano-novo'));
}

for (const date of ['2026-12-28', '2027-01-03', '2027-07-15']) {
  test(`${date}: banner normal`, () => assert.equal(idOn(date), null));
}

// Primeiro e último dia de cada período em 2027: [id, início, fim]
const YEAR_2027 = [
  ['carnaval', '02-06', '02-10'],
  ['dia-da-mulher', '03-08', '03-08'],
  ['pascoa', '03-26', '03-28'],
  ['tiradentes', '04-21', '04-21'],
  ['dia-da-terra', '04-22', '04-22'],
  ['dia-do-trabalho', '05-01', '05-01'],
  ['dia-das-maes', '05-08', '05-09'],
  ['dia-dos-namorados', '06-12', '06-12'],
  ['festas-juninas', '06-13', '06-29'],
  ['dia-dos-pais', '08-07', '08-08'],
  ['independencia', '09-07', '09-07'],
  ['primavera', '09-22', '09-23'],
  ['criancas-aparecida', '10-12', '10-12'],
  ['proclamacao-da-republica', '11-15', '11-15'],
  ['consciencia-negra', '11-20', '11-20'],
  ['natal', '12-18', '12-25'],
];

test('2027, dia a dia: cada doodle só no seu período e banner normal no resto', () => {
  for (let d = new Date('2027-01-03T12:00:00Z'); d < new Date('2027-12-29T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 1)) {
    const date = d.toISOString().slice(0, 10);
    const day = date.slice(5);
    const expected = YEAR_2027.find(([, start, end]) => day >= start && day <= end)?.[0] ?? null;
    assert.equal(idOn(date), expected, date);
  }
});

test('datas móveis seguem o calendário dos próximos anos', () => {
  assert.equal(idOn('2028-02-29'), 'carnaval');
  assert.equal(idOn('2028-04-16'), 'pascoa');
  assert.equal(idOn('2029-04-01'), 'pascoa');
  assert.equal(idOn('2028-05-14'), 'dia-das-maes');
  assert.equal(idOn('2029-08-12'), 'dia-dos-pais');
  assert.equal(idOn('2030-04-21'), 'pascoa'); // coincide com Tiradentes: vale o primeiro da lista
});

test('entra, vira o ano e sai à meia-noite de São Paulo, não na de UTC', () => {
  const at = (iso) => todayInSaoPaulo(new Date(iso));
  assert.equal(at('2026-12-29T02:59:59Z'), '2026-12-28');
  assert.equal(at('2026-12-29T03:00:00Z'), '2026-12-29');
  assert.equal(at('2027-01-01T02:59:59Z'), '2026-12-31');
  assert.equal(at('2027-01-01T03:00:00Z'), '2027-01-01');
  assert.equal(at('2027-01-03T02:59:59Z'), '2027-01-02');
  assert.equal(at('2027-01-03T03:00:00Z'), '2027-01-03');
});

test('?data= simula o dia e valor inválido é ignorado', () => {
  const now = new Date('2026-06-15T12:00:00Z');
  assert.equal(resolveDate('?data=2026-12-31', now), '2026-12-31');
  assert.equal(resolveDate('?data=amanha', now), '2026-06-15');
  assert.equal(resolveDate('', now), '2026-06-15');
});

test('data móvel vale só no ano cadastrado', () => {
  const doodles = [{ id: 'movel', periods: [['2027-03-26', '2027-03-28']] }];
  assert.equal(idOn('2027-03-28', doodles), 'movel');
  assert.equal(idOn('2028-03-28', doodles), null);
});

test('todo doodle cadastrado tem sua arte', () => {
  for (const { id } of DOODLES) {
    assert.ok(existsSync(new URL(`./art/${id}.jsx`, import.meta.url)), id);
  }
});

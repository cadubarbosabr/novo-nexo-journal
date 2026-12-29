import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { DOODLES } from './config.js';
import { pickDoodle, resolveDate, todayInSaoPaulo } from './schedule.js';

const idOn = (date, doodles) => pickDoodle(date, doodles)?.id ?? null;

for (const date of ['2026-12-29', '2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02', '2030-12-31']) {
  test(`${date}: doodle de Ano Novo`, () => assert.equal(idOn(date), 'ano-novo'));
}

for (const date of ['2026-12-28', '2027-01-03', '2027-06-15']) {
  test(`${date}: banner normal`, () => assert.equal(idOn(date), null));
}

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

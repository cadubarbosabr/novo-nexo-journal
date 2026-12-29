/**
 * Doodles do banner da home. Para cadastrar uma nova data:
 *   1. adicione um item aqui;
 *   2. crie a arte em `art/<id>.jsx` (use `art/ano-novo.jsx` como modelo).
 *
 * `periods`: lista de [início, fim], com os 2 dias incluídos, no fuso America/Sao_Paulo.
 *   'MM-DD'       repete todo ano e pode atravessar a virada (['12-29', '01-02']);
 *   'YYYY-MM-DD'  vale só naquele ano, para datas móveis como Carnaval e Páscoa.
 * Se 2 períodos coincidirem, vale o primeiro da lista.
 */
export const DOODLES = [
  {
    id: 'ano-novo',
    alt: 'Ilustração de Ano Novo: fogos sobre o mar e um barquinho de papel jornal',
    periods: [['12-29', '01-02']],
  },
];

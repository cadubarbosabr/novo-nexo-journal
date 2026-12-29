import { aroundEaster, secondSundayWeekend } from './dates.js';

/**
 * Doodles do banner da home. Para cadastrar uma nova data:
 *   1. adicione um item aqui;
 *   2. crie a arte em `art/<id>.jsx` (use `art/dia-dos-pais.jsx` como modelo).
 *
 * `periods`: lista de [início, fim], com os 2 dias incluídos, no fuso America/Sao_Paulo.
 *   'MM-DD'       repete todo ano e pode atravessar a virada (['12-29', '01-02']);
 *   'YYYY-MM-DD'  vale só naquele ano. Datas móveis usam os cálculos de dates.js.
 * Se 2 períodos coincidirem, vale o primeiro da lista.
 */
export const DOODLES = [
  {
    id: 'ano-novo',
    alt: 'Ilustração de Ano Novo: fogos sobre o mar e um barquinho de papel jornal',
    periods: [['12-29', '01-02']],
  },
  {
    id: 'carnaval',
    alt: 'Ilustração de Carnaval: máscara com plumas, pandeiro, confete e serpentina',
    periods: aroundEaster(-50, -46), // de sábado à Quarta-feira de Cinzas
  },
  {
    id: 'pascoa',
    alt: 'Ilustração de Páscoa: cruz ao amanhecer, coelho e ovos decorados',
    periods: aroundEaster(-2, 0), // da Sexta-feira Santa ao domingo
  },
  {
    id: 'dia-da-mulher',
    alt: 'Ilustração do Dia da Mulher: flores que formam o símbolo feminino',
    periods: [['03-08', '03-08']],
  },
  {
    id: 'tiradentes',
    alt: 'Ilustração de Tiradentes: igreja colonial entre montanhas e a bandeira dos inconfidentes',
    periods: [['04-21', '04-21']],
  },
  {
    id: 'dia-da-terra',
    alt: 'Ilustração do Dia da Terra: o planeta como copa de uma árvore, com mata e aves',
    periods: [['04-22', '04-22']],
  },
  {
    id: 'dia-do-trabalho',
    alt: 'Ilustração do Dia do Trabalho: engrenagens e ferramentas de várias profissões',
    periods: [['05-01', '05-01']],
  },
  {
    id: 'dia-das-maes',
    alt: 'Ilustração do Dia das Mães: ave com os filhotes no ninho e um vaso de flores',
    periods: secondSundayWeekend(5),
  },
  {
    id: 'dia-dos-namorados',
    alt: 'Ilustração do Dia dos Namorados: casal de pássaros no fio e uma carta de amor',
    periods: [['06-12', '06-12']],
  },
  {
    id: 'festas-juninas',
    alt: 'Ilustração de Festa Junina: bandeirinhas, fogueira, milho e chapéu de palha',
    periods: [['06-13', '06-29']],
  },
  {
    id: 'dia-dos-pais',
    alt: 'Ilustração do Dia dos Pais: barco de papel grande e barquinho lado a lado, com uma pipa',
    periods: secondSundayWeekend(8),
  },
  {
    id: 'independencia',
    alt: 'Ilustração da Independência do Brasil: bandeira, palmeiras e o riacho do Ipiranga',
    periods: [['09-07', '09-07']],
  },
  {
    id: 'primavera',
    alt: 'Ilustração da primavera: ipê-amarelo, flores, borboletas e beija-flor',
    periods: [['09-22', '09-23']],
  },
  {
    id: 'criancas-aparecida',
    alt: 'Ilustração de 12 de outubro: brinquedos do Dia das Crianças e Nossa Senhora Aparecida',
    periods: [['10-12', '10-12']],
  },
  {
    id: 'proclamacao-da-republica',
    alt: 'Ilustração da Proclamação da República: Cruzeiro do Sul, ramos de louro e o ano de 1889',
    periods: [['11-15', '11-15']],
  },
  {
    id: 'consciencia-negra',
    alt: 'Ilustração da Consciência Negra: baobá ao pôr do sol, atabaques e estampa geométrica africana',
    periods: [['11-20', '11-20']],
  },
  {
    id: 'natal',
    alt: 'Ilustração de Natal: presépio sob a estrela, árvore enfeitada e presentes',
    periods: [['12-18', '12-25']],
  },
];

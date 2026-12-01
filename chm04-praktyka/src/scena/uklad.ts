// Rozmieszczenie sprzętu na stole-wyspie. Id muszą odpowiadać polu "sprzet" w krokach procedur.
// Laborant stoi ZA stołem (ujemne z), twarzą do kamery – widać jego ręce i sprzęt.

export const BLAT = 0.9;
/** Gdzie stoi laborant (oś z). */
export const Z_LABORANTA = -0.55;
/** Wyspa: zakres x i z blatu. */
export const WYSPA = { x0: -2.15, x1: 1.95, z0: -0.3, z1: 0.48 };

export const POZYCJE: Record<string, [number, number, number]> = {
  zlew: [-1.75, BLAT, 0.08],
  waga: [-1.05, BLAT, 0.05],
  kolba: [-0.4, BLAT, 0.06],
  statyw: [0.3, BLAT, 0.02],
  zlewka: [0.95, BLAT, 0.06],
  odpady: [1.55, BLAT, 0.04],
  stol: [0.62, BLAT, 0.1],
  /** Przyrząd (refraktometr, polarymetr, spektrofotometr) – stoi w miejscu statywu. */
  przyrzad: [0.3, BLAT, -0.1],
  /** Rurka polarymetryczna / kuwety obok przyrządu. */
  rurka: [-0.05, BLAT, 0.05],
  /** Wyposażenie zależne od zadania (tylna część blatu, bliżej laboranta). */
  plyta: [-0.72, BLAT, -0.14],
  butelka: [-0.72, BLAT, -0.14],
  miarowa: [-0.2, BLAT, -0.17],
  saczenie: [1.25, BLAT, -0.1],
  probowki: [0.62, BLAT, -0.16],
  konduktometr: [1.3, BLAT, -0.12],
  termometr: [0.95, BLAT, 0.06],
};

export const NAZWY_SPRZETU: Record<string, string> = {
  zlew: 'zlew',
  waga: 'waga',
  kolba: 'kolba stożkowa',
  statyw: 'biureta',
  zlewka: 'zlewka',
  odpady: 'odpady ciekłe',
};

export const NAZWY_WYPOSAZENIA: Record<string, string> = {
  plyta: 'płyta grzewcza',
  butelka: 'butelka tlenowa',
  miarowa: 'kolby miarowe',
  saczenie: 'zestaw do sączenia',
  probowki: 'probówki',
  konduktometr: 'konduktometr',
};

export const NAZWY_PRZYRZADOW: Record<string, string> = {
  refraktometr: 'refraktometr Abbego',
  polarymetr: 'polarymetr',
  spektrofotometr: 'spektrofotometr',
};

/** Biureta: wysokość końcówki nad blatem i długość rurki. */
export const BIURETA = { dol: 0.25, dlugosc: 0.5 };
export const BIURETA_GORA = BLAT + BIURETA.dol + 0.07 + BIURETA.dlugosc;

/** Barwy roztworów w kolbie / zlewce. */
export const BARWY: Record<string, string> = {
  bezbarwny: '#b9dcee',
  zolty: '#f2bd1d',
  pomaranczowy: '#ee7c52',
  roztwor: '#dfe9ec',
  niebieskozielony: '#2aa58f',
  titrant: '#a9d3ea',
  rozowy: '#f29bbb',
  malinowy: '#d6336c',
  slomkowy: '#efe2a0',
  brunatny: '#9c5a2c',
  granatowy: '#2b3a67',
  ceglasty: '#c9683a',
  fioletowy: '#7b4bb3',
  niebieski: '#2f7fd6',
  czerwony: '#e0483e',
  zielony: '#4c9f5f',
};

export const gladko = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

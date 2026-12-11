// Każdy losowany pomiar, który trzeba przepisać do karty, musi być gdzieś pokazany (wyświetlacz, biureta, okular…).
import { expect, it } from 'vitest';
import type { Poziom } from './typy';

const poziomy = Object.values(import.meta.glob<{ default: Poziom }>('../procedury/*.json', { eager: true })).map((m) => m.default);

it('każdy pomiar do przepisania ma odczyt', () => {
  const brak: string[] = [];
  for (const p of poziomy) {
    const k = p.karta;
    if (!k) continue;
    const pokazane = new Set(k.odczyty.map((o) => ('id' in o ? o.id : '')));
    const losowe = new Set(k.losuj.filter((l) => (l.od !== undefined || l.wybierz || l.szum) && !(l as { ukryty?: boolean }).ukryty).map((l) => l.id));
    for (const kr of k.kryteria)
      for (const s of kr.sprawdz)
        if (s.typ === 'liczba' && losowe.has(s.wzor) && !pokazane.has(s.wzor)) brak.push(`${p.id}: ${s.pole} (${s.wzor})`);
  }
  expect(brak).toEqual([]);
});

it('wskazania wyświetlaczy (pH-metr, termometr, absorbancja) pokazują się w laboratorium przy pomiarze', () => {
  const brak: string[] = [];
  for (const p of poziomy) {
    const k = p.karta;
    if (!k) continue;
    const pokazywane = new Set(p.kroki.flatMap((x) => x.pokaz ?? []));
    for (const id of pokazywane) if (!k.odczyty.some((o) => 'id' in o && o.id === id)) brak.push(`${p.id}: pokaz ${id} bez odczytu`);
    for (const o of k.odczyty)
      if ((o.typ === 'wyswietlacz' || o.typ === 'papierek') && !pokazywane.has(o.id) && o.id !== p.scena?.masaWagi) brak.push(`${p.id}: ${o.id} niepokazany`);
  }
  expect(brak).toEqual([]);
});

#!/usr/bin/env node
// Backend historii cen Blask.
// Codziennie dopisuje najniższą cenę każdego produktu do renderer/history.js.
// Zapisuje wyłącznie ceny z feedów sklepów (nigdy demo). Trzyma ostatnie 400 dni.
// Uruchamiany w chmurze (GitHub Action) — magazynem jest repo (git).

import { readFileSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = path.dirname(fileURLToPath(import.meta.url));
const rendererDir = path.join(here, "..", "renderer");
const histFile = path.join(rendererDir, "history.js");
const KEEP_DAYS = 400;

// ── wczytaj produkty (feed.js nadpisuje data.js, jak w aplikacji) ──
const ctx = {};
vm.createContext(ctx);
vm.runInContext(readFileSync(path.join(rendererDir, "data.js"), "utf8"), ctx);
if (existsSync(path.join(rendererDir, "feed.js")))
  vm.runInContext(readFileSync(path.join(rendererDir, "feed.js"), "utf8"), ctx);
const P = ctx.P;

// Bez feedów w bazie są ceny demo — nie wolno zapisywać ich jako historii.
if (!(ctx.FEED_P && ctx.FEED_P.length)) {
  console.log("Brak prawdziwych cen (feed.js pusty) — historii nie zapisuję.");
  process.exit(0);
}

const DIAC = { "ł":"l","ó":"o","ą":"a","ę":"e","ś":"s","ż":"z","ź":"z","ć":"c","ń":"n" };
const key = s => (s || "").toLowerCase().replace(/[łóąęśżźćń]/g, m => DIAC[m] || m).replace(/[^a-z0-9]+/g, "");
const today = new Date().toISOString().slice(0, 10);

// najniższa dostępna cena produktu
function lowOf(p) {
  const prices = Object.values(p.o).map(o => o.p).filter(x => x > 0);
  return prices.length ? Math.min(...prices) : 0;
}
// ── wczytaj dotychczasową historię ──
let HIST = {};
if (existsSync(histFile)) {
  const hctx = {};
  vm.createContext(hctx);
  vm.runInContext(readFileSync(histFile, "utf8"), hctx);
  if (hctx.HISTORY_REAL) HIST = hctx.PRICE_HISTORY || {};   // stare dane demo odrzucamy
}

let appended = 0;
for (const p of P) {
  const k = key(p.brand + p.name);
  const base = lowOf(p);
  if (!base) continue;
  let series = HIST[k];
  if (!series) series = [];
  if (!series.length || series[series.length - 1][0] !== today) {          // dopisz dzisiejszy punkt
    series.push([today, base]);
    appended++;
  } else {
    series[series.length - 1][1] = base;                 // aktualizuj dzisiejszy
  }
  if (series.length > KEEP_DAYS) series = series.slice(-KEEP_DAYS);
  HIST[k] = series;
}

writeFileSync(histFile,
  "// Wygenerowane przez sync/history.mjs — " + today + ". Historia najniższych cen.\n" +
  "// Klucz = znormalizowana marka+nazwa. Wartość = [[data, cena], ...].\n" +
  "var HISTORY_REAL = true;\nvar PRICE_HISTORY = " + JSON.stringify(HIST) + ";\n");

console.log(`Historia cen: ${Object.keys(HIST).length} produktów (dopisane dziś: ${appended}). Zapisano renderer/history.js`);

// Gra w JEDNYM pliku HTML do grania bez internetu (np. w samolocie).
// Bierze zbudowany artefakt (npm run artefakt) i wkleja do strony: skrypt gry, style
// oraz wszystkie pliki z zasoby/ (modele, tekstury, strony arkuszy) jako base64.
// Mała wstawka na początku podmienia adresy „zasoby/…” w fetch/XHR/<img> na dane z pliku.
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { extname, join, relative } from 'node:path';

const ZRODLO = 'artefakt';
const WYJSCIE = process.argv[2] ?? 'Lab-CHM04-offline.html';

const TYPY = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json', '.gltf': 'model/gltf+json', '.wasm': 'application/octet-stream', '.hdr': 'application/octet-stream', '.bin': 'application/octet-stream' };

function pliki(kat) {
  return readdirSync(kat).flatMap((n) => {
    const p = join(kat, n);
    return statSync(p).isDirectory() ? pliki(p) : [p];
  });
}

const zasoby = {};
for (const p of pliki(join(ZRODLO, 'zasoby'))) {
  const klucz = relative(ZRODLO, p).split('\\').join('/');
  zasoby[klucz] = [TYPY[extname(p).toLowerCase()] ?? 'application/octet-stream', readFileSync(p).toString('base64')];
}

const strona = readFileSync(join(ZRODLO, 'index.html'), 'utf8');
const plikJs = strona.match(/src="(assets\/[^"]+\.js)"/)[1];
const js = readFileSync(join(ZRODLO, plikJs), 'utf8').replace(/<\/script/gi, '<\\/script');
const styl = strona.match(/<style>([\s\S]*?)<\/style>/)[1];

const wstawka = `
(() => {
  const Z = window.__ZASOBY;
  const gotowe = {};
  const znajdz = (adres) => {
    const u = String(adres);
    const i = u.lastIndexOf('zasoby/');
    if (i < 0) return null;
    const k = decodeURIComponent(u.slice(i).split(/[?#]/)[0]);
    if (!Z[k]) return null;
    if (!gotowe[k]) {
      const [typ, b64] = Z[k];
      const bin = atob(b64);
      const bajty = new Uint8Array(bin.length);
      for (let j = 0; j < bin.length; j++) bajty[j] = bin.charCodeAt(j);
      gotowe[k] = URL.createObjectURL(new Blob([bajty], { type: typ }));
    }
    return gotowe[k];
  };
  const f0 = window.fetch.bind(window);
  window.fetch = (wej, opcje) => {
    const u = typeof wej === 'string' ? wej : wej instanceof URL ? wej.href : wej && wej.url;
    const b = u && znajdz(u);
    return f0(b || wej, opcje);
  };
  const o0 = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function (m, u, ...r) { return o0.call(this, m, znajdz(u) || u, ...r); };
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', { get() { return d.get.call(this); }, set(v) { d.set.call(this, znajdz(v) || v); }, configurable: true });
  const s0 = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (n, v) { return s0.call(this, n, n === 'src' && this instanceof HTMLImageElement ? znajdz(v) || v : v); };
})();
`;

const html = `<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Lab CHM.04 (offline)</title>
<style>${styl}</style>
</head>
<body>
<div id="root"></div>
<script>window.__ZASOBY = ${JSON.stringify(zasoby)};</script>
<script>${wstawka}</script>
<script type="module">${js}</script>
</body>
</html>
`;
writeFileSync(WYJSCIE, html);
console.log(`${WYJSCIE}: ${(Buffer.byteLength(html) / 1e6).toFixed(1)} MB, plików z zasoby/: ${Object.keys(zasoby).length}`);

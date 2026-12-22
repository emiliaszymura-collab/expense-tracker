#!/usr/bin/env node
// Generuje statyczne podstrony składów: renderer/sklad/<produkt>-<ean>.html,
// strony marek, spis i sitemap.xml. Dzięki nim Google widzi każdy skład osobno.
// Treść zależy tylko od danych produktu, więc codzienny import zmienia tylko to, co nowe.
import { readFileSync, writeFileSync, mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const SITE = "https://blaskceny.pl";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "renderer");
const OUT = path.join(R, "sklad");
const ctx = vm.createContext({});
for (const f of ["inci.js", "catalog.js"]) vm.runInContext(readFileSync(path.join(R, f), "utf8"), ctx);
const { FEED_CATALOG, parseInci, inciFlag } = ctx;

const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const slug = s => s.toLowerCase().replace(/ł/g, "l").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 70).replace(/-+$/, "");
const uniq = a => [...new Set(a)];
const plural = (n, a, b, c) => n === 1 ? a : (n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14) ? b : c);

const seen = new Set(), items = [];
for (const x of FEED_CATALOG) {
  if (!x.ing || !/^\d{8,14}$/.test(x.ean) || seen.has(x.ean)) continue;
  const list = [...parseInci(x.ing)];
  if (list.length < 4) continue;
  seen.add(x.ean);
  const b = x.brand.toLowerCase(), n = x.name.trim();
  const title = n.toLowerCase().startsWith(b) ? n : `${x.brand} ${n}`;
  items.push({ ...x, list, title, cut: x.ing.length >= 1500, file: `${slug(title)}-${x.ean}.html` });
}
const brands = new Map();
for (const x of items) { if (!brands.has(x.brand)) brands.set(x.brand, []); brands.get(x.brand).push(x); }
const brandFile = b => `marka-${slug(b)}.html`;

const CSS = `*{box-sizing:border-box}body{margin:0;color:#1D1D1F;font:16px/1.55 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif}main,header,footer{max-width:760px;margin:0 auto;padding:0 20px}header{padding-block:18px}a{color:#8A6100}header a{font-weight:700;font-size:21px;letter-spacing:-.03em;color:#1D1D1F;text-decoration:none}h1{font-size:clamp(26px,6vw,36px);line-height:1.12;letter-spacing:-.02em;margin:18px 0 6px;overflow-wrap:anywhere}h2{font-size:20px;letter-spacing:-.02em;margin:34px 0 10px}.m{color:#6E6E73}.c{display:flex;flex-wrap:wrap;gap:7px;padding:0;margin:0;list-style:none}.c li{background:#F5F5F7;border-radius:9px;padding:6px 10px;font-size:14px;overflow-wrap:anywhere}.c .g{background:#EBF6EE;color:#1F7A44}.c .w{background:#FBEFC8;color:#6b4b00}.b{display:inline-block;background:#F2E6A0;color:#1D1D1F;font-weight:700;border-radius:999px;padding:13px 24px;text-decoration:none;margin-top:26px}ul.l{padding-left:20px}ul.l li{margin:5px 0;overflow-wrap:anywhere}footer{padding-block:40px;font-size:14px;color:#6E6E73}`;
const page = (title, desc, file, body, ld) => `<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title)}</title><meta name="description" content="${esc(desc)}"><link rel="canonical" href="${SITE}/sklad/${file}">
<link rel="icon" href="../favicon.svg"><link rel="stylesheet" href="styl.css">${ld ? `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, "\\u003c")}</script>` : ""}</head>
<body><header><a href="../index.html">blask.</a></header><main>${body}</main>
<footer>Składy pochodzą z <a href="https://pl.openbeautyfacts.org">Open Beauty Facts</a> (licencja ODbL) i mogą być nieaktualne. Przy alergii zawsze sprawdź opakowanie. <a href="index.html">Wszystkie marki</a></footer></body></html>
`;

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });
writeFileSync(path.join(OUT, "styl.css"), CSS);

for (const x of items) {
  const fl = x.list.map(n => [n, inciFlag(n)]);
  const good = uniq(fl.filter(f => f[1]?.cls === "f-good").map(f => f[1].t)), warn = uniq(fl.filter(f => f[1] && f[1].cls !== "f-good").map(f => f[1].t));
  const sib = brands.get(x.brand), at = sib.indexOf(x), near = [1, 2, 3, 4, 5, 6].map(d => sib[(at + d) % sib.length]).filter(y => y !== x);
  const n = x.list.length;
  const body = `<h1>${esc(x.title)}: skład</h1><p class="m">${esc([x.brand, x.cat, x.vol].filter(Boolean).join(" · "))} · EAN ${x.ean}</p>
<p>W składzie ${x.cut ? "co najmniej " : ""}${n} ${plural(n, "pozycja", "pozycje", "pozycji")}. Na początku: ${esc(x.list.slice(0, 3).join(", "))}. Składniki podaje się od największej ilości, a te poniżej 1% w dowolnej kolejności.</p>
<h2>Pełna lista składników (INCI)</h2><ul class="c">${fl.map(([t, f]) => `<li${f ? ` class="${f.cls === "f-good" ? "g" : "w"}" title="${esc(f.t)}"` : ""}>${esc(t)}</li>`).join("")}</ul>${x.cut ? '<p class="m">Lista w naszej bazie jest ucięta. Resztę znajdziesz na opakowaniu.</p>' : ""}
${good.length ? `<h2>Składniki, których często się szuka</h2><p>${esc(good.join(", "))}</p>` : ""}${warn.length ? `<h2>Warto wiedzieć</h2><p>${esc(warn.join(", "))}. To informacja o rodzaju składnika, a nie ocena, że jest szkodliwy.</p>` : ""}
<a class="b" href="../index.html">Szukaj kosmetyków po składnikach</a>
${near.length ? `<h2>Inne produkty ${esc(x.brand)}</h2><ul class="l">${uniq(near).map(y => `<li><a href="${y.file}">${esc(y.title)}</a></li>`).join("")}</ul>` : ""}<p><a href="${brandFile(x.brand)}">Wszystkie składy marki ${esc(x.brand)}</a></p>`;
  writeFileSync(path.join(OUT, x.file), page(`${x.title}: skład (INCI) | Blask`, `Pełny skład ${x.title}: ${x.list.slice(0, 6).join(", ")}…`.slice(0, 155), x.file, body,
    { "@context": "https://schema.org", "@type": "BreadcrumbList", itemListElement: [["Składy", "index.html"], [x.brand, brandFile(x.brand)], [x.title, x.file]].map(([name, f], i) => ({ "@type": "ListItem", position: i + 1, name, item: `${SITE}/sklad/${f}` })) }));
}
const names = [...brands.keys()].sort((a, b) => a.localeCompare(b, "pl"));
for (const b of names) writeFileSync(path.join(OUT, brandFile(b)), page(`${b}: składy kosmetyków | Blask`, `Składy INCI kosmetyków marki ${b}.`, brandFile(b),
  `<h1>${esc(b)}: składy kosmetyków</h1><p class="m">Znamy składy ${brands.get(b).length} ${plural(brands.get(b).length, "produktu", "produktów", "produktów")} tej marki.</p><ul class="l">${brands.get(b).map(y => `<li><a href="${y.file}">${esc(y.title)}</a></li>`).join("")}</ul>`));
writeFileSync(path.join(OUT, "index.html"), page("Składy kosmetyków według marek | Blask", `Sprawdź składy INCI ${items.length} kosmetyków, od A do Z.`, "index.html",
  `<h1>Składy kosmetyków</h1><p class="m">${items.length} produktów, ${names.length} marek.</p><ul class="l">${names.map(b => `<li><a href="${brandFile(b)}">${esc(b)}</a> (${brands.get(b).length})</li>`).join("")}</ul>`));
const urls = [`${SITE}/`, `${SITE}/sklad/index.html`, ...names.map(b => `${SITE}/sklad/${brandFile(b)}`), ...items.map(x => `${SITE}/sklad/${x.file}`)];
writeFileSync(path.join(R, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map(u => `<url><loc>${u}</loc></url>`).join("\n")}\n</urlset>\n`);
writeFileSync(path.join(R, "robots.txt"), `User-agent: *\nAllow: /\nSitemap: ${SITE}/sitemap.xml\n`);
console.log(`Podstrony: ${items.length} składów, ${names.length} marek.`);

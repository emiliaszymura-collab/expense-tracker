// Czytanie składów (INCI): wspólne dla aplikacji i generatora podstron (sync/build-pages.mjs).
// Warte uwagi składniki: dopasowanie po fragmencie nazwy INCI -> etykieta PL.
var INCI_FLAGS=[
  { re:/\b(sodium laureth sulfate|sodium lauryl sulfate|ammonium lauryl sulfate|sles|sls)\b/, k:"det", t:"silny detergent (SLS/SLES)" },
  { re:/paraben\b/, k:"con", t:"konserwant (paraben)" },
  { re:/\b(methylisothiazolinone|methylchloroisothiazolinone|phenoxyethanol)\b/, k:"con", t:"konserwant" },
  { re:/(alcohol denat|^alcohol$|^alcohol\b|denatured alcohol)/, k:"alc", t:"alkohol (może wysuszać)" },
  { re:/(methicone|siloxane|dimethiconol)/, k:"sil", t:"silikon" },
  { re:/\b(parfum|fragrance|aroma)\b/, k:"fra", t:"kompozycja zapachowa" },
  { re:/\b(limonene|linalool|citronellol|geraniol|coumarin|eugenol|citral|hexyl cinnamal|benzyl salicylate|benzyl alcohol|benzyl benzoate|hydroxycitronellal)\b/, k:"fra", t:"substancja zapachowa / alergen" }
];
// Warte uwagi „aktywne" składniki -> pozytywna etykieta.
var INCI_GOOD=[
  { re:/niacinamide/, t:"niacynamid" },
  { re:/(hyaluron|sodium hyaluronate)/, t:"kwas hialuronowy" },
  { re:/(retinol|retinal|retinyl)/, t:"retinol" },
  { re:/(ascorbic|ascorbyl|3-o-ethyl)/, t:"witamina C" },
  { re:/tocopher(ol|yl)/, t:"witamina E" },
  { re:/(panthenol|allantoin|bisabolol|centella|aloe|\bglycerin\b)/, t:"składnik łagodzący" },
  { re:/(salicylic|glycolic|lactic|mandelic)/, t:"kwas złuszczający" }
];
function inciFlag(name){
  var s=name.toLowerCase();
  for(var i=0;i<INCI_FLAGS.length;i++) if(INCI_FLAGS[i].re.test(s)) return {cls:"f-"+INCI_FLAGS[i].k, t:INCI_FLAGS[i].t};
  for(var j=0;j<INCI_GOOD.length;j++) if(INCI_GOOD[j].re.test(s)) return {cls:"f-good", t:INCI_GOOD[j].t};
  return null;
}
function parseInci(txt){
  if(!txt) return [];
  return txt.replace(/^[\s\S]{0,40}?(ingr[eé]dients?|ingredientes|ingredienti|inhaltsstoffe|sk[łl]ad(niki)?|inci)[^:]{0,20}:\s*/i,"")
    .replace(/\([^)]*\)/g,"").replace(/_/g,"")
    .split(/,(?!\d)|[;•\n]|\s[-–·]\s|\.\s/).map(function(x){ return x.replace(/^[\s*.\-]+|[\s.•*]+$/g,"").trim(); })
    .filter(function(x){ return x.length>1 && x.length<70 && /[a-ząćęłńóśźż]{2}/i.test(x); }).slice(0,80);
}

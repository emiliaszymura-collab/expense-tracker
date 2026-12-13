#!/usr/bin/env python3
"""Generuje pliki poziomów src/procedury/*.json z jednego źródła (żeby wspólne kroki – zestaw do
miareczkowania, porządkowanie – były wszędzie takie same). Wynikowe pliki JSON można potem
edytować ręcznie; ponowne uruchomienie skryptu je nadpisze."""
import copy, json, os

KAT = os.path.join(os.path.dirname(__file__), '..', 'src', 'procedury')
L1 = json.load(open(os.path.join(KAT, '01-mydlo-naoh.json'), encoding='utf-8'))
WZ = {k['id']: k for k in L1['kroki']}

def g(s):
    return [x.split('|') for x in s.split(';')]

def K(id, opis, wym, pod, dla, prz, sprzet='stol', anim=None, wymaga=None, bhp=False, wykl=None, stan=None):
    k = {'id': id, 'opis': opis, 'wymagane': g(wym)}
    if wykl: k['wykluczajace'] = wykl.split('|')
    k['wymaga'] = wymaga or []
    if bhp: k['wymagaBhp'] = True
    k.update({'podpowiedz': pod, 'dlaczego': dla, 'sprzet': sprzet})
    if anim: k['animacja'] = anim
    if stan: k['stanSceny'] = stan
    k['przyklad'] = prz
    return k

def W(id, prz, **zm):
    """Krok skopiowany z poziomu 1 (wspólny dla wszystkich miareczkowań), z podmienionymi polami."""
    k = copy.deepcopy(WZ[id])
    for a, b in zm.items():
        if a == 'stan': k['stanSceny'] = b
        elif a == 'nid': k['id'] = b
        elif a == 'wym': k['wymagane'] = g(b)
        elif a == 'wykl': k['wykluczajace'] = b.split('|')
        else: k[a] = b
    k['przyklad'] = prz
    return k

def zestaw(titrant, po=None, zglos=True, biureta='biureta'):
    po = po or []
    kroki = [
        W('montaz', 'montuję zestaw do miareczkowania', wymaga=po, opis=f'Zestaw do miareczkowania zmontowany: statyw, łapa, {biureta}.'),
        W('napelnij', 'napełniam biuretę titrantem przez lejek', wymaga=['montaz'], opis=f'Biureta napełniona titrantem – {titrant} (przez lejek).',
          podpowiedz=f'Napełnij biuretę titrantem – {titrant}, używając lejka.'),
        W('lejek', 'zdejmuję lejek z biurety'),
        W('pecherz', 'usuwam pęcherzyk powietrza z kranika'),
        W('zero', 'ustawiam menisk na zero'),
    ]
    if zglos:
        kroki.append(W('zglos', 'zgłaszam gotowość do oceny'))
    return kroki

def porzadki(po, waga=True, dodatkowe=None):
    kroki = [W('odpady', 'przelewam mieszaniny poreakcyjne do pojemnika na odpady ciekłe', wymaga=po)]
    kroki += dodatkowe or []
    kroki += [W('rozmontuj', 'rozmontowuję zestaw do miareczkowania', wymaga=po), W('myj', 'myję szkło laboratoryjne')]
    ost = ['myj', 'rozmontuj']
    if waga:
        kroki.append(W('wylacz_wage', 'wyłączam wagę', wymaga=po))
        ost.append('wylacz_wage')
    kroki.append(W('stol', 'wycieram stół', wymaga=ost))
    return kroki

BLEDY = [b for b in L1['bledy'] if b['slowa'][0] in ('zlew', 'kanaliz', 'ustami')]

def zapisz(nazwa, d):
    with open(os.path.join(KAT, nazwa), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write('\n')

def liczba(pole, wzor, tol): return {'typ': 'liczba', 'pole': pole, 'wzor': wzor, 'tol': tol}
def miejsca(pole, ile): return {'typ': 'miejsca', 'pole': pole, 'ile': ile}
def tekst(pole, *zawiera): return {'typ': 'tekst', 'pole': pole, 'zawiera': list(zawiera)}
def rown(pole, lewa, prawa): return {'typ': 'rownanie', 'pole': pole, 'lewa': lewa, 'prawa': prawa}
def kr(opis, uwaga, *sprawdz, pokaz=None):
    k = {'opis': opis, 'uwaga': uwaga, 'sprawdz': list(sprawdz)}
    if pokaz: k['pokaz'] = {'wzor': pokaz[0], 'miejsca': pokaz[1], 'jednostka': pokaz[2]}
    return k
def waga(id, et, mi=2, j='g'): return {'typ': 'waga', 'id': id, 'etykieta': et, 'jednostka': j, 'miejsca': mi}
def wysw(id, et, mi, j): return {'typ': 'wyswietlacz', 'id': id, 'etykieta': et, 'jednostka': j, 'miejsca': mi}
def biur(id, et): return {'typ': 'biureta', 'id': id, 'etykieta': et}
def info(et, t): return {'typ': 'info', 'etykieta': et, 'tekst': t}
def pole(id, et, j=None, szer='sr'):
    p = {'id': id, 'etykieta': et, 'szer': szer}
    if j: p['jednostka'] = j
    return p

# ───────────────────────── 1. NaOH w mydle (kroki zostają z pliku, dopisujemy przykłady, scenę i kartę)
PRZ1 = {'montaz': 'montuję zestaw do miareczkowania', 'napelnij': 'napełniam biuretę kwasem solnym przez lejek', 'lejek': 'zdejmuję lejek z biurety',
        'pecherz': 'usuwam pęcherzyk powietrza z kranika', 'zero': 'ustawiam menisk na zero', 'zglos': 'zgłaszam gotowość do oceny',
        'waga': 'włączam i taruję wagę', 'odwaz': 'odważam 2 g mydła do kolby stożkowej', 'woda': 'dodaję 100 cm3 wody destylowanej do kolby',
        'mieszaj': 'mieszam zawartość kolby', 'oranz': 'dodaję 3 krople oranżu metylowego', 'miareczkuj': 'miareczkuję do zmiany barwy',
        'odczyt': 'odczytuję objętość z biurety', 'powtorz': 'powtarzam oznaczenie jeszcze dwa razy',
        'odczyn_roztwor': 'do zlewki odważam 2 g mydła i dodaję 50 cm3 wody', 'papierek': 'zanurzam papierek wskaźnikowy',
        'odpady': 'przelewam mieszaniny do pojemnika na odpady ciekłe', 'rozmontuj': 'rozmontowuję zestaw do miareczkowania', 'myj': 'myję szkło',
        'wylacz_wage': 'wyłączam wagę', 'stol': 'wycieram stół'}
for k in L1['kroki']: k['przyklad'] = PRZ1[k['id']]
L1['scena'] = {'titrant': ['HCl', '0,01 mol/dm³'], 'wskaznik': ['oranż', 'metylowy 0,1%'], 'masaWagi': 'm1', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'}
XN = '$v{i}/1000*0.01*40/$m{i}*100'
L1['karta'] = {
    'tytul': 'Karta wyników – NaOH w mydle',
    'losuj': [{'id': 'x', 'od': 0.03, 'do': 0.08}] +
             [{'id': f'm{i}', 'od': 1.95, 'do': 2.07, 'miejsca': 2} for i in (1, 2, 3)] +
             [{'id': f'v{i}', 'wzor': f'x/100*m{i}/(0.01*40)*1000', 'szum': 0.05, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)] +
             [{'id': 'ph', 'wybierz': [9, 10]}],
    'odczyty': [x for i in (1, 2, 3) for x in (waga(f'm{i}', f'Waga – próbka {i}'), biur(f'v{i}', f'Biureta – próbka {i}'))] + [{'typ': 'papierek', 'id': 'ph', 'etykieta': 'Papierek wskaźnikowy i skala barw'}],
    'sekcje': [
        {'tytul': 'Wyniki oznaczenia zawartości NaOH', 'tabela': {'wiersze': 3, 'kolumny': [
            {'naglowek': 'Masa próbki [g]', 'pole': 'm{i}'}, {'naglowek': 'V titranta [cm³]', 'pole': 'v{i}'},
            {'naglowek': 'V titranta [dm³]', 'pole': 'vd{i}'}, {'naglowek': 'X [%]', 'pole': 'x{i}'}]},
         'pola': [pole('xsr', 'Zawartość NaOH w mydle (średnia) X =', '%')]},
        {'tytul': 'Wyniki badania odczynu', 'pola': [pole('barwa', 'Zabarwienie papierka:', szer='dl'), pole('ph', 'Przybliżona wartość pH (0–14):', szer='kr'), pole('odczyn', 'Odczyn (kwasowy / obojętny / zasadowy):', szer='dl')]},
        {'tytul': 'Równanie reakcji podczas miareczkowania', 'opis': 'Strzałkę możesz zapisać jako -> albo =, ładunki jako + i -.',
         'pola': [pole('r1', '1. Cząsteczkowo:', szer='max'), pole('r2', '2. Jonowo (pełne):', szer='max'), pole('r3', '3. Jonowo (skrócone):', szer='max')]},
    ],
    'brudnopis': ['Stężenie HCl: 0,01 mol/dm³. Masa molowa NaOH: 40 g/mol. HCl i NaOH reagują 1 : 1.',
                  '~1000 cm³ — 1 dm³ | V cm³ — x dm³', '~1 dm³ roztworu — 0,01 mol HCl | V dm³ — n mol HCl', 'Z równania reakcji: n NaOH = n HCl.',
                  '~1 mol NaOH — 40 g | n mol — a g', '~m próbki [g] — 100% | a [g] — X%',
                  'Przykład na innych liczbach: V = 3,00 cm³ = 0,00300 dm³ → n = 0,00003 mol → a = 0,0012 g → dla m = 2,00 g: X = 0,06%.'],
    'kryteria': [
        kr('Zapisane trzy masy próbek [g], zgodne z odczytem z wagi', 'Przepisz masy dokładnie z wyświetlacza wagi.', *[liczba(f'm{i}', f'm{i}', 0.005) for i in (1, 2, 3)]),
        kr('Masy zapisane z dokładnością do drugiego miejsca po przecinku', 'Każda masa musi mieć dwa miejsca po przecinku, np. 2,00.', *[miejsca(f'm{i}', 2) for i in (1, 2, 3)]),
        kr('Zapisane trzy objętości titranta [cm³], zgodne z odczytem z biurety', 'Odczytaj objętość na dolnym menisku; dopuszczalna różnica to 0,05 cm³.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
        kr('Zapisane trzy objętości titranta [dm³]', '1 dm³ = 1000 cm³, więc cm³ dzielisz przez 1000 (np. 2,55 cm³ = 0,00255 dm³).', *[liczba(f'vd{i}', f'$v{i}/1000', 0.000011) for i in (1, 2, 3)]),
        kr('Obliczona zawartość NaOH dla trzech próbek (adekwatnie do Twoich danych)', 'Sprawdź obliczenia – pamiętaj o objętości w dm³. Próbka 1:', *[liczba(f'x{i}', XN.replace('{i}', str(i)), 0.006) for i in (1, 2, 3)], pokaz=(XN.replace('{i}', '1'), 2, '%')),
        kr('Średnia z co najmniej dwóch wyników nieróżniących się o więcej niż 0,05%', 'Policz średnią arytmetyczną z X₁, X₂, X₃.', {'typ': 'rozrzut', 'pola': ['x1', 'x2', 'x3'], 'max': 0.05}, liczba('xsr', 'sr($x1,$x2,$x3)', 0.006), pokaz=('sr($x1,$x2,$x3)', 2, '%')),
        kr('Wyniki zawartości NaOH z dokładnością do drugiego miejsca po przecinku', 'Każdy wynik X zaokrąglij do dwóch miejsc po przecinku.', *[miejsca(p, 2) for p in ('x1', 'x2', 'x3', 'xsr')]),
        kr('Zapisane zabarwienie papierka wskaźnikowego', 'W odczynie zasadowym papierek uniwersalny robi się zielononiebieski / niebieski.', tekst('barwa', 'nieb', 'ziel', 'gran', 'turkus', 'fiolet')),
        kr('Przybliżona wartość pH adekwatna do zabarwienia', 'Porównaj barwę papierka ze skalą.', liczba('ph', 'ph', 1)),
        kr('Odczyn adekwatny do wartości pH', 'pH powyżej 7 oznacza odczyn zasadowy.', tekst('odczyn', 'zasad')),
        kr('Równanie w formie cząsteczkowej', 'NaOH + HCl → NaCl + H₂O', rown('r1', ['naoh', 'hcl'], ['nacl', 'h2o'])),
        kr('Równanie w formie jonowej pełnej', 'Na⁺ + OH⁻ + H⁺ + Cl⁻ → Na⁺ + Cl⁻ + H₂O', rown('r2', ['na', 'oh', 'h', 'cl'], ['na', 'cl', 'h2o'])),
        kr('Równanie w formie jonowej skróconej', 'H⁺ + OH⁻ → H₂O', rown('r3', ['h', 'oh'], ['h2o'])),
    ],
}
zapisz('01-mydlo-naoh.json', L1)

WAGA_ON = lambda: W('waga', 'włączam i taruję wagę')
DODAJ = 'dodaj|dodaję|dolej|dolew|wlej|wlew|nalej|nalew|odmierz|wprowadz|wkrapl|wsyp|dodanie'
PIPETA = 'pobier|pobrać|odpipet|pipetuj|pipet|odmierz|przenoś|przenieś|przenos'
MIESZ = 'miesz|wymiesz|zamiesz|rozpuść|rozpuszcz|wstrząs'

# ───────────────────────── 2. Ibuprofen
P = {
 'id': '02-ibuprofen', 'tytul': 'Ibuprofen w tabletce', 'zrodlo': 'CHM.04 – styczeń 2023', 'metoda': 'Alkacymetria (NaOH, fenoloftaleina)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Wykonaj oznaczenie zawartości ibuprofenu w tabletce przez miareczkowanie mianowanym roztworem NaOH.\nPo zmontowaniu zestawu do miareczkowania i napełnieniu biurety titrantem zgłoś gotowość do oceny przez podniesienie ręki.\nOblicz błąd bezwzględny i względny oznaczenia. We wniosku porównaj zawartość otrzymaną z deklarowaną przez producenta.\nMieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe, resztki roztartej tabletki przesyp do pojemnika na odpady stałe.'},
  {'tytul': 'Procedura', 'tresc': 'Przygotowanie próbki\nZważyć tabletkę na wadze laboratoryjnej z dokładnością do 0,001 g. Rozetrzeć ją dokładnie w moździerzu na jednorodny proszek.\nWykonanie oznaczenia\nOdważyć próbkę proszku o masie około 0,1 g z dokładnością do 0,001 g, przenieść ilościowo do kolby stożkowej i dodać 25 cm³ etanolu 96%. Mieszać do rozpuszczenia.\nDodać trzy krople fenoloftaleiny i miareczkować roztworem NaOH o stężeniu 0,1 mol/dm³ do zmiany zabarwienia na różowe. Wykonać co najmniej dwa oznaczenia.\nObliczenia\nXi = (V · c · 206,28 · m tabletki) / m próbki\n- Xi – masa ibuprofenu [mg]\n- V – objętość NaOH [cm³]\n- c – stężenie NaOH [mmol/cm³]\n- 206,28 – masa molowa ibuprofenu [mg/mmol]\n- masy tabletki i próbki w mg\nWynik: średnia z co najmniej dwóch wyników nieróżniących się o więcej niż 20 mg, z dokładnością do całości.\nBłąd bezwzględny = |x − xi|, błąd względny = błąd bezwzględny / x · 100%.'}],
 'kroki': [
  WAGA_ON(),
  K('tabletka', 'Tabletka zważona na szkiełku zegarkowym (dokładność 0,001 g).', 'zważ|waż|odważ|ważę;tabletk', 'Zważ całą tabletkę na szkiełku zegarkowym z dokładnością do 0,001 g.', 'Masa tabletki wchodzi do wzoru; kryterium: wynik ważenia z jednostką, do 0,001 g.', 'ważę tabletkę na szkiełku zegarkowym', 'waga', 'siegnij', ['waga'], wykl='proszk|rozt'),
  K('mozdzierz', 'Tabletka roztarta w moździerzu na jednorodny proszek.', 'rozetrz|rozciera|utrzyj|ucier|rozdrobn|rozgni|utrze|rozcier;tabletk|moździerz', 'Rozetrzyj tabletkę w moździerzu na jednorodny proszek.', 'Kryterium przebiegu: dokładnie rozdrobnił tabletkę w moździerzu.', 'rozcieram tabletkę w moździerzu', 'stol', 'siegnij', ['tabletka']),
  *zestaw('NaOH 0,1 mol/dm³', biureta='biureta 10 cm³'),
  K('odwaz', 'Odważono ok. 0,1 g proszku i przeniesiono ilościowo do kolby stożkowej.', 'odważ|naważ|zważ|ważę;proszk|próbk|0.1|naważk|odważk', 'Odważ ok. 0,1 g proszku (do 0,001 g) i przenieś ilościowo do kolby stożkowej.', 'Masa próbki mp jest w mianowniku wzoru – musi być znana do 0,001 g.', 'odważam 0,1 g proszku do kolby', 'waga', 'wazenie', ['mozdzierz'], True, wykl='tabletk', stan={'kolba': 'mydlo'}),
  K('etanol', 'Dodano 25 cm³ etanolu 96% (cylinder miarowy 25 cm³).', DODAJ + ';etanol|alkohol|spirytus', 'Dodaj 25 cm³ etanolu 96% odmierzonego cylindrem.', 'Ibuprofen nie rozpuszcza się w wodzie, ale rozpuszcza się w etanolu.', 'dodaję 25 cm3 etanolu', 'kolba', 'przelewanie', ['odwaz'], True, stan={'kolba': 'bezbarwny'}),
  K('mieszaj', 'Zawartość kolby wymieszana do rozpuszczenia proszku.', MIESZ, 'Mieszaj do rozpuszczenia proszku.', 'Kryterium: rozpuścił odważkę.', 'mieszam do rozpuszczenia', 'kolba', 'mieszanie', ['etanol'], wykl='moździerz'),
  K('fenol', 'Dodano 3 krople fenoloftaleiny.', DODAJ + '|kropl;fenoloft|wskaźnik', 'Dodaj trzy krople fenoloftaleiny.', 'Fenoloftaleina zmienia barwę w pH 8,2–10 – wskaże koniec miareczkowania słabego kwasu mocną zasadą.', 'dodaję 3 krople fenoloftaleiny', 'kolba', 'pipetowanie', ['mieszaj'], True),
  W('miareczkuj', 'miareczkuję do różowej barwy', wymaga=['zglos', 'fenol'], opis='Miareczkowanie NaOH, stale mieszając, do zmiany barwy na różową.', podpowiedz='Miareczkuj roztworem NaOH do pierwszej trwałej różowej barwy.', dlaczego='Różowa barwa fenoloftaleiny oznacza punkt końcowy.', stan={'kolba': 'rozowy', 'biuretaPoziom': 0.65, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety'),
  W('powtorz', 'powtarzam oznaczenie drugi raz', opis='Wykonano drugie oznaczenie – razem co najmniej 2.', podpowiedz='Powtórz oznaczenie – wymagane są co najmniej dwa.', stan={'kolby': 2}),
  *porzadki(['powtorz'], dodatkowe=[K('stale', 'Resztki roztartej tabletki przesypane do pojemnika na odpady stałe.', 'przesyp|wysyp|wyrzuc|wyrzuć|usuw;tabletk|proszk|resztk|stałe', 'Przesyp resztki roztartej tabletki do pojemnika na odpady stałe.', 'Kryterium porządkowania z arkusza.', 'przesypuję resztki tabletki do pojemnika na odpady stałe', 'odpady', 'siegnij', ['powtorz'])]),
 ],
 'bledy': BLEDY + [{'slowa': ['oranż'], 'komunikat': 'W tej procedurze wskaźnikiem jest fenoloftaleina, nie oranż metylowy.'}],
 'scena': {'titrant': ['NaOH', '0,1 mol/dm³'], 'wskaznik': ['fenoloftaleina', '2%'], 'masaWagi': 'm1', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – ibuprofen', 
  'losuj': [{'id': 'xi', 'od': 385, 'do': 415}, {'id': 'mt', 'od': 0.585, 'do': 0.635, 'miejsca': 3}] + [{'id': f'm{i}', 'od': 0.096, 'do': 0.109, 'miejsca': 3} for i in (1, 2)] + [{'id': f'v{i}', 'wzor': f'xi*m{i}/(0.1*206.28*mt)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [waga('mt', 'Waga – tabletka', 3), info('Opakowanie', 'Producent deklaruje 400 mg ibuprofenu w tabletce'), waga('m1', 'Waga – próbka 1', 3), biur('v1', 'Biureta – próbka 1'), waga('m2', 'Waga – próbka 2', 3), biur('v2', 'Biureta – próbka 2')],
  'sekcje': [
   {'tytul': 'Tabela 1. Dokumentacja z wykonania badania', 'pola': [pole('mt', 'Masa tabletki m =', 'g')], 'tabela': {'wiersze': 2, 'kolumny': [{'naglowek': 'Masa próbki [g]', 'pole': 'm{i}'}, {'naglowek': 'V NaOH [cm³]', 'pole': 'v{i}'}, {'naglowek': 'Xi [mg]', 'pole': 'x{i}'}]}},
   {'tytul': 'Wynik i błędy', 'pola': [pole('xsr', 'Zawartość ibuprofenu (średnia) Xi śr =', 'mg'), pole('prod', 'Zawartość wg producenta:', 'mg'), pole('db', 'Błąd bezwzględny:', 'mg'), pole('dw', 'Błąd względny:', '%'), pole('wniosek', 'Wniosek:', szer='max')]}],
  'brudnopis': ['Stężenie NaOH: 0,1 mol/dm³ = 0,1 mmol/cm³. Masa molowa ibuprofenu: 206,28 mg/mmol. Ibuprofen i NaOH reagują 1 : 1.',
                '~1 cm³ NaOH — 0,1 mmol | V cm³ — n mmol', '~1 mmol ibuprofenu — 206,28 mg | n mmol — a mg (tyle jest w próbce)', '~m próbki — a mg | m tabletki — Xi mg',
                'Błąd bezwzględny = |400 − Xi śr|. Błąd względny:', '~400 mg — 100% | błąd bezwzględny — x%'],
  'kryteria': [
   kr('Masa tabletki z dokładnością do 0,001 g, zgodna z odczytem', 'Przepisz masę tabletki z wagi – trzy miejsca po przecinku.', liczba('mt', 'mt', 0.0005), miejsca('mt', 3)),
   kr('Masy dwóch próbek (ok. 0,1 g), zgodne z odczytem', 'Przepisz masy próbek z wagi.', liczba('m1', 'm1', 0.0005), liczba('m2', 'm2', 0.0005)),
   kr('Masy próbek z dokładnością do 0,001 g', 'Trzy miejsca po przecinku.', miejsca('m1', 3), miejsca('m2', 3)),
   kr('Dwie objętości NaOH zgodne z odczytem z biurety', 'Odczytaj na dolnym menisku, ±0,05 cm³.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Obliczone zawartości ibuprofenu dla dwóch naważek', 'Sprawdź obliczenia. Próbka 1:', liczba('x1', '$v1*0.1*206.28*$mt/$m1', 1.5), liczba('x2', '$v2*0.1*206.28*$mt/$m2', 1.5), pokaz=('$v1*0.1*206.28*$mt/$m1', 0, ' mg')),
   kr('Średnia z wyników nieróżniących się o więcej niż 20 mg', 'Policz średnią z Xi1 i Xi2.', {'typ': 'rozrzut', 'pola': ['x1', 'x2'], 'max': 20}, liczba('xsr', 'sr($x1,$x2)', 1), pokaz=('sr($x1,$x2)', 0, ' mg')),
   kr('Wynik podany z dokładnością do całości', 'Zaokrąglij średnią do całych mg.', miejsca('xsr', 0)),
   kr('Poprawnie obliczony błąd bezwzględny', 'Błąd bezwzględny = |400 − Xi śr|.', liczba('prod', '400', 0.1), liczba('db', 'abs(400-$xsr)', 1), pokaz=('abs(400-$xsr)', 0, ' mg')),
   kr('Poprawnie obliczony błąd względny', 'Błąd względny = błąd bezwzględny / 400 · 100%.', liczba('dw', '$db/400*100', 0.15), pokaz=('$db/400*100', 1, '%')),
   kr('Wniosek porównujący wynik z deklaracją producenta', 'Napisz, czy zawartość jest zgodna, większa czy mniejsza od deklarowanej.', tekst('wniosek', 'zgod', 'potwierdz', 'mniejsz', 'wieksz', 'maly', 'duzy', 'niezgod')),
  ]},
}
zapisz('02-ibuprofen.json', P)
print('ok 1-2')

# ───────────────────────── 3. Wodorowęglan sodu
P = {
 'id': '03-wodoroweglan', 'tytul': 'Wodorowęglan sodu', 'zrodlo': 'CHM.04 – czerwiec 2025', 'metoda': 'Alkacymetria (HCl, oranż metylowy) + pH-metr', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Na podstawie fragmentu monografii substancji Wodorowęglan sodu dokonaj oceny właściwości, wykonaj badanie tożsamości i oznaczenie zawartości procentowej (m/m) NaHCO₃.\nWykonaj pomiar pH roztworu za pomocą pH-metru (jest wykalibrowany).\nZmontuj zestaw do miareczkowania, napełnij biuretę titrantem i zgłoś gotowość do oceny przez podniesienie ręki.\nUporządkuj stanowisko: rozmontuj zestaw, mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe.'},
  {'tytul': 'Fragment monografii', 'tresc': '1. Pomiar pH roztworu\nRozpuścić 3,0 g substancji w 37 cm³ wody destylowanej. Do zlewki 25 cm³ odmierzyć 20 cm³ roztworu i zmierzyć pH pH-metrem. Elektrodę przed pomiarem i po nim przemyć wodą destylowaną i osuszyć bibułą. Po pracy odłączyć pH-metr od zasilania.\n2. Badanie tożsamości\nPozostałą część roztworu przenieść do kolby miarowej 100 cm³, uzupełnić wodą do kreski, zamknąć korkiem i wymieszać. Odmierzyć do probówki 5 cm³ roztworu, dodać 2–3 krople fenoloftaleiny. Roztwór zmienia barwę na różową.\n3. Oznaczanie zawartości\nOdważyć około 1,5 g substancji z dokładnością do 0,01 g, przenieść ilościowo do kolby stożkowej, rozpuścić w 50 cm³ wody i dodać 2–3 krople oranżu metylowego. Miareczkować kwasem solnym 1 mol/dm³ do pierwszej trwałej zmiany zabarwienia na czerwone. Oznaczenie wykonać trzy razy.\n1 cm³ HCl 1 mol/dm³ odpowiada 84,0 mg NaHCO₃.\nWymagana zawartość: od 99,00% do 101,00% (m/m).'}],
 'kroki': [
  WAGA_ON(),
  K('roztwor', 'Rozpuszczono 3,0 g substancji w 37 cm³ wody; 20 cm³ roztworu odmierzono do zlewki.', 'rozpuść|rozpuszcz|sporządz|przygotow|odważ;3 g|3.0|37|roztw', 'Rozpuść 3,0 g substancji w 37 cm³ wody i odmierz 20 cm³ roztworu do zlewki.', 'To roztwór do pomiaru pH i badania tożsamości.', 'rozpuszczam 3,0 g substancji w 37 cm3 wody', 'zlewka', 'przelewanie', ['waga'], True, wykl='1.5|kolb|50', stan={'zlewka': 'roztwor'}),
  K('elektroda1', 'Elektroda przemyta wodą destylowaną i osuszona bibułą.', 'przemy|opłucz|płucz|spłucz|umyj|osusz;elektrod', 'Przemyj elektrodę wodą destylowaną i osusz ją bibułą.', 'Dwa kryteria przebiegu: przemył elektrodę i osuszył ją przed pomiarem.', 'przemywam elektrodę wodą destylowaną i osuszam bibułą', 'zlewka', 'siegnij', ['roztwor'], wykl='po pomiar|odłącz|ponown'),
  K('ph', 'Elektroda zanurzona w roztworze – odczytano pH.', 'zmierz|mierz|pomiar|zanurz|odczyt|sprawdz;ph|elektrod|pehametr', 'Zanurz elektrodę w roztworze i odczytaj pH z dokładnością do 0,1.', 'Kryterium: zanurzył elektrodę w roztworze; wynik zapisujesz w tabeli 1.', 'zanurzam elektrodę i mierzę pH', 'zlewka', 'siegnij', ['elektroda1'], wykl='przemy|opłucz|osusz|biuret'),
  K('elektroda2', 'Po pomiarze elektroda przemyta, pH-metr odłączony od zasilania.', 'przemy|opłucz|płucz|odłącz|wyłącz;elektrod|pehametr|ph-metr|ph metr|phmetr', 'Po pomiarze przemyj elektrodę i odłącz pH-metr od zasilania.', 'Dwa kryteria: przemył elektrodę po pomiarach, odłączył pH-metr.', 'po pomiarze przemywam elektrodę i odłączam pehametr', 'zlewka', 'siegnij', ['ph']),
  K('miarowa', 'Resztę roztworu przeniesiono do kolby miarowej 100 cm³, uzupełniono do kreski, zamknięto i wymieszano.', 'przenoś|przenieś|przelew|przelej|uzupełn|dopełn;miarow', 'Przenieś resztę roztworu do kolby miarowej 100 cm³, uzupełnij wodą do kreski, zamknij i wymieszaj.', 'Kryterium: sporządził roztwór w kolbie miarowej.', 'przenoszę roztwór do kolby miarowej i uzupełniam do kreski', 'stol', 'przelewanie', ['ph']),
  K('probowka', 'Do probówki odmierzono 5 cm³ roztworu i dodano fenoloftaleinę – barwa różowa.', 'probówk', 'Odmierz 5 cm³ roztworu do probówki i dodaj 2–3 krople fenoloftaleiny.', 'Różowe zabarwienie potwierdza odczyn zasadowy – to badanie tożsamości.', 'do probówki odmierzam 5 cm3 roztworu i dodaję fenoloftaleinę', 'stol', 'pipetowanie', ['miarowa'], True),
  K('odwaz', 'Odważono ok. 1,5 g substancji i przeniesiono ilościowo do kolby stożkowej.', 'odważ|naważ|zważ|ważę;1.5|substancj|próbk|wodorowęglan|naważk|odważk', 'Odważ ok. 1,5 g substancji (do 0,01 g) i przenieś ilościowo do kolby stożkowej.', 'Kryteria: odważył zgodnie z zasadami, przeniósł odważkę ilościowo.', 'odważam 1,5 g substancji do kolby stożkowej', 'waga', 'wazenie', ['waga'], True, wykl='3 g|3.0|37|zlewk', stan={'kolba': 'mydlo'}),
  K('woda', 'Dodano 50 cm³ wody destylowanej i 2–3 krople oranżu metylowego – roztwór żółty.', DODAJ + '|rozpuść|rozpuszcz;oranż|wskaźnik', 'Rozpuść odważkę w 50 cm³ wody i dodaj 2–3 krople oranżu metylowego.', 'Kryterium: dodał wodę destylowaną oraz roztwór oranżu metylowego.', 'dodaję 50 cm3 wody i 3 krople oranżu metylowego', 'kolba', 'pipetowanie', ['odwaz'], True, wykl='probówk', stan={'kolba': 'zolty'}),
  W('montaz', 'montuję zestaw do miareczkowania', wymaga=[]),
  K('plucz', 'Biureta przepłukana roztworem titranta.', 'przepłuk|przepłucz|płucz|opłucz;biuret', 'Przepłucz biuretę niewielką ilością titranta.', 'Osobne kryterium w tym arkuszu: przepłukał biuretę roztworem titranta – woda w biurecie rozcieńczyłaby HCl.', 'przepłukuję biuretę titrantem', 'statyw', 'przelewanie', ['montaz'], True, wykl='wodą po|myj'),
  W('napelnij', 'napełniam biuretę kwasem solnym przez lejek', wymaga=['plucz'], opis='Biureta napełniona titrantem – HCl 1 mol/dm³.', podpowiedz='Napełnij biuretę kwasem solnym 1 mol/dm³.', wykl='przepłuk|przepłucz|płucz'),
  W('lejek', 'zdejmuję lejek z biurety'), W('pecherz', 'usuwam pęcherzyk powietrza z kranika'), W('zero', 'ustawiam menisk na zero'), W('zglos', 'zgłaszam gotowość do oceny'),
  W('miareczkuj', 'miareczkuję do czerwonej barwy', wymaga=['zglos', 'woda'], opis='Miareczkowanie HCl, mieszając, do pierwszej trwałej barwy czerwonej.', podpowiedz='Miareczkuj kwasem solnym do pierwszej trwałej zmiany barwy na czerwoną.', dlaczego='Oranż metylowy w środowisku kwasowym jest czerwony – to punkt końcowy.', stan={'kolba': 'czerwony', 'biuretaPoziom': 0.6, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety'),
  W('powtorz', 'powtarzam oznaczenie jeszcze dwa razy'),
  *porzadki(['powtorz', 'probowka', 'elektroda2']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['HCl', '1 mol/dm³'], 'wskaznik': ['oranż', 'metylowy 0,5%'], 'masaWagi': 'm1', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'phmetr': True},
 'karta': {
  'tytul': 'Karta wyników – wodorowęglan sodu',
  'losuj': [{'id': 'pr', 'od': 98.7, 'do': 101.2}, {'id': 'ph', 'od': 8.1, 'do': 8.6, 'miejsca': 1}] + [{'id': f'm{i}', 'od': 1.46, 'do': 1.56, 'miejsca': 2} for i in (1, 2, 3)] + [{'id': f'v{i}', 'wzor': f'pr/100*m{i}*1000/84', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [wysw('ph', 'pH-metr', 1, 'pH')] + [x for i in (1, 2, 3) for x in (waga(f'm{i}', f'Waga – próbka {i}'), biur(f'v{i}', f'Biureta – próbka {i}'))],
  'sekcje': [
   {'tytul': 'Tabela 1. Właściwości i tożsamość', 'pola': [pole('wyglad', 'Wygląd:', szer='max'), pole('ph', 'pH:', szer='kr'), pole('tozsamosc', 'Tożsamość (obserwacja po dodaniu fenoloftaleiny):', szer='max')]},
   {'tytul': 'Tabela 2. Oznaczenie zawartości NaHCO₃', 'tabela': {'wiersze': 3, 'kolumny': [{'naglowek': 'Masa substancji [g]', 'pole': 'm{i}'}, {'naglowek': 'V HCl [cm³]', 'pole': 'v{i}'}, {'naglowek': 'Zawartość [% m/m]', 'pole': 'x{i}'}]},
    'pola': [pole('xsr', 'Zawartość NaHCO₃ w substancji (średnia):', '% (m/m)'), pole('wniosek', 'Badana substancja (spełnia wymagania / nie spełnia wymagań):', szer='dl')]},
   {'tytul': 'Tabela 3. Sprzęt miarowy', 'opis': 'Podaj nazwę i pojemność.', 'pola': [pole('sprzet1', '1.', szer='dl'), pole('sprzet2', '2.', szer='dl')]}],
  'brudnopis': ['1 cm³ HCl 1 mol/dm³ odpowiada 84,0 mg NaHCO₃.', '~1 cm³ HCl — 84,0 mg NaHCO₃ | V cm³ — a mg', 'Zamień mg na g (1000 mg = 1 g), potem:', '~m próbki [g] — 100% | a [g] — X%'],
  'kryteria': [
   kr('Wygląd: biały, krystaliczny proszek', 'Opisz barwę i postać, np. „biały krystaliczny proszek”.', tekst('wyglad', 'bial'), tekst('wyglad', 'prosz', 'kryszt', 'stal')),
   kr('pH zapisane z dokładnością do pierwszego miejsca po przecinku', 'Przepisz pH z wyświetlacza pH-metru.', liczba('ph', 'ph', 0.05), miejsca('ph', 1)),
   kr('Tożsamość: różowe zabarwienie i/lub odczyn zasadowy', 'Zapisz obserwację: roztwór zabarwił się na różowo.', tekst('tozsamosc', 'roz', 'malin', 'zasad')),
   kr('Trzy masy odważonej substancji', 'Przepisz masy z wagi.', *[liczba(f'm{i}', f'm{i}', 0.005) for i in (1, 2, 3)]),
   kr('Trzy objętości kwasu solnego', 'Odczytaj na dolnym menisku, ±0,05 cm³.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('Obliczone zawartości NaHCO₃ adekwatne do wyników miareczkowania', '1 cm³ HCl odpowiada 84 mg NaHCO₃. Próbka 1:', *[liczba(f'x{i}', f'$v{i}*0.084/$m{i}*100', 0.02) for i in (1, 2, 3)], pokaz=('$v1*0.084/$m1*100', 2, '%')),
   kr('Średnia zawartość z próbek 1–3', 'Średnia arytmetyczna trzech wyników.', liczba('xsr', 'sr($x1,$x2,$x3)', 0.011), pokaz=('sr($x1,$x2,$x3)', 2, '%')),
   kr('Wniosek spójny z wynikiem (wymaganie 99,00–101,00%)', 'Porównaj swoją średnią z przedziałem 99,00–101,00%.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min($xsr-99,101-$xsr)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
   kr('Wyniki ważenia i zawartości z dokładnością do drugiego miejsca po przecinku', 'Dwa miejsca po przecinku w masach i zawartościach.', *[miejsca(p, 2) for p in ('m1', 'm2', 'm3', 'x1', 'x2', 'x3', 'xsr')]),
   kr('Sprzęt miarowy: cylinder miarowy 50 cm³', 'Do odmierzenia 50 cm³ wody służy cylinder miarowy 50 cm³.', {'typ': 'tekstRazem', 'pola': ['sprzet1', 'sprzet2'], 'zawiera': ['cylind'], 'oraz': ['50']}),
   kr('Sprzęt miarowy: biureta 25 cm³', 'Miareczkujesz z biurety 25 cm³.', {'typ': 'tekstRazem', 'pola': ['sprzet1', 'sprzet2'], 'zawiera': ['biuret'], 'oraz': ['25']}),
  ]},
}
zapisz('03-wodoroweglan.json', P)

# ───────────────────────── 4. Tlenek cynku
P = {
 'id': '04-tlenek-cynku', 'tytul': 'Tlenek cynku w paście cynkowej', 'zrodlo': 'CHM.04 – czerwiec 2026', 'metoda': 'Kompleksometria (EDTA, czerń eriochromowa T)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Przygotuj stanowisko pracy i wykonaj oznaczenie zawartości tlenku cynku w paście cynkowej.\nZ magazynu pobierz i wyłóż na stanowisko tylko sprzęt i odczynniki niezbędne do przygotowania próbki (część A). Zgłoś gotowość do oceny stanowiska.\nPrzygotuj próbkę, opisz ją „Próbka do badań” i oznacz numerem stanowiska. Zgłoś gotowość do oceny próbki.\nNastępnie wykonaj oznaczenie (część B). Mieszaniny poreakcyjne i pozostałość próbki przelej do pojemnika na odpady ciekłe.'},
  {'tytul': 'Procedura', 'tresc': 'A. Przygotowanie próbki\nW zlewce 100 cm³ odważyć około 1 g pasty (z dokładnością do 0,001 g). Dodać 20 cm³ kwasu solnego 2 mol/dm³ i, ciągle mieszając, ogrzewać kilka minut do roztworzenia tlenku cynku.\nRoztwór przesączyć i przenieść do kolby miarowej 100 cm³. Pozostałość w zlewce przemyć dwukrotnie porcjami po 3 cm³ HCl, a następnie trzykrotnie porcjami po 5 cm³ wody; roztwór z przemycia przesączyć przez ten sam sączek do kolby.\nUzupełnić wodą do kreski, zamknąć korkiem i wymieszać. Kolbę opisać „Próbka do badań” i numerem stanowiska.\nB. Wykonanie oznaczenia\nDo kolby stożkowej odmierzyć pipetą jednomiarową 25 cm³ roztworu, dodać 10 cm³ buforu amonowego pH 10 (pod dygestorium), 15 cm³ wody i szczyptę czerni eriochromowej T – roztwór fioletowy. Miareczkować EDTA 0,05 mol/dm³ do zmiany barwy na niebieską. Wykonać co najmniej dwa razy.\nObliczenia\nm ZnO = V · C · M · W\n- V – objętość EDTA [dm³], średnia z wyników różniących się najwyżej o 0,2 cm³\n- C – stężenie EDTA [mol/dm³]\n- M – masa molowa ZnO, 81,37 g/mol\n- W – współmierność kolby miarowej i pipety\nObliczyć zawartość procentową ZnO w paście i porównać z etykietą.'}],
 'kroki': [
  K('stanowisko', 'Na stanowisko wyłożono tylko sprzęt i odczynniki do przygotowania próbki (część A).', 'wyłóż|wykład|pobier|pobierz|przygotow|przynos|przynieś|ustaw;sprzęt|odczynnik|stanowisk|magazyn', 'Pobierz z magazynu i wyłóż na stanowisko tylko sprzęt i odczynniki do części A.', 'Rezultat 1: stanowisko – m.in. kryterium „wyłącznie niezbędne sprzęty i odczynniki”.', 'pobieram z magazynu sprzęt i odczynniki do części A', 'stol', 'siegnij', wykl='uporządk|sprząt|wytrz'),
  K('zglos1', 'Zgłoszono gotowość do oceny stanowiska pracy.', 'zgłoś|zgłasz|podnieś|podnos|gotowoś;stanowisk', 'Zgłoś gotowość do oceny przygotowanego stanowiska.', 'Stanowisko ocenia się bezpośrednio po podniesieniu ręki.', 'zgłaszam gotowość do oceny stanowiska', 'stol', 'reka', ['stanowisko'], wykl='próbk'),
  WAGA_ON(),
  K('odwaz', 'W zlewce 100 cm³ odważono ok. 1 g pasty (dokładność 0,001 g).', 'odważ|naważ|zważ|ważę;past|1 g|próbk', 'Odważ w zlewce ok. 1 g pasty z dokładnością do 0,001 g.', 'Kryterium: odważył w zlewce pastę zgodnie z zasadami ważenia.', 'odważam 1 g pasty w zlewce', 'waga', 'siegnij', ['waga', 'zglos1'], True, stan={'zlewka': 'roztwor'}),
  K('hcl', 'Dodano 20 cm³ kwasu solnego 2 mol/dm³ (cylinder lub pipeta).', DODAJ + ';hcl|kwas|solnego|20', 'Dodaj do zlewki 20 cm³ kwasu solnego 2 mol/dm³.', 'Tlenek cynku roztwarza się w kwasie: ZnO + 2HCl → ZnCl₂ + H₂O.', 'dodaję 20 cm3 kwasu solnego do zlewki', 'zlewka', 'przelewanie', ['odwaz'], True, wykl='przemy|płucz|3 cm'),
  K('ogrzej', 'Mieszaninę ogrzewano, ciągle mieszając, do roztworzenia tlenku cynku.', 'ogrzew|ogrzej|podgrzew|podgrzej|grzej|grzeję', 'Ogrzewaj mieszaninę na płycie grzewczej, ciągle mieszając bagietką.', 'Kryterium: ogrzewał mieszaninę, ciągle mieszając, do roztworzenia tlenku cynku.', 'ogrzewam mieszaninę na płycie grzewczej ciągle mieszając', 'zlewka', 'siegnij', ['hcl']),
  K('sacz', 'Roztwór przesączono (po bagietce, nóżka lejka przy ściance) do kolby miarowej 100 cm³.', 'sącz|przesącz|sączen|filtr', 'Przesącz roztwór do kolby miarowej, wlewając po bagietce na sączek.', 'Kryteria: sączył po bagietce; nóżka lejka dotykała ścianki; przesącz w kolbie miarowej 100 cm³.', 'sączę roztwór po bagietce do kolby miarowej', 'stol', 'przelewanie', ['ogrzej'], wykl='przemy|kosz|wyrzuc|wyrzuć'),
  K('przemyj', 'Pozostałość w zlewce przemyto 2×3 cm³ HCl i 3×5 cm³ wody – przez ten sam sączek do kolby.', 'przemy|przepłuk|opłucz|płucz;zlewk|pozostał|osad|sączek', 'Przemyj zlewkę dwa razy po 3 cm³ HCl i trzy razy po 5 cm³ wody, sącząc do tej samej kolby.', 'Przeniesienie ilościowe – bez przemycia część cynku zostałaby w zlewce.', 'przemywam pozostałość w zlewce kwasem i wodą przez ten sam sączek', 'zlewka', 'przelewanie', ['sacz'], True),
  K('kreska', 'Kolbę miarową uzupełniono wodą do kreski, zamknięto korkiem i wymieszano.', 'uzupełn|dopełn|dolew|dolej;kresk|miarow', 'Uzupełnij kolbę miarową wodą do kreski (menisk dolny), zamknij korkiem i wymieszaj.', 'Rezultat 2: kolba wypełniona do kreski, zamknięta, roztwór klarowny.', 'uzupełniam kolbę miarową wodą do kreski i mieszam', 'stol', 'przelewanie', ['przemyj'], stan={'zlewka': 'pusta'}),
  K('opisz', 'Kolbę opisano: „Próbka do badań” i numer stanowiska.', 'opisuj|opisz|opisać|podpis|oznacz|etykiet', 'Opisz kolbę: „Próbka do badań” oraz numer stanowiska.', 'Kryterium rezultatu 2 – łatwo o nim zapomnieć.', 'opisuję kolbę próbka do badań i numer stanowiska', 'stol', 'siegnij', ['kreska']),
  K('zglos2', 'Zgłoszono gotowość do oceny przygotowanej próbki.', 'zgłoś|zgłasz|podnieś|podnos|gotowoś;próbk', 'Zgłoś gotowość do oceny przygotowanej próbki.', 'Próbkę ocenia się bezpośrednio po podniesieniu ręki.', 'zgłaszam gotowość do oceny próbki', 'stol', 'reka', ['opisz']),
  K('pipeta', 'Do kolby stożkowej odpipetowano 25 cm³ roztworu pipetą jednomiarową.', PIPETA + ';25|próbk|roztw', 'Odmierz pipetą jednomiarową 25 cm³ roztworu z „próbki do badań” do kolby stożkowej.', 'Z 100 cm³ bierzesz 25 cm³ – stąd współmierność W = 4.', 'pipetuję 25 cm3 roztworu do kolby stożkowej', 'kolba', 'pipetowanie', ['zglos2'], True, wykl='bufor|wod|15', stan={'kolba': 'bezbarwny'}),
  K('bufor', 'Dodano 10 cm³ buforu amonowego pH 10 – pod włączonym dygestorium.', 'bufor|amonow', 'Dodaj 10 cm³ buforu amonowego – pod dygestorium.', 'Osobne kryterium: bufor amonowy dodawał pod włączonym dygestorium (drażniące opary amoniaku).', 'dodaję 10 cm3 buforu amonowego pod dygestorium', 'kolba', 'przelewanie', ['pipeta'], True),
  K('woda', 'Dodano 15 cm³ wody destylowanej (cylinder miarowy).', DODAJ + ';wod', 'Dodaj 15 cm³ wody destylowanej odmierzonej cylindrem.', 'Kryterium: dodał za pomocą cylindra miarowego wodę destylowaną.', 'dodaję 15 cm3 wody destylowanej do kolby', 'kolba', 'przelewanie', ['bufor'], wykl='kresk|miarow|przemy|zlewk'),
  K('czern', 'Dodano szczyptę czerni eriochromowej T – roztwór fioletowy.', 'czerń|czerni|eriochrom|wskaźnik', 'Dodaj łyżeczką szczyptę czerni eriochromowej T.', 'Wskaźnik tworzy z cynkiem fioletowy kompleks; EDTA wypiera go i barwa zmienia się na niebieską.', 'dodaję szczyptę czerni eriochromowej', 'kolba', 'pipetowanie', ['woda'], True, stan={'kolba': 'fioletowy'}),
  *zestaw('EDTA 0,05 mol/dm³', po=['zglos2'], zglos=False),
  W('miareczkuj', 'miareczkuję do niebieskiej barwy', wymaga=['zero', 'lejek', 'pecherz', 'czern'], opis='Miareczkowanie EDTA do zmiany barwy z fioletowej na niebieską.', podpowiedz='Miareczkuj roztworem EDTA do zmiany barwy na niebieską.', dlaczego='Niebieska barwa wolnego wskaźnika oznacza, że cały cynk związał się z EDTA.', stan={'kolba': 'niebieski', 'biuretaPoziom': 0.65, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety'),
  W('powtorz', 'powtarzam oznaczenie drugi raz', opis='Wykonano drugie miareczkowanie.', podpowiedz='Powtórz miareczkowanie – wymagane są co najmniej dwa.', stan={'kolby': 2}),
  *porzadki(['powtorz'], dodatkowe=[K('saczek', 'Zużyty sączek wyrzucono do kosza na odpady.', 'sączek|sączk;kosz|wyrzuc|wyrzuć|odpad', 'Wyrzuć zużyty sączek do kosza na odpady.', 'Kryterium przebiegu 1 (zaliczane także podczas porządkowania).', 'wyrzucam zużyty sączek do kosza', 'odpady', 'siegnij', ['powtorz'], wykl='przemy|ten sam')]),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', '0,05 mol/dm³'], 'wskaznik': ['czerń', 'eriochromowa T'], 'masaWagi': 'm', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – tlenek cynku',
  'losuj': [{'id': 'zaw', 'od': 23.6, 'do': 26.4}, {'id': 'm', 'od': 0.985, 'do': 1.045, 'miejsca': 3}] + [{'id': f'v{i}', 'wzor': 'zaw/100*m/(0.05*81.37*4)*1000', 'szum': 0.06, 'krok': 0.1, 'miejsca': 1} for i in (1, 2)],
  'odczyty': [waga('m', 'Waga – pasta', 3), info('Etykieta pasty', 'Zawartość tlenku cynku: 25%'), biur('v1', 'Biureta – miareczkowanie 1'), biur('v2', 'Biureta – miareczkowanie 2')],
  'sekcje': [
   {'tytul': 'Wyniki miareczkowania', 'opis': 'cm³ – jedno miejsce po przecinku, dm³ – cztery miejsca.', 'tabela': {'wiersze': 2, 'kolumny': [{'naglowek': 'V EDTA [cm³]', 'pole': 'v{i}'}, {'naglowek': 'V EDTA [dm³]', 'pole': 'vd{i}'}]}},
   {'tytul': 'Dane do obliczeń', 'pola': [pole('vsr', 'V EDTA (średnia) =', 'dm³'), pole('c', 'C EDTA =', 'mol/dm³', 'kr'), pole('mm', 'M ZnO =', 'g/mol', 'kr'), pole('w', 'W =', None, 'kr'), pole('m', 'Masa odważki pasty m =', 'g')]},
   {'tytul': 'Obliczenia i ocena', 'pola': [pole('mzno', 'Zawartość ZnO w próbce do badań:', 'g'), pole('proc', 'Zawartość procentowa ZnO w paście:', '%', 'kr'), pole('ocena', 'Zawartość ZnO (jest zgodna / nie jest zgodna) z etykietą:', szer='dl')]}],
  'brudnopis': ['EDTA reaguje z cynkiem 1 : 1. Stężenie EDTA 0,05 mol/dm³, M ZnO = 81,37 g/mol.', '~1 dm³ EDTA — 0,05 mol | V dm³ — n mol (tyle ZnO jest w 25 cm³)', '~25 cm³ — n mol | 100 cm³ — 4 · n mol (współmierność W = 4)', '~1 mol ZnO — 81,37 g | 4n mol — a g', '~m pasty [g] — 100% | a [g] — X%'],
  'kryteria': [
   kr('Dwie objętości EDTA [cm³] zgodne z odczytem', 'Odczytaj na dolnym menisku, ±0,1 cm³.', liczba('v1', 'v1', 0.1), liczba('v2', 'v2', 0.1)),
   kr('Dwie objętości EDTA [dm³]', 'cm³ dzielisz przez 1000.', liczba('vd1', '$v1/1000', 0.000051), liczba('vd2', '$v2/1000', 0.000051)),
   kr('cm³ z dokładnością do 1 miejsca, dm³ do 4 miejsc po przecinku', 'Np. 15,4 cm³ = 0,0154 dm³.', miejsca('v1', 1), miejsca('v2', 1), miejsca('vd1', 4), miejsca('vd2', 4)),
   kr('Średnia objętość EDTA [dm³] z wyników różniących się najwyżej o 0,2 cm³', 'Średnia z V₁ i V₂ w dm³.', {'typ': 'rozrzut', 'pola': ['v1', 'v2'], 'max': 0.2}, liczba('vsr', 'sr($vd1,$vd2)', 0.000051), pokaz=('sr($vd1,$vd2)', 5, ' dm³')),
   kr('Współmierność kolby miarowej i pipety W = 4', 'Kolba 100 cm³, pipeta 25 cm³: 100 / 25 = 4.', liczba('w', '4', 0.001)),
   kr('Masa odważki pasty z dokładnością do 0,001 g', 'Przepisz masę z wagi – trzy miejsca po przecinku.', liczba('m', 'm', 0.0005), miejsca('m', 3)),
   kr('Obliczona zawartość ZnO w próbce do badań [g]', 'm ZnO = V · C · M · W, z V w dm³.', liczba('c', '0.05', 0.0001), liczba('mm', '81.37', 0.01), liczba('mzno', '$vsr*0.05*81.37*4', 0.0015), pokaz=('$vsr*0.05*81.37*4', 3, ' g')),
   kr('Obliczona zawartość procentowa ZnO w paście', 'm pasty — 100%, m ZnO — x%.', liczba('proc', '$mzno/$m*100', 0.6), pokaz=('$mzno/$m*100', 0, '%')),
   kr('m ZnO do trzeciego miejsca po przecinku, zawartość procentowa do całości', 'Zaokrąglij: gramy do 0,001, procenty do całości.', miejsca('mzno', 3), miejsca('proc', 0)),
   kr('Ocena adekwatna do wyniku i etykiety (25%)', 'Porównaj swój wynik (zaokrąglony do całości) z 25%.', {'typ': 'wybor', 'pole': 'ocena', 'wzor': '0.5-abs($proc-25)', 'tak': ['jest zgodna', 'zgodna'], 'nie': ['nie jest zgodna', 'niezgodna', 'nie zgodna']}),
  ]},
}
zapisz('04-tlenek-cynku.json', P)
print('ok 3-4')

# ───────────────────────── 5. NaCl – metoda Mohra
P = {
 'id': '05-nacl-mohr', 'tytul': 'Sól w marynacie do papryki', 'zrodlo': 'CHM.04 – styczeń 2025', 'metoda': 'Precypitometria – argentometria (metoda Mohra)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Przygotuj próbkę i wykonaj oznaczenie zawartości soli NaCl w marynacie do papryki.\nZmontuj zestaw do sączenia oraz zestaw do miareczkowania. Napełnij biuretę titrantem. Zgłoś gotowość do oceny obu zestawów przez podniesienie ręki.\nMieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niezużyte roztwory i próbkę pozostaw na stanowisku.'},
  {'tytul': 'Procedura', 'tresc': '1. Przygotowanie próbki\nPrzygotować sączek karbowany i przesączyć zalewę znad papryki. Odmierzyć pipetą 25 cm³ przesączu do kolby miarowej 100 cm³, dopełnić wodą do kreski i opisać (rodzaj próbki i produktu). Zawartość delikatnie wymieszać – energiczne mieszanie powoduje pienienie.\n2. Wykonanie oznaczenia\nDo czterech kolb stożkowych odmierzyć po 10 cm³ roztworu (odpowiada to 2,5 cm³ lub 2,5 g marynaty).\nW jednej próbce ustalić liczbę kropli NaOH 1% potrzebną do zobojętnienia: dodać 2 krople fenoloftaleiny i wkraplać NaOH do jasnoróżowego zabarwienia. Pozostałe próbki zobojętnić tą samą liczbą kropli, bez fenoloftaleiny.\nDodać po 1 cm³ chromianu(VI) potasu 10% i miareczkować azotanem(V) srebra(I) 0,1 mol/dm³ do trwałej ceglastopomarańczowej barwy.\n3. Obliczenia\nx = (a · n · 0,05845 · 100) / b\n- x – zawartość NaCl [% wagowe]\n- a – objętość AgNO₃ [cm³]\n- n – stężenie AgNO₃ [mol/dm³]\n- b – ilość marynaty w roztworze miareczkowanym [g lub cm³]\nWynik: średnia z co najmniej dwóch oznaczeń nieróżniących się o więcej niż 0,2; z dokładnością do 0,1%. Przeliczyć na gramy w 1 kg produktu.'}],
 'kroki': [
  K('saczenie_zestaw', 'Zestaw do sączenia zmontowany: sączek karbowany w lejku, lejek w pierścieniu, nóżka lejka przy ściance zlewki.', 'zmont|montuj|montaż|złóż|składa|przygotow|ustaw;sącz', 'Zmontuj zestaw do sączenia z sączkiem karbowanym.', 'Rezultat 1: sączek nie wystaje poza lejek, lejek w pierścieniu, pod nim zlewka, nóżka dotyka ścianki.', 'montuję zestaw do sączenia z sączkiem karbowanym', 'zlewka', 'siegnij', wykl='rozmont|demont|miareczk'),
  *[dict(k, wykluczajace=k['wykluczajace'] + ['sącz']) if k['id'] == 'montaz' else k for k in zestaw('AgNO₃ 0,1 mol/dm³')],
  K('przesacz', 'Zalewę znad papryki przesączono przez sączek karbowany.', 'przesącz|sączę|sącz|przefiltr;zalew|marynat|próbk', 'Przesącz zalewę znad papryki.', 'Kryterium przebiegu: przygotowując próbkę, przesączył zalewę.', 'przesączam zalewę znad papryki', 'zlewka', 'przelewanie', ['saczenie_zestaw', 'zglos'], wykl='zestaw|montuj|zmont|rozmont', stan={'zlewka': 'roztwor'}),
  K('pipeta25', 'Pipetą jednomiarową odmierzono 25 cm³ przesączu do kolby miarowej 100 cm³.', PIPETA + ';25|przesącz|miarow', 'Odmierz pipetą 25 cm³ przesączu do kolby miarowej 100 cm³.', 'Kryterium: pobrał pipetą jednomiarową zalewę i przeniósł ilościowo do kolby miarowej.', 'pipetuję 25 cm3 przesączu do kolby miarowej', 'stol', 'pipetowanie', ['przesacz'], True, wykl='10 cm|stożkow|kresk'),
  K('kreska', 'Kolbę miarową dopełniono wodą do kreski, opisano i delikatnie wymieszano.', 'dopełn|uzupełn|dolew|dolej;kresk|miarow|wod', 'Dopełnij kolbę wodą do kreski, opisz ją i delikatnie wymieszaj.', 'Kryterium: dopełnił kolbę do kreski, zamknął korkiem i wymieszał. Delikatnie – roztwór się pieni.', 'dopełniam kolbę miarową wodą do kreski i delikatnie mieszam', 'stol', 'przelewanie', ['pipeta25']),
  K('porcje', 'Do czterech kolb stożkowych odmierzono po 10 cm³ roztworu.', PIPETA + ';10|stożkow|czter|4 kolb', 'Odmierz pipetą po 10 cm³ roztworu do czterech kolb stożkowych.', '10 cm³ roztworu odpowiada 2,5 cm³ marynaty – to „b” we wzorze.', 'odmierzam pipetą po 10 cm3 roztworu do czterech kolb stożkowych', 'kolba', 'pipetowanie', ['kreska'], True, wykl='25|miarow', stan={'kolba': 'bezbarwny'}),
  K('zobojetnij1', 'W pierwszej próbce: 2 krople fenoloftaleiny i NaOH 1% do jasnoróżowej barwy – policzono krople.', 'fenoloft|policz|licz|ustal|pierwsz;zoboj|naoh|kropl|wodorotlen', 'W jednej próbce dodaj 2 krople fenoloftaleiny i wkraplaj NaOH 1% do jasnoróżowej barwy, licząc krople.', 'Metoda Mohra wymaga odczynu obojętnego; liczbę kropli wpisujesz do karty.', 'w pierwszej próbce dodaję fenoloftaleinę i wkraplam NaOH licząc krople', 'kolba', 'pipetowanie', ['porcje'], True, wykl='pozostał|bez fenol|resztę|tą samą'),
  K('zobojetnij2', 'Pozostałe próbki zobojętniono tą samą liczbą kropli NaOH – bez fenoloftaleiny.', 'pozostał|reszt|kolejn|tą samą|tyle samo|bez fenol;zoboj|naoh|kropl|próbk', 'Pozostałe próbki zobojętnij tą samą liczbą kropli NaOH, bez fenoloftaleiny.', 'Fenoloftaleina utrudniłaby zauważenie ceglastej barwy w punkcie końcowym.', 'pozostałe próbki zobojętniam tą samą liczbą kropli NaOH bez fenoloftaleiny', 'kolba', 'pipetowanie', ['zobojetnij1'], True),
  K('chromian', 'Dodano po 1 cm³ chromianu(VI) potasu 10% – roztwór żółty.', 'chromian|k2cro4|wskaźnik', 'Dodaj po 1 cm³ roztworu chromianu(VI) potasu.', 'Chromian jest wskaźnikiem: po strąceniu chlorków powstaje ceglasty Ag₂CrO₄.', 'dodaję po 1 cm3 chromianu potasu', 'kolba', 'pipetowanie', ['zobojetnij2'], True, stan={'kolba': 'zolty'}),
  W('miareczkuj', 'miareczkuję do ceglastej barwy', wymaga=['zglos', 'chromian'], opis='Miareczkowanie AgNO₃ do trwałej ceglastopomarańczowej barwy.', podpowiedz='Miareczkuj roztworem AgNO₃ do trwałej ceglastopomarańczowej barwy.', dlaczego='Najpierw strąca się biały AgCl, a po wyczerpaniu chlorków – ceglasty Ag₂CrO₄.', stan={'kolba': 'ceglasty', 'biuretaPoziom': 0.65, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety'),
  W('powtorz', 'powtarzam oznaczenie jeszcze dwa razy', opis='Wykonano kolejne oznaczenia – razem co najmniej 3.'),
  W('odpady', 'przelewam mieszaniny poreakcyjne do pojemnika na odpady ciekłe', wymaga=['powtorz']),
  K('rozmontuj_sacz', 'Zestaw do sączenia rozmontowany.', 'rozmont|zdemont|demont|rozkład|rozbier|rozłóż;sącz', 'Rozmontuj zestaw do sączenia.', 'Kryterium porządkowania: zestaw do sączenia jest rozmontowany.', 'rozmontowuję zestaw do sączenia', 'zlewka', 'siegnij', ['powtorz'], stan={'zlewka': 'pusta'}),
  W('rozmontuj', 'rozmontowuję zestaw do miareczkowania', wymaga=['powtorz'], wykl='sącz'),
  W('myj', 'myję szkło laboratoryjne'),
  W('stol', 'wycieram stół', wymaga=['myj', 'rozmontuj', 'rozmontuj_sacz']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['AgNO₃', '0,1 mol/dm³'], 'wskaznik': ['K₂CrO₄', '10%'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – sól w marynacie',
  'losuj': [{'id': 'zaw', 'od': 0.9, 'do': 1.1}, {'id': 'krople', 'wybierz': [3, 4, 5, 6]}] + [{'id': f'v{i}', 'wzor': 'zaw*2.5/(0.1*0.05845*100)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [wysw('krople', 'Krople NaOH do zobojętnienia', 0, 'kropli'), info('Etykieta marynaty', 'Sól: 10,0 g w 1 kg produktu'), biur('v1', 'Biureta – próbka 1'), biur('v2', 'Biureta – próbka 2'), biur('v3', 'Biureta – próbka 3')],
  'sekcje': [
   {'tytul': 'Część A', 'opis': 'Strzałkę zapisz jako -> albo =. Osad możesz oznaczyć strzałką w dół lub pominąć.', 'pola': [
     pole('r1', 'Reakcja oznaczania (cząsteczkowo):', szer='max'), pole('r2', 'Reakcja wskaźnika (cząsteczkowo):', szer='max'),
     pole('r3', 'Reakcja oznaczania (jonowo):', szer='max'), pole('r4', 'Reakcja wskaźnika (jonowo):', szer='max'),
     pole('wsk', 'Wskaźnik:', szer='dl'), pole('titrant', 'Titrant (wzór, nazwa, stężenie):', szer='max'), pole('krople', 'Liczba kropli NaOH do zobojętnienia:', szer='kr')]},
   {'tytul': 'Część B', 'tabela': {'wiersze': 3, 'kolumny': [{'naglowek': 'Marynata w roztworze [cm³]', 'pole': 'b{i}'}, {'naglowek': 'V AgNO₃ [cm³]', 'pole': 'v{i}'}, {'naglowek': 'NaCl [% m/m]', 'pole': 'x{i}'}, {'naglowek': 'NaCl [g/kg]', 'pole': 'g{i}'}]},
    'pola': [pole('xsr', 'Średnia zawartość NaCl:', '% (m/m)', 'kr'), pole('gsr', 'Średnia zawartość NaCl:', 'g/1 kg', 'kr'), pole('etyk', 'Zawartość soli na etykiecie:', 'g/kg', 'kr'), pole('wniosek', 'Zawartość soli (zgodna / niezgodna) z etykietą:', szer='dl')]}],
  'brudnopis': ['1 cm³ AgNO₃ 0,1 mol/dm³ strąca chlorki z 0,005845 g NaCl (0,1 · 0,05845).', '~1 cm³ AgNO₃ — 0,005845 g NaCl | a cm³ — y g NaCl', '~2,5 g marynaty — 100% | y g — x%', 'Przeliczenie na 1 kg:', '~100 g marynaty — x g NaCl | 1000 g — z g NaCl', 'Za zgodną z etykietą przyjmij zawartość 10,0 ± 1,0 g/kg.'],
  'kryteria': [
   kr('Równanie: AgNO₃ + NaCl → AgCl↓ + NaNO₃', 'AgNO₃ + NaCl → AgCl↓ + NaNO₃', rown('r1', ['agno3', 'nacl'], ['agcl', 'nano3'])),
   kr('Równanie: 2AgNO₃ + K₂CrO₄ → Ag₂CrO₄↓ + 2KNO₃', '2AgNO₃ + K₂CrO₄ → Ag₂CrO₄↓ + 2KNO₃', rown('r2', ['2agno3', 'k2cro4'], ['ag2cro4', '2kno3'])),
   kr('Równanie jonowe: Ag⁺ + Cl⁻ → AgCl', 'Ag⁺ + Cl⁻ → AgCl↓', rown('r3', ['ag', 'cl'], ['agcl'])),
   kr('Równanie jonowe: 2Ag⁺ + CrO₄²⁻ → Ag₂CrO₄', '2Ag⁺ + CrO₄²⁻ → Ag₂CrO₄↓', rown('r4', ['2ag', 'cro42'], ['ag2cro4'])),
   kr('Wskaźnik: chromian(VI) potasu', 'Wskaźnikiem jest chromian(VI) potasu, K₂CrO₄.', tekst('wsk', 'chromian', 'k2cro4')),
   kr('Titrant: AgNO₃, azotan(V) srebra(I), 0,1 mol/dm³', 'Podaj wzór, nazwę i stężenie.', tekst('titrant', 'agno3', 'azotan'), tekst('titrant', '0,1', '0.1')),
   kr('Liczba kropli NaOH zgodna ze stanem faktycznym', 'Przepisz liczbę kropli z odczytu.', liczba('krople', 'krople', 0.1)),
   kr('Objętość marynaty w roztworze miareczkowanym: 2,5 cm³', '10 cm³ roztworu odpowiada 2,5 cm³ marynaty.', *[liczba(f'b{i}', '2.5', 0.01) for i in (1, 2, 3)]),
   kr('Trzy objętości AgNO₃ zgodne z odczytem', 'Odczytaj na dolnym menisku, ±0,05 cm³.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('Zawartość NaCl w % wagowych dla trzech próbek', 'x = a · 0,1 · 0,05845 · 100 / 2,5. Próbka 1:', *[liczba(f'x{i}', f'$v{i}*0.1*0.05845*100/2.5', 0.06) for i in (1, 2, 3)], pokaz=('$v1*0.1*0.05845*100/2.5', 1, '%')),
   kr('Zawartość NaCl w g/1 kg dla trzech próbek', '1% to 10 g w 1 kg.', *[liczba(f'g{i}', f'$x{i}*10', 0.06) for i in (1, 2, 3)]),
   kr('Średnie: w % wagowych i w g/1 kg', 'Średnia z trzech wyników.', liczba('xsr', 'sr($x1,$x2,$x3)', 0.06), liczba('gsr', '$xsr*10', 0.06)),
   kr('Zawartość procentowa z dokładnością do jednego miejsca po przecinku', 'Zaokrąglij procenty do 0,1.', *[miejsca(p, 1) for p in ('x1', 'x2', 'x3', 'xsr')]),
   kr('Zawartość NaCl podana na etykiecie', 'Na etykiecie: 10,0 g/kg.', liczba('etyk', '10', 0.01)),
   kr('Wniosek adekwatny do wyników i etykiety', 'Porównaj średnią w g/kg z 10,0 g/kg (tu: zgodna, jeśli różnica nie przekracza 1,0 g/kg).', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '1.0-abs($gsr-10)+0.000001', 'tak': ['zgodna'], 'nie': ['niezgodna', 'nie zgodna', 'nie jest zgodna']}),
  ]},
}
zapisz('05-nacl-mohr.json', P)

# ───────────────────────── 6. Tlen rozpuszczony – Winkler
SKOK = lambda a: f'min(1,max(0,($x-{a})*1000000+1))'
P = {
 'id': '06-tlen-winkler', 'tytul': 'Tlen rozpuszczony w wodzie', 'zrodlo': 'CHM.04 – czerwiec 2023', 'metoda': 'Redoksymetria – jodometria (metoda Winklera) + pH-metr', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Wykonaj oznaczenie zawartości tlenu rozpuszczonego w badanej wodzie metodą Winklera oraz zmierz pH badanej wody.\nOceń wodę, porównując wyniki z wartościami granicznymi dla klas jakości wód powierzchniowych.\nMieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe.'},
  {'tytul': 'Procedura – tlen metodą Winklera', 'tresc': 'Do butelki z badaną wodą dodać możliwie najgłębiej pod powierzchnię 2 cm³ roztworu MnSO₄ i 4 cm³ zasadowego roztworu KI. Zamknąć szczelnie korkiem bez pęcherzyka powietrza, dokładnie wymieszać i pozostawić w ciemnym miejscu do opadnięcia osadu (około 10 minut).\nPod powierzchnię wprowadzić 2 cm³ H₂SO₄ 95%, zamknąć i mieszać do całkowitego rozpuszczenia osadu. Pozostawić w ciemnym miejscu na 5 minut.\nDo kolby stożkowej odmierzyć pipetą 100 cm³ roztworu i miareczkować Na₂S₂O₃ 0,0250 mol/dm³ do słomkowego zabarwienia. Dodać około 2 cm³ skrobi i szybko miareczkować do odbarwienia.\nObliczenia\nX = (0,2 · V śr · 1000) / V\n- X – zawartość tlenu [mg O₂/dm³]\n- 0,2 – mg tlenu odpowiadające 1 cm³ Na₂S₂O₃\n- V śr – średnia objętość Na₂S₂O₃ [cm³] z wyników różniących się najwyżej o 0,2 cm³\n- V – objętość próbki wody [cm³]\nXn = X · 100 / Xt\n- Xn – stopień nasycenia [%]\n- Xt – rozpuszczalność tlenu w danej temperaturze (tabela A)\nWyniki z dokładnością do 0,1.'},
  {'tytul': 'Tabela A – rozpuszczalność tlenu [mg O₂/dm³]', 'tresc': '- 16 °C – 9,84\n- 17 °C – 9,66\n- 18 °C – 9,46\n- 19 °C – 9,27\n- 20 °C – 9,08\n- 21 °C – 8,90\n- 22 °C – 8,73\n- 23 °C – 8,57\n- 24 °C – 8,41'},
  {'tytul': 'Tabela B – klasy jakości wód', 'tresc': 'Tlen rozpuszczony [mg O₂/dm³]\n- klasa I: 7 i powyżej\n- klasa II: 6 i powyżej\n- klasa III: 5 i powyżej\n- klasa IV: 4 i powyżej\n- klasa V: poniżej 4\nWartość pH\n- klasa I: 6,6–8,5\n- klasa II: 6,0–8,5\n- klasa III: 6,0–9,0\n- klasa IV: 5,5–9,0\n- klasa V: poniżej 5,5 lub powyżej 9,0'},
  {'tytul': 'Procedura – pomiar pH', 'tresc': 'Uruchomić pehametr. Elektrodę spłukać wodą destylowaną i osuszyć bibułą. Do zlewki odmierzyć 50 cm³ badanej wody i wykonać pomiar pH z dokładnością do 0,1.'}],
 'kroki': [
  K('utrwal', 'Pod powierzchnię wody dodano 2 cm³ MnSO₄ i 4 cm³ zasadowego KI.', 'mnso4|mangan|jodek|ki ', 'Dodaj pod powierzchnię wody 2 cm³ MnSO₄ i 4 cm³ zasadowego roztworu KI.', 'Tlen utlenia mangan(II) w środowisku zasadowym – tak „utrwala się” tlen w próbce.', 'dodaję pod powierzchnię wody MnSO4 i zasadowy jodek potasu', 'kolba', 'pipetowanie', [], True, stan={'kolba': 'bezbarwny'}),
  K('zamknij1', 'Butelkę zamknięto bez pęcherzyka powietrza, wymieszano i odstawiono w ciemne miejsce do opadnięcia osadu.', 'zamyk|zamkn|zakork|korkiem|odstaw|ciemn', 'Zamknij butelkę korkiem bez pęcherzyka powietrza, wymieszaj i odstaw w ciemne miejsce na ok. 10 minut.', 'Pęcherzyk powietrza dostarczyłby dodatkowy tlen i zawyżył wynik.', 'zamykam butelkę korkiem, mieszam i odstawiam w ciemne miejsce', 'kolba', 'mieszanie', ['utrwal'], wykl='kwas|h2so4', stan={'kolba': 'brunatny'}),
  K('kwas', 'Pod powierzchnię wprowadzono 2 cm³ H₂SO₄ 95%, zamknięto, wymieszano do rozpuszczenia osadu i odstawiono na 5 minut.', 'h2so4|kwas|siarkow', 'Wprowadź pod powierzchnię 2 cm³ stężonego H₂SO₄, zamknij, wymieszaj do rozpuszczenia osadu i odstaw na 5 minut.', 'W środowisku kwasowym wydziela się jod w ilości równoważnej tlenowi.', 'dodaję pod powierzchnię 2 cm3 kwasu siarkowego, zamykam i mieszam', 'kolba', 'pipetowanie', ['zamknij1'], True, stan={'kolba': 'zolty'}),
  *zestaw('Na₂S₂O₃ 0,0250 mol/dm³', zglos=False, biureta='biureta 10 cm³'),
  K('pipeta100', 'Pipetą jednomiarową odmierzono 100 cm³ roztworu do kolby stożkowej.', PIPETA + ';100|stożkow|roztw', 'Odmierz pipetą jednomiarową 100 cm³ roztworu do kolby stożkowej.', 'Kryterium: odmierzył pipetą jednomiarową 100 cm³; V = 100 cm³ we wzorze.', 'pipetuję 100 cm3 roztworu do kolby stożkowej', 'kolba', 'pipetowanie', ['kwas'], True, wykl='50|zlewk'),
  W('miareczkuj', 'miareczkuję do słomkowej barwy', wymaga=['zero', 'lejek', 'pecherz', 'pipeta100'], opis='Miareczkowanie Na₂S₂O₃ do słomkowego zabarwienia.', podpowiedz='Miareczkuj tiosiarczanem do słomkowego (jasnożółtego) zabarwienia.', dlaczego='Skrobię dodaje się dopiero przy słomkowej barwie – przy dużym stężeniu jodu kompleks ze skrobią trudno się rozkłada.', wykl='zestaw|powtórz|drug|trzec|kolejn|jeszcze|ponown|odbarw|bezbarw|skrobi', stan={'kolba': 'slomkowy', 'biuretaPoziom': 0.8, 'kolbaMiejsce': 'biureta'}),
  K('skrobia', 'Dodano ok. 2 cm³ roztworu skrobi – roztwór granatowy.', DODAJ + ';skrobi', 'Dodaj wkraplaczem około 2 cm³ roztworu skrobi.', 'Skrobia z jodem daje granatowe zabarwienie – wyraźnie widać koniec miareczkowania.', 'dodaję 2 cm3 skrobi', 'kolba', 'pipetowanie', ['miareczkuj'], wykl='miareczk', stan={'kolba': 'granatowy'}),
  K('odbarw', 'Miareczkowanie dokończono do odbarwienia próbki.', 'miareczk|dokańcz|dokończ;odbarw|bezbarw|zanik|znikn|końca', 'Miareczkuj szybko do odbarwienia się próbki.', 'Odbarwienie oznacza, że cały jod przereagował z tiosiarczanem.', 'miareczkuję do odbarwienia', 'statyw', 'miareczkowanie', ['skrobia'], True, stan={'kolba': 'bezbarwny', 'biuretaPoziom': 0.6}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['odbarw']),
  W('powtorz', 'powtarzam oznaczenie drugi raz', opis='Wykonano drugie miareczkowanie.', podpowiedz='Powtórz miareczkowanie – wymagane są co najmniej dwa.', stan={'kolby': 2}),
  K('temperatura', 'Zmierzono temperaturę badanej wody.', 'temperatur|termometr', 'Zmierz temperaturę badanej wody termometrem.', 'Temperatura jest potrzebna, żeby odczytać rozpuszczalność tlenu Xt z tabeli A.', 'mierzę temperaturę wody termometrem', 'zlewka', 'siegnij'),
  K('elektroda1', 'Elektroda opłukana wodą destylowaną i osuszona bibułą.', 'opłucz|spłucz|przemy|płucz|osusz;elektrod', 'Opłucz elektrodę wodą destylowaną i osusz bibułą.', 'Kryterium przebiegu 2.', 'opłukuję elektrodę wodą destylowaną i osuszam bibułą', 'zlewka', 'siegnij', wykl='po pomiar|ponown'),
  K('ph', 'Do zlewki odmierzono 50 cm³ badanej wody i zmierzono pH.', 'zmierz|mierz|pomiar|odczyt|zanurz;ph|pehametr', 'Odmierz do zlewki 50 cm³ badanej wody i zmierz pH z dokładnością do 0,1.', 'Kryterium: pobrał do zlewki około 50 cm³ wody i wykonał pomiar pH.', 'odmierzam 50 cm3 wody do zlewki i mierzę pH', 'zlewka', 'siegnij', ['elektroda1'], wykl='biuret|temperatur', stan={'zlewka': 'roztwor'}),
  K('elektroda2', 'Po pomiarze elektrodę ponownie opłukano i osuszono.', 'po pomiar|ponown|znów|znowu|jeszcze raz;elektrod', 'Po pomiarze ponownie opłucz i osusz elektrodę.', 'Osobne kryterium: po wykonaniu pomiaru przemył elektrodę.', 'po pomiarze ponownie opłukuję elektrodę', 'zlewka', 'siegnij', ['ph']),
  *porzadki(['powtorz', 'elektroda2', 'temperatura'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['Na₂S₂O₃', '0,0250 mol/dm³'], 'wskaznik': ['skrobia', '0,5%'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'phmetr': True},
 'karta': {
  'tytul': 'Karta wyników – tlen rozpuszczony',
  'losuj': [{'id': 'x', 'od': 5.2, 'do': 9.4}, {'id': 't', 'wybierz': [18, 19, 20, 21, 22]}, {'id': 'xt', 'wzor': '9.46-0.1825*(t-18)'}, {'id': 'ph', 'od': 6.8, 'do': 8.3, 'miejsca': 1}] + [{'id': f'v{i}', 'wzor': 'x/2', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [biur('v1', 'Biureta – miareczkowanie 1'), biur('v2', 'Biureta – miareczkowanie 2'), wysw('t', 'Termometr', 0, '°C'), wysw('ph', 'Pehametr', 1, 'pH')],
  'sekcje': [
   {'tytul': 'Tabela 3. Dokumentacja z badań', 'pola': [pole('vp', 'Objętość próbki wody użytej do miareczkowania V =', 'cm³', 'kr'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('vsr', 'V śr =', 'cm³', 'kr'),
     pole('x', 'Zawartość tlenu rozpuszczonego X =', 'mg O₂/dm³', 'kr'), pole('t', 'Temperatura badanej wody:', '°C', 'kr'), pole('xt', 'Rozpuszczalność tlenu Xt (tabela A):', 'mg O₂/dm³', 'kr'), pole('xn', 'Stopień nasycenia wody tlenem Xn =', '%', 'kr'), pole('ph', 'pH badanej wody:', szer='kr')]},
   {'tytul': 'Tabela 4. Ocena wody', 'opis': 'Klasę wpisz cyfrą od 1 do 5.', 'pola': [pole('kt', 'Klasa czystości – tlen rozpuszczony:', szer='kr'), pole('kph', 'Klasa czystości – pH:', szer='kr'), pole('ocena', 'Ocena wody – klasa czystości (wg gorszego wskaźnika):', szer='kr')]}],
  'brudnopis': ['1 cm³ Na₂S₂O₃ 0,0250 mol/dm³ odpowiada 0,2 mg tlenu.', '~1 cm³ Na₂S₂O₃ — 0,2 mg O₂ | V śr cm³ — a mg O₂ (w 100 cm³ wody)', '~100 cm³ wody — a mg O₂ | 1000 cm³ — X mg O₂', 'Stopień nasycenia:', '~Xt (z tabeli A) — 100% | X — Xn%'],
  'kryteria': [
   kr('Objętość próbki wody pobranej do analizy – 100 cm³', 'Do miareczkowania odmierzasz 100 cm³.', liczba('vp', '100', 0.1)),
   kr('Dwa wyniki miareczkowania w cm³', 'Odczytaj na dolnym menisku, ±0,05 cm³.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Średnia z wyników nieróżniących się o więcej niż 0,2 cm³', 'Średnia arytmetyczna V₁ i V₂.', {'typ': 'rozrzut', 'pola': ['v1', 'v2'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2)', 0.03), pokaz=('sr($v1,$v2)', 2, ' cm³')),
   kr('Obliczona zawartość tlenu rozpuszczonego', 'X = 0,2 · V śr · 1000 / 100.', liczba('x', '0.2*$vsr*1000/100', 0.06), pokaz=('0.2*$vsr*1000/100', 1, ' mg O₂/dm³')),
   kr('Wartość zmierzonej temperatury wody', 'Przepisz temperaturę z termometru.', liczba('t', 't', 0.1)),
   kr('Rozpuszczalność tlenu odczytana z tabeli A', 'Znajdź w tabeli A wiersz dla swojej temperatury.', liczba('xt', 'xt', 0.03)),
   kr('Obliczony stopień nasycenia wody tlenem', 'Xn = X · 100 / Xt.', liczba('xn', '$x*100/$xt', 0.6), pokaz=('$x*100/$xt', 1, '%')),
   kr('Zawartość tlenu i stopień nasycenia z dokładnością do 0,1', 'Jedno miejsce po przecinku.', miejsca('x', 1), miejsca('xn', 1)),
   kr('Wynik pomiaru pH badanej wody', 'Przepisz pH z pehametru.', liczba('ph', 'ph', 0.05)),
   kr('Klasa czystości pod względem tlenu rozpuszczonego', 'Porównaj X z tabelą B: I ≥ 7, II ≥ 6, III ≥ 5, IV ≥ 4, V < 4.', liczba('kt', f'5-{SKOK(4)}-{SKOK(5)}-{SKOK(6)}-{SKOK(7)}', 0.1)),
   kr('Klasa czystości pod względem pH', 'pH w zakresie 6,6–8,5 to klasa I.', liczba('kph', '1', 0.1)),
   kr('Ocena wody – zakwalifikowanie do klasy', 'O klasie decyduje gorszy wskaźnik (wyższy numer klasy).', liczba('ocena', 'max($kt,$kph)', 0.1)),
  ]},
}
zapisz('06-tlen-winkler.json', P)
print('ok 5-6')

# ───────────────────────── 7. Kwas octowy – miareczkowanie potencjometryczne i wobec wskaźnika
P = {
 'id': '07-ocet', 'tytul': 'Kwas octowy w occie', 'zrodlo': 'CHM.04 – styczeń 2024', 'metoda': 'Miareczkowanie potencjometryczne + alkacymetria wobec wskaźnika', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Przygotuj próbkę octu (procedura 1). Wykonaj oznaczenie kwasu octowego metodą miareczkowania potencjometrycznego (procedura 2): zapisz wyniki, sporządź krzywą pH = f(V NaOH), wyznacz graficznie punkt końcowy (PK), jego pH i objętość V PK.\nNa podstawie krzywej dobierz wskaźnik i wykonaj oznaczenie metodą miareczkowania wobec wskaźnika (procedura 3).\nPorównaj wyniki ze stężeniem deklarowanym przez producenta. Przed miareczkowaniem potencjometrycznym zgłoś gotowość do oceny zestawu.'},
  {'tytul': 'Procedury', 'tresc': 'Procedura 1. Przygotowanie próbki\nDo kolby miarowej 100 cm³ pobrać pipetą 10 cm³ octu i rozcieńczyć wodą do kreski. Gęstość octu przyjąć 1 g/cm³.\nProcedura 2. Miareczkowanie potencjometryczne\nDo zlewki 250 cm³ pobrać pipetą 20 cm³ roztworu octu i dodać 80 cm³ wody. Zlewkę umieścić na mieszadle magnetycznym, zanurzyć element mieszający i elektrodę. Biuretę z NaOH 0,250 mol/dm³ ustawić nad zlewką. Dodawać NaOH porcjami, po każdej porcji wymieszać, zatrzymać mieszadło i odczytać pH. Pehametr jest wykalibrowany.\nProcedura 3. Miareczkowanie wobec wskaźnika\nDo kolby stożkowej pobrać pipetą 20 cm³ roztworu octu, dodać 30 cm³ wody i 2 krople wskaźnika: oranż metylowy (pH 3,1–4,4) albo fenoloftaleina (pH 8,2–10,0). Miareczkować NaOH 0,250 mol/dm³ do pierwszej trwałej zmiany barwy. Wykonać co najmniej dwa razy.\nObliczenia\nX = (V · C · M · 5) / 100\n- X – zawartość kwasu octowego [%]\n- V – objętość NaOH [cm³]\n- C – 0,250 mol/dm³\n- M – 60,05 g/mol\n- 5 – współmierność kolby miarowej i pipety\nWynik z dokładnością do całości.\nProcedura 4. Porządkowanie\nOdłączyć pehametr, elektrodę przemyć wodą destylowaną i osuszyć. Rozmontować zestaw. Mieszaniny poreakcyjne przelać do pojemnika na odpady ciekłe.'}],
 'kroki': [
  K('rozciencz', 'Pipetą pobrano 10 cm³ octu do kolby miarowej 100 cm³ i rozcieńczono wodą do kreski.', PIPETA + '|rozcieńcz;10|ocet|octu|miarow', 'Pobierz pipetą 10 cm³ octu do kolby miarowej 100 cm³ i rozcieńcz wodą do kreski.', 'Kryterium wykazu sprzętu: kolba miarowa 100 cm³ i pipeta jednomiarowa 10 cm³.', 'pipetuję 10 cm3 octu do kolby miarowej i rozcieńczam do kreski', 'stol', 'pipetowanie', [], True, wykl='20|zlewk|stożkow|80|30'),
  K('zlewka20', 'Do zlewki 250 cm³ pobrano pipetą 20 cm³ roztworu octu i dodano 80 cm³ wody.', PIPETA + '|' + DODAJ + ';zlewk|80', 'Pobierz pipetą 20 cm³ roztworu do zlewki 250 cm³ i dodaj 80 cm³ wody.', 'Kryteria: pobrał roztwór pipetą z gruszką, dodał wodę destylowaną.', 'pipetuję 20 cm3 roztworu do zlewki i dodaję 80 cm3 wody', 'zlewka', 'przelewanie', ['rozciencz'], True, wykl='stożkow|30|fenoloft', stan={'zlewka': 'roztwor'}),
  K('mieszadlo', 'Zlewka stoi na mieszadle magnetycznym, w roztworze element mieszający i elektroda.', 'mieszadł|mieszadeł|dipol|elektrod;umieszcz|staw|ustaw|zanurz|wkład|włóż|włącz', 'Postaw zlewkę na mieszadle magnetycznym, włóż element mieszający i zanurz elektrodę.', 'Kryterium: zlewka na mieszadle, element mieszający zanurzony, elektroda i czujnik na statywie.', 'stawiam zlewkę na mieszadle magnetycznym i zanurzam elektrodę', 'zlewka', 'siegnij', ['zlewka20'], wykl='opłucz|przemy|osusz|odłącz'),
  *zestaw('NaOH 0,250 mol/dm³', biureta='biureta 25 cm³'),
  K('potencjo', 'Miareczkowanie potencjometryczne: NaOH dodawano porcjami, po każdej odczytano pH (19 punktów).', 'miareczk|dodaj|dodaję;porcj|potencjometr|ph', 'Dodawaj NaOH porcjami z tabeli; po każdej porcji wymieszaj, zatrzymaj mieszadło i odczytaj pH.', 'Kryterium: po każdej porcji odczytywał pH po wymieszaniu i ustabilizowaniu wskazań.', 'miareczkuję potencjometrycznie porcjami i odczytuję pH po każdej porcji', 'statyw', 'kranik', ['zglos', 'mieszadlo'], True, wykl='fenoloft|wskaźnik|różow', stan={'biuretaPoziom': 0.3}),
  K('elektroda', 'Po miareczkowaniu elektrodę opłukano wodą destylowaną i osuszono.', 'opłucz|przemy|spłucz|płucz|osusz;elektrod', 'Opłucz elektrodę wodą destylowaną i osusz bibułą.', 'Kryterium: po zakończeniu miareczkowania opłukał elektrodę i osuszył.', 'opłukuję elektrodę wodą destylowaną i osuszam', 'zlewka', 'siegnij', ['potencjo'], wykl='odłącz'),
  K('kolba20', 'Do kolby stożkowej pobrano 20 cm³ roztworu octu i dodano 30 cm³ wody.', PIPETA + '|' + DODAJ + ';stożkow|30', 'Pobierz pipetą 20 cm³ roztworu do kolby stożkowej i dodaj 30 cm³ wody.', 'Kryteria przebiegu 2: pobrał roztwór pipetą, dodał wodę.', 'pipetuję 20 cm3 roztworu do kolby stożkowej i dodaję 30 cm3 wody', 'kolba', 'przelewanie', ['potencjo'], True, wykl='zlewk|80|fenoloft', stan={'kolba': 'bezbarwny'}),
  K('fenol', 'Dodano 2 krople fenoloftaleiny (wskaźnik dobrany z krzywej).', 'fenoloft', 'Dodaj 2 krople fenoloftaleiny – jej zakres pH 8,2–10 obejmuje punkt końcowy.', 'Skok krzywej wypada powyżej pH 7, więc pasuje fenoloftaleina, a nie oranż metylowy.', 'dodaję 2 krople fenoloftaleiny', 'kolba', 'pipetowanie', ['kolba20'], True),
  K('uzupelnij', 'Biuretę ponownie napełniono NaOH i ustawiono na zero.', 'ponown|znów|znowu|jeszcze raz|uzupełn|dopełn;biuret', 'Uzupełnij biuretę NaOH i ustaw na zero przed miareczkowaniem wobec wskaźnika.', 'Każde miareczkowanie zaczynasz od zera, żeby odczyt był objętością zużytą.', 'ponownie napełniam biuretę do zera', 'statyw', 'przelewanie', ['potencjo'], True, stan={'biuretaPoziom': 1}),
  W('miareczkuj', 'miareczkuję do różowej barwy', wymaga=['fenol', 'uzupelnij'], opis='Miareczkowanie NaOH, stale mieszając, do pierwszej trwałej barwy różowej.', podpowiedz='Miareczkuj NaOH do pierwszej trwałej różowej barwy.', dlaczego='Kryterium: miareczkował stale mieszając do pierwszej zmiany barwy na różową.', wykl='zestaw|powtórz|drug|trzec|kolejn|jeszcze|ponown|porcj|potencjometr', stan={'kolba': 'rozowy', 'biuretaPoziom': 0.45, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety'),
  W('powtorz', 'powtarzam oznaczenie drugi raz', opis='Wykonano drugie miareczkowanie wobec wskaźnika.', podpowiedz='Powtórz oznaczenie – co najmniej dwa razy.', stan={'kolby': 2}),
  K('odlacz', 'Pehametr odłączony od zasilania.', '=odłącz|=wyłącz;pehametr|ph-metr|ph metr|zasilan', 'Odłącz pehametr od zasilania.', 'Procedura 4 – element uporządkowanego zestawu do pomiaru pH.', 'odłączam pehametr od zasilania', 'zlewka', 'przycisk', ['powtorz']),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY + [{'slowa': ['oranż'], 'komunikat': 'Oranż metylowy zmienia barwę w pH 3,1–4,4, a skok krzywej jest powyżej pH 7 – właściwym wskaźnikiem jest fenoloftaleina.'}],
 'scena': {'titrant': ['NaOH', '0,250 mol/dm³'], 'wskaznik': ['fenoloftaleina', '1%'], 'odczytBiureta': 'v1', 'kartaPo': 'potencjo', 'phmetr': True},
 'karta': {
  'tytul': 'Karta wyników – kwas octowy w occie',
  'losuj': [{'id': 'zaw', 'od': 9.5, 'do': 10.5}, {'id': 'vpk', 'wzor': 'zaw*100/(0.25*60.05*5)', 'krok': 0.1, 'miejsca': 1}] + [{'id': f'v{i}', 'wzor': 'vpk', 'szum': 0.05, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [{'typ': 'krzywa', 'id': 'vpk', 'etykieta': 'Wyniki pomiarów pH podczas miareczkowania potencjometrycznego'}, info('Etykieta octu', 'Kwas octowy: 10%'), biur('v1', 'Biureta – wobec wskaźnika 1'), biur('v2', 'Biureta – wobec wskaźnika 2')],
  'sekcje': [
   {'tytul': 'Tabela 1. Miareczkowanie potencjometryczne', 'opis': 'Punkt końcowy wyznacz graficznie – leży w połowie skoku krzywej.', 'pola': [pole('vpk', 'Objętość NaOH w punkcie końcowym V PK =', 'cm³', 'kr'), pole('phpk', 'pH w punkcie końcowym:', szer='kr'), pole('xpot', 'Zawartość kwasu octowego X =', '%', 'kr')]},
   {'tytul': 'Tabela 2. Miareczkowanie wobec wskaźnika', 'pola': [pole('wsk', 'Zastosowany wskaźnik:', szer='dl'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('vsr', 'Średnia V NaOH =', 'cm³', 'kr'), pole('xwsk', 'Zawartość kwasu octowego X =', '%', 'kr')]},
   {'tytul': 'Tabela 3. Ocena badanego octu', 'pola': [pole('dekl', 'Zawartość deklarowana przez producenta:', '%', 'kr'), pole('wniosek', 'Wnioski:', szer='max')]}],
  'brudnopis': ['NaOH 0,250 mol/dm³, M kwasu octowego = 60,05 g/mol, reakcja 1 : 1.', '~1000 cm³ NaOH — 0,250 mol | V cm³ — n mol (tyle kwasu jest w 20 cm³ roztworu)', '~20 cm³ — n mol | 100 cm³ — 5 · n mol (to kwas z 10 cm³ octu)', '~1 mol kwasu — 60,05 g | 5n mol — a g', '~10 g octu (10 cm³, gęstość 1 g/cm³) — 100% | a g — X%'],
  'kryteria': [
   kr('Wartość V PK w punkcie końcowym miareczkowania', 'Punkt końcowy leży w połowie pionowego skoku krzywej; odczytaj objętość z osi poziomej (±0,5 cm³).', liczba('vpk', 'vpk', 0.5)),
   kr('Wartość pH w punkcie końcowym', 'Dla słabego kwasu i mocnej zasady punkt końcowy wypada w pH ok. 8–9.', liczba('phpk', '8.6', 1.0)),
   kr('Obliczona zawartość kwasu octowego (metoda potencjometryczna)', 'X = V PK · 0,250 · 60,05 · 5 / 100.', liczba('xpot', '$vpk*0.25*60.05*5/100', 0.6), pokaz=('$vpk*0.25*60.05*5/100', 0, '%')),
   kr('Wskaźnik zastosowany w miareczkowaniu – fenoloftaleina', 'Zakres zmiany barwy fenoloftaleiny (8,2–10) obejmuje punkt końcowy.', tekst('wsk', 'fenoloft')),
   kr('Co najmniej dwa wyniki V₁ i V₂ zgodne z odczytem', 'Odczytaj na dolnym menisku, ±0,05 cm³.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Średnia z wyników nieróżniących się o więcej niż 0,2 cm³', 'Średnia arytmetyczna V₁ i V₂.', {'typ': 'rozrzut', 'pola': ['v1', 'v2'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2)', 0.06), pokaz=('sr($v1,$v2)', 1, ' cm³')),
   kr('Obliczona zawartość kwasu octowego (wobec wskaźnika)', 'X = V · 0,250 · 60,05 · 5 / 100.', liczba('xwsk', '$vsr*0.25*60.05*5/100', 0.6), pokaz=('$vsr*0.25*60.05*5/100', 0, '%')),
   kr('Wyniki zawartości kwasu octowego z dokładnością do całości', 'Zaokrąglij procenty do całości.', miejsca('xpot', 0), miejsca('xwsk', 0)),
   kr('Zawartość deklarowana przez producenta: 10%', 'Przepisz z etykiety.', liczba('dekl', '10', 0.01)),
   kr('Wnioski – ocena badanego octu', 'Napisz, czy wyniki obu metod są zgodne z deklaracją producenta.', tekst('wniosek', 'zgod', 'potwierdz', 'mniejsz', 'wieksz', 'rown', 'odpowiada', 'niezgod')),
  ]},
}
zapisz('07-ocet.json', P)

# ───────────────────────── 8. Fosfor w nawozie
P = {
 'id': '08-fosfor', 'tytul': 'Fosfor w nawozie mineralnym', 'zrodlo': 'CHM.04 – czerwiec 2024', 'metoda': 'Alkacymetria dwustopniowa (oranż metylowy, potem fenoloftaleina)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Przygotuj próbkę do badań, zbadaj odczyn roztworu próbki i wykonaj oznaczenie zawartości fosforu w nawozie mineralnym metodą miareczkowania alkacymetrycznego.\nMieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niezużyte odczynniki, próbkę nawozu i wodę destylowaną pozostaw na stanowisku.'},
  {'tytul': 'Procedura', 'tresc': 'I. Przygotowanie próbki\nPróbkę nawozu utrzeć w moździerzu. Odważyć około 5 g i przenieść ilościowo do zlewki 400–500 cm³. Dodać 200 cm³ wody, przykryć szkiełkiem zegarkowym i mieszać około 20 minut na mieszadle magnetycznym. Przenieść do kolby miarowej 250 cm³, uzupełnić wodą do kreski, wymieszać, a po opadnięciu osadu przesączyć do suchej zlewki.\nII. Badanie odczynu\nDo małej zlewki odmierzyć 20 cm³ roztworu. Zanurzyć papierek wskaźnikowy, porównać barwę ze skalą pH.\nIII. Oznaczenie fosforu\nDo zlewki 400–500 cm³ odmierzyć 50 cm³ roztworu, dodać 150 cm³ wody i 4 krople oranżu metylowego. Miareczkować na mieszadle roztworem NaOH 0,1 mol/dm³ do barwy żółtej (30 s). Zapisać V₁.\nDo tej samej mieszaniny dodać 50 cm³ CaCl₂ 30% i 3 krople fenoloftaleiny. Miareczkować NaOH 0,5 mol/dm³ do barwy malinowej (30 s). Zapisać V₂.\nIV. Obliczenia\nX₁ = (V₁ · 0,007098 · 5 / m) · 100%\nX₂ = (V₂ · 0,017745 · 5 / m) · 100%\n- X₁ – wolny kwas fosforowy(V) jako P₂O₅\n- X₂ – łącznie kwas fosforowy(V) i diwodorofosforan(V) wapnia jako P₂O₅\n- 5 – współmierność kolby i pipety\n- m – masa odważki nawozu [g]\nWyniki do pierwszego miejsca po przecinku.'}],
 'kroki': [
  K('mozdzierz', 'Próbka nawozu utarta w moździerzu.', 'utrzyj|ucier|rozetrz|rozcier|rozdrobn|utrze;nawóz|nawoz|próbk|moździerz', 'Utrzyj próbkę nawozu w moździerzu.', 'Kryterium przebiegu 1: rozdrobnił próbkę nawozu w moździerzu.', 'ucieram nawóz w moździerzu', 'stol', 'siegnij'),
  WAGA_ON(),
  K('odwaz', 'Odważono ok. 5 g rozdrobnionego nawozu (dokładność 0,001 g).', 'odważ|naważ|zważ|ważę;nawóz|nawoz|5 g|próbk', 'Odważ około 5 g rozdrobnionego nawozu z dokładnością do 0,001 g.', 'Masa odważki m wchodzi do obu wzorów.', 'odważam 5 g nawozu', 'waga', 'siegnij', ['mozdzierz', 'waga'], True),
  K('woda200', 'Odważkę przeniesiono do zlewki i dodano 200 cm³ wody destylowanej.', 'przenoś|przenieś|przesyp|' + DODAJ + ';200|zlewk', 'Przenieś odważkę ilościowo do zlewki i dodaj 200 cm³ wody.', 'Kryterium: przeniósł odważkę nawozu do zlewki i dodał wodę destylowaną.', 'przenoszę odważkę do zlewki i dodaję 200 cm3 wody', 'zlewka', 'przelewanie', ['odwaz'], True, wykl='150|oranż|papier', stan={'zlewka': 'roztwor'}),
  K('mieszaj20', 'Zlewkę przykryto szkiełkiem zegarkowym i mieszano ok. 20 minut na mieszadle magnetycznym.', 'przykry|szkiełk|20 min|mieszadł', 'Przykryj zlewkę szkiełkiem zegarkowym i mieszaj 20 minut na mieszadle magnetycznym.', 'Kryterium: przykrył zlewkę szkiełkiem i mieszał około 20 minut.', 'przykrywam zlewkę szkiełkiem zegarkowym i mieszam 20 minut na mieszadle', 'zlewka', 'siegnij', ['woda200'], wykl='miareczk'),
  K('miarowa', 'Zawartość zlewki przeniesiono do kolby miarowej 250 cm³, uzupełniono do kreski i wymieszano.', 'miarow|kresk', 'Przenieś zawartość do kolby miarowej 250 cm³, uzupełnij wodą do kreski i wymieszaj.', 'Dwa kryteria: przeniósł do kolby miarowej; uzupełnił do kreski i wymieszał.', 'przenoszę do kolby miarowej 250 cm3 i uzupełniam do kreski', 'stol', 'przelewanie', ['mieszaj20']),
  K('sacz', 'Roztwór przesączono do suchej zlewki.', 'sącz|przesącz|filtr', 'Po opadnięciu osadu przesącz roztwór do suchej zlewki.', 'Kryterium: przesączył roztwór do zlewki.', 'przesączam roztwór do suchej zlewki', 'zlewka', 'przelewanie', ['miarowa']),
  K('papierek', 'Odmierzono 20 cm³ roztworu, zanurzono papierek wskaźnikowy i porównano ze skalą pH.', 'papier|uniwersaln|odczyn', 'Odmierz 20 cm³ roztworu do małej zlewki i zbadaj odczyn papierkiem wskaźnikowym.', 'Zapisujesz barwę papierka, przybliżone pH i odczyn – muszą być ze sobą spójne.', 'badam odczyn papierkiem wskaźnikowym', 'zlewka', 'odczyt', ['sacz'], stan={'papierek': 'czerwony'}),
  K('porcja', 'Do zlewki odmierzono 50 cm³ roztworu, dodano 150 cm³ wody i 4 krople oranżu metylowego.', 'oranż|150', 'Odmierz 50 cm³ roztworu do zlewki, dodaj 150 cm³ wody i 4 krople oranżu metylowego.', 'Kryteria: odmierzył roztwór; dodał wodę i wskaźnik – oranż metylowy.', 'odmierzam 50 cm3 roztworu, dodaję 150 cm3 wody i 4 krople oranżu metylowego', 'kolba', 'pipetowanie', ['sacz'], True, stan={'kolba': 'czerwony'}),
  *zestaw('NaOH 0,1 mol/dm³', zglos=False, biureta='biureta 25 cm³'),
  W('miareczkuj', 'miareczkuję do żółtej barwy', wymaga=['zero', 'lejek', 'pecherz', 'porcja'], opis='Miareczkowanie NaOH 0,1 mol/dm³ na mieszadle do barwy żółtej (V₁).', podpowiedz='Miareczkuj NaOH 0,1 mol/dm³ do barwy żółtej utrzymującej się 30 sekund.', dlaczego='Pierwszy punkt końcowy: zobojętnienie wolnego kwasu fosforowego(V) do H₂PO₄⁻.', wykl='zestaw|powtórz|drug|trzec|kolejn|jeszcze|ponown|malin|0.5', stan={'kolba': 'zolty', 'biuretaPoziom': 0.85, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość V1 z biurety', opis='Odczytano i zapisano objętość V₁.'),
  K('cacl2', 'Do mieszaniny dodano 50 cm³ CaCl₂ 30% i 3 krople fenoloftaleiny.', 'cacl2|chlorek|wapni|fenoloft', 'Dodaj 50 cm³ roztworu CaCl₂ 30% i 3 krople fenoloftaleiny.', 'Kryterium: dodał do mieszaniny po pierwszym miareczkowaniu CaCl₂ i fenoloftaleinę.', 'dodaję 50 cm3 chlorku wapnia i 3 krople fenoloftaleiny', 'statyw', 'siegnij', ['odczyt'], True),
  K('oproznij', 'Biuretę opróżniono po pierwszym miareczkowaniu.', 'opróżn|wylew|wylej|spuść|spuszcz|zlew;biuret|titrant', 'Opróżnij biuretę z NaOH 0,1 mol/dm³.', 'Osobne kryterium: opróżnił biuretę po pierwszym miareczkowaniu. Bez tego V₂ nie jest zaliczane.', 'opróżniam biuretę po pierwszym miareczkowaniu', 'statyw', 'kranik', ['odczyt'], stan={'biuretaPoziom': 0}),
  K('napelnij2', 'Biuretę napełniono NaOH 0,5 mol/dm³ i ustawiono na zero.', 'napełn|nalew|nalej|wlew|wlej;0.5|drug|mocniejsz|nowym', 'Napełnij biuretę roztworem NaOH 0,5 mol/dm³.', 'Osobne kryterium: napełnił biuretę titrantem NaOH 0,5 mol/dm³.', 'napełniam biuretę roztworem NaOH 0,5 mol/dm3', 'statyw', 'przelewanie', ['oproznij'], True, stan={'biuretaPoziom': 1}),
  K('miareczkuj2', 'Miareczkowanie NaOH 0,5 mol/dm³ do barwy malinowej (V₂).', 'miareczk;malin|drug|ponown|0.5|różow', 'Miareczkuj NaOH 0,5 mol/dm³ do barwy malinowej utrzymującej się 30 sekund.', 'Drugi punkt końcowy – suma kwasu fosforowego(V) i diwodorofosforanu(V) wapnia.', 'miareczkuję drugi raz do malinowej barwy', 'statyw', 'miareczkowanie', ['napelnij2', 'cacl2'], True, stan={'kolba': 'malinowy', 'biuretaPoziom': 0.15}),
  K('odczyt2', 'Odczytano i zapisano objętość V₂.', 'odczyt|zapis|notuj;v2|drug|objętoś|biuret', 'Odczytaj z biurety objętość V₂.', 'V₂ wchodzi do wzoru na łączną zawartość fosforu.', 'odczytuję objętość V2 z biurety', 'statyw', 'odczyt', ['miareczkuj2'], wykl='v1'),
  *porzadki(['odczyt2', 'papierek']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['NaOH', '0,1 mol/dm³'], 'wskaznik': ['oranż', 'metylowy'], 'masaWagi': 'm', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – fosfor w nawozie',
  'losuj': [{'id': 'z1', 'od': 1.6, 'do': 3.0}, {'id': 'z2', 'od': 38, 'do': 46}, {'id': 'm', 'od': 4.95, 'do': 5.1, 'miejsca': 3}, {'id': 'ph', 'wybierz': [2, 3]},
            {'id': 'v1', 'wzor': 'z1*m/(0.007098*5*100)', 'krok': 0.05, 'miejsca': 2}, {'id': 'v2', 'wzor': 'z2*m/(0.017745*5*100)', 'krok': 0.05, 'miejsca': 2}],
  'odczyty': [waga('m', 'Waga – odważka nawozu', 3), {'typ': 'papierek', 'id': 'ph', 'etykieta': 'Papierek wskaźnikowy i skala barw'}, biur('v1', 'Biureta – V₁ (NaOH 0,1 mol/dm³)'), biur('v2', 'Biureta – V₂ (NaOH 0,5 mol/dm³)')],
  'sekcje': [
   {'tytul': 'Tabela 2. Dokumentacja z badań', 'pola': [pole('m', 'Masa odważki nawozu m =', 'g'), pole('barwa', 'Barwa papierka wskaźnikowego:', szer='dl'), pole('ph', 'Przybliżona wartość pH:', szer='kr'), pole('odczyn', 'Odczyn (kwasowy, obojętny, zasadowy):', szer='dl'), pole('v1', 'V₁ (NaOH 0,1 mol/dm³, wobec oranżu) =', 'cm³', 'kr'), pole('v2', 'V₂ (NaOH 0,5 mol/dm³, wobec fenoloftaleiny) =', 'cm³', 'kr')]},
   {'tytul': 'Tabela 3. Obliczenia zawartości fosforu', 'pola': [pole('x1', 'Wolny kwas fosforowy(V) jako P₂O₅: X₁ =', '%', 'kr'), pole('x2', 'Łącznie kwas fosforowy(V) i Ca(H₂PO₄)₂ jako P₂O₅: X₂ =', '%', 'kr')]}],
  'brudnopis': ['1 cm³ NaOH 0,1 mol/dm³ odpowiada 0,007098 g P₂O₅; 1 cm³ NaOH 0,5 mol/dm³ odpowiada 0,017745 g P₂O₅.', '~1 cm³ NaOH — 0,007098 g P₂O₅ | V₁ cm³ — a g (w 50 cm³ roztworu)', '~50 cm³ — a g | 250 cm³ — 5 · a g (w całej odważce)', '~m odważki [g] — 100% | 5a [g] — X₁%', 'Dla X₂ tak samo, z V₂ i 0,017745.'],
  'kryteria': [
   kr('Masa odważki nawozu – około 5 g, zgodna z odczytem', 'Przepisz masę z wagi.', liczba('m', 'm', 0.0005)),
   kr('Masa odważki z dokładnością do 0,001 g', 'Trzy miejsca po przecinku.', miejsca('m', 3)),
   kr('Zapisana barwa papierka wskaźnikowego', 'W odczynie kwasowym papierek uniwersalny jest czerwony / pomarańczowy.', tekst('barwa', 'czerw', 'pomar', 'roz')),
   kr('Przybliżona wartość pH spójna z barwą papierka', 'Porównaj papierek ze skalą barw.', liczba('ph', 'ph', 1)),
   kr('Odczyn spójny z wartością pH', 'pH poniżej 7 oznacza odczyn kwasowy.', tekst('odczyn', 'kwas')),
   kr('Objętość V₁ zgodna z odczytem', 'Odczytaj na dolnym menisku, ±0,05 cm³.', liczba('v1', 'v1', 0.05)),
   kr('Objętość V₂ zgodna z odczytem', 'Odczytaj na dolnym menisku, ±0,05 cm³.', liczba('v2', 'v2', 0.05)),
   kr('Obliczenie X₁ z wartości zgodnych z wynikami analizy', 'X₁ = V₁ · 0,007098 · 5 / m · 100%.', liczba('x1', '$v1*0.007098*5/$m*100', 0.06), pokaz=('$v1*0.007098*5/$m*100', 1, '%')),
   kr('Obliczenie X₂ z wartości zgodnych z wynikami analizy', 'X₂ = V₂ · 0,017745 · 5 / m · 100%.', liczba('x2', '$v2*0.017745*5/$m*100', 0.06), pokaz=('$v2*0.017745*5/$m*100', 1, '%')),
   kr('Wyniki w procentach, do pierwszego miejsca po przecinku', 'Jedno miejsce po przecinku.', miejsca('x1', 1), miejsca('x2', 1)),
  ]},
}
zapisz('08-fosfor.json', P)
print('ok 7-8')

# ═════════════════════════ Poziomy przewidywane – metody z podstawy programowej, których nie było w arkuszach.
# Procedury typowe (nie z arkuszy CKE); liczby przykładowe.
UWAGA = 'To poziom przewidywany: takiego zadania nie było jeszcze w arkuszach CHM.04, ale metoda jest w podstawie programowej 2019, a przyrząd jest na liście wyposażenia stanowiska CKE. Procedura jest typowa, a nie przepisana z arkusza.'

def aparat_porzadki(po):
    return [W('odpady', 'przelewam roztwory do pojemnika na odpady ciekłe', wymaga=po), W('myj', 'myję szkło laboratoryjne'), W('stol', 'wycieram stół', wymaga=['myj'])]

# ───────────────────────── 9. Refraktometria
# Refraktometr Abbego: odczyt współczynnika załamania nD (4 miejsca po przecinku), np. woda 1,3330.
# Zawartość cukrów (jako sacharoza) z proporcji między wodą (0%) a wzorcem 10%.
P = {
 'id': '09-refraktometria', 'tytul': 'Cukier w soku – refraktometr Abbego', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Refraktometria (refraktometr Abbego, współczynnik załamania nD)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonej procedury, oznacz zawartość cukrów (w przeliczeniu na sacharozę) w soku owocowym metodą refraktometryczną z użyciem refraktometru Abbego.\nSprawdź wskazanie refraktometru na wodzie destylowanej (nD = 1,3330). Sporządź roztwór wzorcowy sacharozy 10% (m/m) i zmierz jego współczynnik załamania.\nWykonaj trzy pomiary współczynnika załamania soku, każdy z nową porcją próbki. Oblicz średnią, uwzględnij poprawkę temperaturową i oblicz zawartość cukrów. Oceń, czy sok spełnia wymaganie producenta: co najmniej 11,2% cukrów.\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy umyj i osusz pryzmaty oraz uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg sprawdzenia przyrządu i pomiarów (przygotowanie pryzmatów, nanoszenie próbki, ustawienie granicy pól, odczyt nD),\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.'},
  {'tytul': 'Procedura', 'tresc': '1. Sprawdzenie refraktometru\nOtworzyć pryzmaty, przemyć je wodą destylowaną i osuszyć miękką bibułą. Nanieść 2–3 krople wody destylowanej na dolny pryzmat, zamknąć pryzmaty. Patrząc w okular, ustawić pokrętłem granicę pola jasnego i ciemnego na przecięciu nici, kompensatorem usunąć barwne zabarwienie granicy. Odczytać nD – dla wody w 20 °C: 1,3330.\n2. Roztwór wzorcowy\nOdważyć 10,00 g sacharozy, rozpuścić w wodzie w zlewce i uzupełnić wodą do masy 100,00 g. Zmierzyć nD roztworu wzorcowego (ok. 1,3478 w 20 °C).\n3. Pomiar próbki\nPryzmaty osuszyć. Nanieść bagietką 2–3 krople soku (nie dotykać pryzmatu szkłem), zamknąć pryzmaty. Ustawić ostrą granicę pól na przecięciu nici, usunąć zabarwienie kompensatorem. Odczytać nD z dokładnością do 0,0001 i temperaturę z termometru przy pryzmatach. Pomiar wykonać trzy razy, każdorazowo nanosząc nową porcję soku.\n4. Zakończenie\nPryzmaty umyć wodą destylowaną i osuszyć miękką bibułą.\nObliczenia\nŚrednia arytmetyczna trzech odczytów nieróżniących się o więcej niż 0,0003, z dokładnością do 0,0001.\nPoprawka temperaturowa: +0,0002 na każdy 1 °C powyżej 20 °C (poniżej 20 °C – odjąć): nD20 = nD(t) + 0,0002 · (t − 20).\nZawartość cukrów z proporcji (zależność liniowa):\nX = 10% · (nD20 soku − nD wody) / (nD wzorca − nD wody)\nWynik z dokładnością do 0,1%.'}],
 'kroki': [
  K('pryzmat1', 'Pryzmaty refraktometru otwarte, przemyte wodą destylowaną i osuszone miękką bibułą.', 'przemy|umyj|myję|opłucz|osusz|wytrz|czyszcz|czyść|otwórz|otwier;pryzmat|refraktometr', 'Otwórz pryzmaty, przemyj je wodą destylowaną i osusz miękką bibułą.', 'Resztki poprzedniej próbki zmieniają współczynnik załamania.', 'przemywam pryzmaty wodą destylowaną i osuszam bibułą', 'przyrzad', 'mycie', wykl='koniec|zakończ|po pomiar|na koniec'),
  K('zero', 'Na pryzmat naniesiono wodę destylowaną; odczyt nD = 1,3330 – przyrząd wskazuje poprawnie.', 'sprawdz|kalibr|zeruj|wzorc|nanoś|nanieś|naniesi|zmierz|mierz|odczyt;wod', 'Nanieś 2–3 krople wody destylowanej, zamknij pryzmaty i sprawdź, czy przyrząd wskazuje nD = 1,3330.', 'Bez sprawdzenia na wodzie nie wiesz, czy przyrząd nie ma błędu systematycznego.', 'nanoszę wodę destylowaną i sprawdzam wskazanie refraktometru', 'przyrzad', 'pipetowanie', ['pryzmat1'], wykl='sok|sacharoz|cukr|pryzmat wod'),
  WAGA_ON(),
  K('wzorzec', 'Sporządzono roztwór wzorcowy: 10,00 g sacharozy uzupełnione wodą do 100,00 g.', 'odważ|sporządz|przygotow|rozpuść|rozpuszcz|zważ;sacharoz|cukr|wzorc', 'Odważ 10,00 g sacharozy, rozpuść w wodzie i uzupełnij wodą do masy 100,00 g.', '10 g cukru w 100 g roztworu to dokładnie 10% (m/m).', 'odważam 10 g sacharozy i sporządzam roztwór wzorcowy', 'waga', 'wazenie', ['waga'], True, wykl='pomiar|mierz|nanoś|nanieś|pryzmat|refraktometr', stan={'zlewka': 'roztwor'}),
  K('pomiar_wz', 'Zmierzono nD roztworu wzorcowego.', 'mierz|zmierz|pomiar|nanoś|nanieś|odczyt|sprawdz;wzorc|sacharoz|cukr', 'Nanieś roztwór wzorcowy na pryzmat, ustaw granicę pól i odczytaj nD.', 'nD wzorca to drugi punkt proporcji – razem z wodą wyznacza zależność nD od stężenia.', 'mierzę współczynnik załamania roztworu wzorcowego', 'przyrzad', 'pipetowanie', ['wzorzec', 'zero'], wykl='odważ|sporządz|rozpuść'),
  K('sok', 'Na osuszony pryzmat naniesiono bagietką 2–3 krople soku i zamknięto pryzmaty.', 'nanoś|nanieś|naniesi|nakład|nakrapl|kropl|umieść;sok|próbk', 'Osusz pryzmat i nanieś bagietką 2–3 krople soku; zamknij pryzmaty.', 'Szklaną pipetą łatwo zarysować pryzmat – próbkę nanosi się bagietką, nie dotykając szkła.', 'nanoszę bagietką 3 krople soku na pryzmat', 'przyrzad', 'pipetowanie', ['pomiar_wz'], True),
  K('granica', 'W okularze ustawiono ostrą granicę pola jasnego i ciemnego na przecięciu nici, kompensatorem usunięto zabarwienie.', 'granic|ostroś|ostr|nici|krzyż|kompensat|pokrętł|pole|pola|okular', 'Patrząc w okular, ustaw pokrętłem granicę jasnego i ciemnego pola na przecięciu nici; zabarwienie usuń kompensatorem.', 'Rozmyta lub kolorowa granica daje błędny odczyt nD.', 'ustawiam ostrą granicę pól na przecięciu nici', 'przyrzad', 'pokretlo', ['sok'], wykl='odczyt'),
  K('odczyt', 'Odczytano nD soku ze skali w okularze oraz temperaturę.', 'odczyt|zapis|notuj|sprawdz|patrz|mierz|zmierz;nd|współczyn|załaman|skal|wynik|temperatur|wskazan|refrakc|okular', 'Spójrz w okular i odczytaj nD ze skali (4 miejsca po przecinku) oraz temperaturę z termometru.', 'Współczynnik załamania zależy od temperatury – bez niej nie zrobisz poprawki.', 'odczytuję współczynnik załamania nD i temperaturę', 'przyrzad', 'okular', ['granica'], wykl='wod|wzorc'),
  W('powtorz', 'powtarzam pomiar jeszcze dwa razy z nową porcją soku', wymaga=['odczyt'], sprzet='przyrzad', animacja='okular', opis='Wykonano kolejne pomiary – razem trzy, każdy z nową porcją soku.', podpowiedz='Powtórz pomiar jeszcze dwa razy, nanosząc nową porcję soku.', dlaczego='Wynik to średnia z trzech zgodnych odczytów.', stan={}),
  K('pryzmat2', 'Po pomiarach pryzmaty umyto wodą destylowaną i osuszono miękką bibułą.', 'przemy|umyj|myję|opłucz|osusz|wytrz|czyszcz|czyść;pryzmat|refraktometr', 'Po zakończeniu pomiarów umyj pryzmaty wodą destylowaną i osusz.', 'Zaschnięty sok niszczy pryzmat i fałszuje kolejne pomiary.', 'po pomiarach myję i osuszam pryzmaty', 'przyrzad', 'mycie', ['powtorz']),
  *aparat_porzadki(['pryzmat2']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['sok', 'próbka'], 'wskaznik': ['sacharoza', 'wzorzec 10%'], 'kartaPo': 'odczyt', 'przyrzad': 'refraktometr', 'okular': 'n1', 'masaWagi': 'mw'},
 'karta': {
  'tytul': 'Karta wyników – refraktometria',
  'losuj': [{'id': 'x', 'od': 10.4, 'do': 12.4}, {'id': 't', 'wybierz': [20, 21, 22, 23]}, {'id': 'mw', 'od': 9.98, 'do': 10.02, 'miejsca': 2},
            {'id': 'nw', 'wybierz': [1.3330]}, {'id': 'nwz', 'wzor': '1.3330+0.00148*10', 'szum': 0.00008, 'miejsca': 4}] +
           [{'id': f'n{i}', 'wzor': '1.3330+0.00148*x-0.0002*(t-20)', 'szum': 0.00008, 'miejsca': 4} for i in (1, 2, 3)],
  'odczyty': [{'typ': 'refraktometr', 'id': 'nw', 'etykieta': 'Okular – woda destylowana'}, {'typ': 'refraktometr', 'id': 'nwz', 'etykieta': 'Okular – wzorzec 10%'}] +
             [{'typ': 'refraktometr', 'id': f'n{i}', 'etykieta': f'Okular – sok, pomiar {i}'} for i in (1, 2, 3)] +
             [wysw('t', 'Termometr przy pryzmatach', 0, '°C'), info('Wymaganie producenta', 'co najmniej 11,2% cukrów')],
  'sekcje': [
   {'tytul': 'Sprawdzenie przyrządu i wzorzec', 'pola': [pole('nw', 'nD wody destylowanej =', None, 'kr'), pole('nwz', 'nD wzorca sacharozy 10% =', None, 'kr')]},
   {'tytul': 'Pomiary soku', 'opis': 'nD z dokładnością do 0,0001 (cztery miejsca po przecinku).', 'tabela': {'wiersze': 3, 'kolumny': [{'naglowek': 'nD soku', 'pole': 'n{i}'}]},
    'pola': [pole('t', 'Temperatura pomiaru:', '°C', 'kr'), pole('nsr', 'nD średnie =', None, 'kr'), pole('popr', 'Poprawka temperaturowa =', None, 'kr'), pole('n20', 'nD20 soku (po poprawce) =', None, 'kr')]},
   {'tytul': 'Obliczenia i ocena', 'pola': [pole('xc', 'Zawartość cukrów w soku X =', '%', 'kr'), pole('wniosek', 'Sok (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'brudnopis': ['Woda (0% cukru) ma nD = 1,3330, wzorzec (10%) – odczytane nD wzorca. Między nimi zależność jest liniowa.',
                '~(nD wzorca − 1,3330) — 10% | (nD20 soku − 1,3330) — X%',
                'Poprawka temperaturowa: +0,0002 na każdy stopień powyżej 20 °C.',
                '~1 °C — 0,0002 | (t − 20) °C — poprawka',
                'Przykład na innych liczbach: nD wzorca 1,3478, nD20 soku 1,3502 → X = 10% · 0,0172 / 0,0148 = 11,6%.'],
  'kryteria': [
   kr('Zapisane nD wody i wzorca zgodne z odczytem', 'Przepisz odczyty ze skali okularu (4 miejsca po przecinku).', liczba('nw', 'nw', 0.00006), liczba('nwz', 'nwz', 0.00006)),
   kr('Trzy odczyty nD soku zgodne ze wskazaniami przyrządu', 'Odczytaj skalę w okularze w miejscu czerwonej kreski – 4 miejsca po przecinku.', *[liczba(f'n{i}', f'n{i}', 0.00006) for i in (1, 2, 3)]),
   kr('Odczyty nD z dokładnością do 0,0001', 'Cztery miejsca po przecinku, np. 1,3502.', *[miejsca(f'n{i}', 4) for i in (1, 2, 3)], miejsca('nwz', 4)),
   kr('Zapisana temperatura pomiaru', 'Przepisz temperaturę z termometru.', liczba('t', 't', 0.1)),
   kr('Średnia z trzech odczytów nieróżniących się o więcej niż 0,0003', 'Średnia arytmetyczna trzech nD.', {'typ': 'rozrzut', 'pola': ['n1', 'n2', 'n3'], 'max': 0.0003}, liczba('nsr', 'sr($n1,$n2,$n3)', 0.00006), pokaz=('sr($n1,$n2,$n3)', 4, '')),
   kr('Poprawka temperaturowa', '0,0002 na każdy stopień powyżej 20 °C.', liczba('popr', '($t-20)*0.0002', 0.00002), pokaz=('($t-20)*0.0002', 4, '')),
   kr('nD20 soku po poprawce', 'nD średnie + poprawka.', liczba('n20', '$nsr+$popr', 0.00006), pokaz=('$nsr+$popr', 4, '')),
   kr('Zawartość cukrów obliczona z proporcji, z dokładnością do 0,1%', 'X = 10% · (nD20 − nD wody) / (nD wzorca − nD wody).', liczba('xc', '10*($n20-$nw)/($nwz-$nw)', 0.06), miejsca('xc', 1), pokaz=('10*($n20-$nw)/($nwz-$nw)', 1, '%')),
   kr('Wniosek spójny z wynikiem (wymaganie: co najmniej 11,2%)', 'Porównaj X z 11,2%.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '$xc-11.2+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
P['protokol'].append({'tytul': 'Skąd ten poziom', 'tresc': UWAGA})
zapisz('09-refraktometria.json', P)

# ───────────────────────── 10. Polarymetria
P = {
 'id': '10-polarymetria', 'tytul': 'Stężenie sacharozy – polarymetr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Polarymetria (rurka 2 dm)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonej procedury, oznacz stężenie sacharozy w syropie metodą polarymetryczną.\nPrzygotuj rozcieńczenie próbki syropu w kolbie miarowej. Wyzeruj polarymetr na wodzie destylowanej, a następnie wykonaj trzy odczyty kąta skręcenia płaszczyzny polaryzacji dla badanego roztworu.\nOblicz stężenie sacharozy w roztworze mierzonym i w syropie (uwzględnij rozcieńczenie). Porównaj wynik z deklaracją producenta: 60 g sacharozy w 100 cm³ syropu (dopuszczalna różnica ±2 g/100 cm³).\nWyniki, obliczenia i wniosek zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy umyj rurkę polarymetryczną, wyłącz lampę i uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg przygotowania próbki i pomiarów (rozcieńczenie, zerowanie, napełnienie rurki bez pęcherzyka, odczyt),\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.'},
  {'tytul': 'Procedura', 'tresc': '1. Przygotowanie próbki\nPobrać pipetą 25 cm³ syropu do kolby miarowej 100 cm³, uzupełnić wodą do kreski i wymieszać.\n2. Zerowanie polarymetru\nWłączyć lampę sodową i odczekać 5 minut. Rurkę polarymetryczną (2 dm) napełnić wodą destylowaną bez pęcherzyka powietrza, wytrzeć okienka, włożyć do przyrządu i ustawić zero – równe zaciemnienie obu pól.\n3. Pomiar\nRurkę przepłukać badanym roztworem, napełnić bez pęcherzyka powietrza, wytrzeć okienka. Obracać analizator do zrównania zaciemnienia pól i odczytać kąt z noniusza. Wykonać trzy odczyty.\n4. Zakończenie\nRurkę umyć wodą destylowaną.\nObliczenia\nc = (100 · α) / ([α] · l)\n- c – stężenie [g/100 cm³]\n- α – średni kąt skręcenia [°]\n- [α] – skręcalność właściwa sacharozy, +66,5\n- l – długość rurki [dm]\nStężenie w syropie = c · 4 (rozcieńczenie 25 → 100 cm³). Wyniki z dokładnością do 0,1.'}],
 'kroki': [
  K('rozciencz', 'Pipetą pobrano 25 cm³ syropu do kolby miarowej 100 cm³, uzupełniono do kreski i wymieszano.', PIPETA + '|rozcieńcz;syrop|25|miarow', 'Pobierz pipetą 25 cm³ syropu do kolby miarowej 100 cm³ i uzupełnij wodą do kreski.', 'Syrop jest zbyt stężony i lepki – mierzy się rozcieńczenie 1 : 4.', 'pipetuję 25 cm3 syropu do kolby miarowej i rozcieńczam do kreski', 'kolba', 'pipetowanie', [], True, stan={'kolba': 'slomkowy'}),
  K('lampa', 'Włączono lampę sodową polarymetru i odczekano 5 minut.', 'włącz|uruchom|zapal;lamp|polarymetr', 'Włącz lampę sodową i odczekaj 5 minut.', 'Lampa sodowa musi się nagrzać, żeby świeciła stabilnym światłem o długości fali 589 nm.', 'włączam lampę sodową polarymetru', 'przyrzad', 'przycisk', wykl='=wyłącz', stan={'lampa': True}),
  K('rurka_woda', 'Rurkę napełniono wodą destylowaną bez pęcherzyka powietrza i wytarto okienka.', 'napełn|nalew|wlew|wlej;rurk;wod', 'Napełnij rurkę polarymetryczną wodą destylowaną bez pęcherzyka powietrza i wytrzyj okienka.', 'Pęcherzyk powietrza na drodze światła uniemożliwia poprawny odczyt.', 'napełniam rurkę wodą destylowaną bez pęcherzyka powietrza', 'rurka', 'przelewanie', ['lampa'], stan={'rurka': True}),
  K('zero', 'Polarymetr wyzerowano na wodzie – równe zaciemnienie obu pól.', 'zeruj|wyzer|zero|ustaw;polarymetr|zero|pól|pola|wod', 'Włóż rurkę z wodą do polarymetru i ustaw zero – równe zaciemnienie obu pól.', 'Woda nie skręca płaszczyzny polaryzacji; to punkt odniesienia dla pomiaru.', 'zeruję polarymetr na wodzie destylowanej', 'przyrzad', 'pokretlo', ['rurka_woda'], wykl='napełn'),
  K('rurka_proba', 'Rurkę przepłukano badanym roztworem i napełniono bez pęcherzyka powietrza.', 'przepłuk|przepłucz|napełn|nalew|wlew|wlej;rurk;roztw|próbk|syrop|badan', 'Przepłucz rurkę badanym roztworem, napełnij ją bez pęcherzyka i wytrzyj okienka.', 'Resztki wody rozcieńczyłyby próbkę i zaniżyły kąt skręcenia.', 'przepłukuję i napełniam rurkę badanym roztworem', 'rurka', 'przelewanie', ['zero', 'rozciencz'], True),
  K('odczyt', 'Obrócono analizator do zrównania pól i odczytano kąt skręcenia z noniusza.', 'odczyt|zmierz|mierz|pomiar;kąt|skręc|nonius|analizator|polarymetr', 'Obracaj analizator do zrównania zaciemnienia pól i odczytaj kąt z noniusza.', 'Kąt skręcenia jest proporcjonalny do stężenia sacharozy i długości rurki.', 'odczytuję kąt skręcenia z noniusza', 'przyrzad', 'okular', ['rurka_proba']),
  W('powtorz', 'powtarzam odczyt jeszcze dwa razy', wymaga=['odczyt'], sprzet='przyrzad', animacja='okular', opis='Wykonano kolejne odczyty – razem trzy.', podpowiedz='Wykonaj jeszcze dwa odczyty kąta.', dlaczego='Wynik to średnia z trzech odczytów.', stan={}),
  K('rurka_myj', 'Rurkę polarymetryczną umyto wodą destylowaną, lampę wyłączono.', 'umyj|myję|wypłucz|opłucz|płucz;rurk', 'Umyj rurkę wodą destylowaną i wyłącz lampę.', 'Zaschnięty cukier zabrudzi okienka rurki.', 'myję rurkę polarymetryczną wodą destylowaną', 'zlew', 'mycie', ['powtorz'], wykl='przepłuk|napełn'),
  *aparat_porzadki(['rurka_myj']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['syrop', 'próbka'], 'wskaznik': ['sacharoza', '[α] = +66,5'], 'kartaPo': 'odczyt', 'przyrzad': 'polarymetr', 'okular': 'a1'},
 'karta': {
  'tytul': 'Karta wyników – polarymetria',
  'losuj': [{'id': 'c', 'od': 14.0, 'do': 16.6}] + [{'id': f'a{i}', 'wzor': 'c*66.5*2/100', 'szum': 0.06, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [{'typ': 'polarymetr', 'id': f'a{i}', 'etykieta': f'Okular polarymetru – odczyt {i}'} for i in (1, 2, 3)] + [ info('Dane', 'rurka l = 2 dm, [α] = +66,5'), info('Etykieta syropu', 'sacharoza: 60 g w 100 cm³')],
  'sekcje': [{'tytul': 'Dokumentacja z pomiarów', 'pola': [pole('a1', 'α₁ =', '°', 'kr'), pole('a2', 'α₂ =', '°', 'kr'), pole('a3', 'α₃ =', '°', 'kr'), pole('asr', 'α średnie =', '°', 'kr'), pole('c', 'Stężenie w roztworze mierzonym c =', 'g/100 cm³', 'kr'), pole('cs', 'Stężenie w syropie =', 'g/100 cm³', 'kr'), pole('wniosek', 'Wynik (zgodny / niezgodny) z etykietą (±2 g/100 cm³):', szer='dl')]}],
  'brudnopis': ['Roztwór 1 g/100 cm³ w rurce 1 dm skręca o 0,665°. W rurce 2 dm – dwa razy więcej.', '~1,33° — 1 g/100 cm³ (rurka 2 dm) | α° — c g/100 cm³', 'Rozcieńczenie 25 cm³ → 100 cm³, czyli 4 razy:', '~25 cm³ syropu — w 100 cm³ roztworu | stężenie syropu = 4 · c'],
  'kryteria': [
   kr('Trzy odczyty kąta zgodne ze wskazaniami', 'Stopnie odczytaj ze skali głównej przy zerze noniusza, setne: numer kreski noniusza, która pokrywa się z kreską skali × 0,05°.', *[liczba(f'a{i}', f'a{i}', 0.026) for i in (1, 2, 3)]),
   kr('Średni kąt skręcenia', 'Średnia arytmetyczna trzech odczytów.', liczba('asr', 'sr($a1,$a2,$a3)', 0.011), pokaz=('sr($a1,$a2,$a3)', 2, '°')),
   kr('Stężenie w roztworze mierzonym', 'c = 100 · α / (66,5 · 2).', liczba('c', '100*$asr/(66.5*2)', 0.06), pokaz=('100*$asr/(66.5*2)', 1, ' g/100 cm³')),
   kr('Stężenie w syropie z uwzględnieniem rozcieńczenia', 'Pomnóż przez 4 (25 cm³ → 100 cm³).', liczba('cs', '$c*4', 0.25), pokaz=('$c*4', 1, ' g/100 cm³')),
   kr('Wyniki stężeń z dokładnością do 0,1', 'Jedno miejsce po przecinku.', miejsca('c', 1), miejsca('cs', 1)),
   kr('Wniosek spójny z wynikiem (etykieta: 60 ± 2 g/100 cm³)', 'Porównaj stężenie w syropie z 60 g/100 cm³.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '2-abs($cs-60)+0.000001', 'tak': ['zgodny', 'zgodna'], 'nie': ['niezgodny', 'niezgodna', 'nie zgodny', 'nie jest']}),
  ]},
}
P['protokol'].append({'tytul': 'Skąd ten poziom', 'tresc': UWAGA})
zapisz('10-polarymetria.json', P)

# ───────────────────────── 11. Spektrofotometria UV-Vis
P = {
 'id': '11-spektrofotometria', 'tytul': 'Żelazo w wodzie – spektrofotometr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Spektrofotometria UV-Vis (krzywa wzorcowa, metoda rodankowa)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonej procedury, oznacz stężenie żelaza(III) w próbce wody metodą spektrofotometryczną z rodankiem potasu.\nPrzygotuj serię pięciu roztworów wzorcowych, próbkę i ślepą próbę. Wywołaj barwę, zmierz absorbancję przy 480 nm, wyznacz krzywą wzorcową (współczynnik a = A/c) i oblicz stężenie żelaza w próbce.\nOceń, czy woda spełnia normę dla wody do picia: najwyżej 0,2 mg Fe/dm³. Badana próbka była przed analizą zatężona 10-krotnie.\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy uporządkuj stanowisko, mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg przygotowania roztworów i pomiarów (wzorce, ślepa próba, obsługa kuwety, zerowanie),\n- dokumentacja pomiarów i obliczeń – karta wyników z krzywą wzorcową,\n- uporządkowane stanowisko pracy.'},
  {'tytul': 'Procedura', 'tresc': '1. Roztwory wzorcowe\nDo kolb miarowych 50 cm³ odmierzyć pipetą kolejno 1, 2, 3, 4 i 5 cm³ roztworu podstawowego żelaza(III) o stężeniu 50 mg/dm³. Do szóstej kolby – 25 cm³ badanej próbki. Siódma kolba to ślepa próba (bez żelaza).\n2. Wywołanie barwy\nDo każdej kolby dodać 2 cm³ HCl 2 mol/dm³ i 5 cm³ roztworu rodanku potasu 10%. Uzupełnić wodą do kreski i wymieszać. Powstaje czerwone zabarwienie.\n3. Pomiar\nWłączyć spektrofotometr, ustawić długość fali 480 nm. Kuwetę trzymać za matowe ścianki, przepłukać mierzonym roztworem, napełnić do ¾ i wytrzeć. Wyzerować przyrząd na ślepej próbie. Zmierzyć absorbancję wzorców od najmniejszego stężenia, na końcu próbki.\n4. Obliczenia\nStężenia wzorców w kolbach: 1, 2, 3, 4, 5 mg/dm³. Z krzywej wzorcowej A = a · c wyznaczyć współczynnik a (średnia z A/c) i obliczyć stężenie w kolbie z próbką: c = A / a. Próbkę rozcieńczono 2 razy (25 → 50 cm³). Wyniki stężeń z dokładnością do 0,01.'}],
 'kroki': [
  K('wzorce', 'Do kolb miarowych 50 cm³ odmierzono pipetą 1, 2, 3, 4 i 5 cm³ roztworu podstawowego żelaza.', PIPETA + ';wzorc|podstawow|żelaz|kolb|roztw|podan|ilości', 'Odmierz pipetą 1, 2, 3, 4 i 5 cm³ roztworu podstawowego żelaza do kolejnych kolb miarowych 50 cm³.', 'Wzorce o znanych stężeniach tworzą krzywą wzorcową.', 'odmierzam pipetą roztwór podstawowy żelaza do pięciu kolb miarowych', 'kolba', 'pipetowanie', [], True, wykl='próbk|szóst|siódm|ślep|badan|hcl|kwas|rodan|kscn'),
  K('probka', 'Do szóstej kolby odmierzono 25 cm³ badanej próbki; siódma kolba to ślepa próba.', PIPETA + '|przygotow|sporządz|szóst|siódm|ślep;próbk|25|ślep|szóst|siódm', 'Odmierz 25 cm³ badanej próbki do szóstej kolby; siódmą zostaw jako ślepą próbę.', 'Ślepa próba zawiera wszystkie odczynniki oprócz żelaza – na niej zeruje się przyrząd.', 'odmierzam pipetą 25 cm3 badanej próbki do szóstej kolby', 'kolba', 'pipetowanie', ['wzorce'], True, wykl='wzorc|podstawow'),
  K('barwa', 'Do każdej kolby dodano 2 cm³ HCl i 5 cm³ rodanku potasu – czerwone zabarwienie.', 'rodan|kscn|hcl|kwas', 'Dodaj do każdej kolby 2 cm³ HCl 2 mol/dm³ i 5 cm³ rodanku potasu 10%.', 'Żelazo(III) z rodankiem daje czerwony kompleks; środowisko kwasowe zapobiega hydrolizie.', 'dodaję do każdej kolby kwas solny i rodanek potasu', 'kolba', 'pipetowanie', ['probka'], True, stan={'kolba': 'czerwony'}),
  K('kreska', 'Kolby uzupełniono wodą do kreski i wymieszano.', 'uzupełn|dopełn|dolew|dolej;kresk|wod', 'Uzupełnij kolby wodą destylowaną do kreski i wymieszaj.', 'Objętość musi być dokładnie 50 cm³, bo od niej zależy stężenie wzorców.', 'uzupełniam kolby wodą do kreski i mieszam', 'kolba', 'przelewanie', ['barwa']),
  K('fala', 'Włączono spektrofotometr i ustawiono długość fali 480 nm.', 'włącz|ustaw|nastaw;spektrofot|fal|480', 'Włącz spektrofotometr i ustaw długość fali 480 nm.', 'Przy 480 nm kompleks rodankowy żelaza pochłania najsilniej – pomiar jest najczulszy.', 'włączam spektrofotometr i ustawiam długość fali 480 nm', 'przyrzad', 'przycisk', wykl='=wyłącz', stan={'spektro': True}),
  K('kuweta', 'Kuwetę (trzymaną za matowe ścianki) przepłukano, napełniono do ¾ i wytarto.', 'kuwet|matow', 'Przepłucz kuwetę mierzonym roztworem, napełnij do ¾ i wytrzyj; trzymaj za matowe ścianki.', 'Odciski palców i krople na przezroczystych ściankach zawyżają absorbancję.', 'przepłukuję kuwetę, napełniam do trzech czwartych i wycieram', 'rurka', 'przelewanie', ['barwa', 'fala'], True, wykl='ślep|zer', stan={'kuweta': True}),
  K('slepa', 'Przyrząd wyzerowano na ślepej próbie.', 'zeruj|wyzer|zero|kalibr', 'Wyzeruj spektrofotometr na ślepej próbie.', 'Dzięki temu absorbancja pochodzi tylko od kompleksu żelaza, a nie od odczynników.', 'zeruję spektrofotometr na ślepej próbie', 'przyrzad', 'siegnij', ['kuweta']),
  K('pomiar_wz', 'Zmierzono absorbancję wzorców – od najmniejszego stężenia.', 'mierz|zmierz|pomiar|odczyt;wzorc', 'Zmierz absorbancję wzorców, zaczynając od najmniejszego stężenia.', 'Kolejność od najmniejszego stężenia ogranicza błąd przenoszenia między pomiarami.', 'mierzę absorbancję wzorców od najmniejszego stężenia', 'przyrzad', 'siegnij', ['slepa'], wykl='próbk'),
  K('odczyt', 'Zmierzono absorbancję próbki.', 'mierz|zmierz|pomiar|odczyt;próbk', 'Na końcu zmierz absorbancję badanej próbki.', 'Absorbancję próbki porównujesz z krzywą wzorcową.', 'mierzę absorbancję próbki', 'przyrzad', 'siegnij', ['pomiar_wz'], wykl='wzorc'),
  *aparat_porzadki(['odczyt']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['Fe³⁺', '50 mg/dm³'], 'wskaznik': ['KSCN', '10%'], 'kartaPo': 'odczyt', 'przyrzad': 'spektrofotometr'},
 'karta': {
  'tytul': 'Karta wyników – spektrofotometria',
  'losuj': [{'id': 'a', 'od': 0.118, 'do': 0.132}, {'id': 'cx', 'od': 0.7, 'do': 1.3}] + [{'id': f'A{i}', 'wzor': f'a*{i}', 'szum': 0.003, 'miejsca': 3} for i in (1, 2, 3, 4, 5)] + [{'id': 'Ax', 'wzor': 'a*cx', 'szum': 0.002, 'miejsca': 3}],
  'odczyty': [wysw(f'A{i}', f'Wzorzec {i} mg/dm³', 3, 'A') for i in (1, 2, 3, 4, 5)] + [wysw('Ax', 'Próbka', 3, 'A')],
  'sekcje': [
   {'tytul': 'Krzywa wzorcowa', 'opis': 'Stężenia wzorców w kolbach: 1, 2, 3, 4, 5 mg/dm³.', 'tabela': {'wiersze': 5, 'kolumny': [{'naglowek': 'Absorbancja A', 'pole': 'A{i}'}, {'naglowek': 'A / c', 'pole': 'k{i}'}]}, 'pola': [pole('a', 'Współczynnik a (średnia z A/c) =', None, 'kr')]},
   {'tytul': 'Próbka', 'pola': [pole('Ax', 'Absorbancja próbki:', None, 'kr'), pole('ck', 'Stężenie Fe w kolbie c =', 'mg/dm³', 'kr'), pole('cp', 'Stężenie Fe w próbce (zatężonej) =', 'mg/dm³', 'kr'), pole('cw', 'Stężenie Fe w wodzie =', 'mg/dm³', 'kr'), pole('wniosek', 'Woda (spełnia / nie spełnia) normę 0,2 mg/dm³:', szer='dl')]}],
  'brudnopis': ['Prawo Lamberta-Beera: absorbancja jest proporcjonalna do stężenia.', '~a (absorbancja dla 1 mg/dm³) — 1 mg/dm³ | A próbki — c mg/dm³', 'Próbkę rozcieńczono 2 razy (25 cm³ → 50 cm³): stężenie w próbce = 2 · c.', 'Próbka była zatężona 10 razy: stężenie w wodzie = stężenie w próbce / 10.'],
  'rozwiazanie': ['1. Krzywa wzorcowa. Dla każdego wzorca dzielisz absorbancję przez jego stężenie (1, 2, 3, 4, 5 mg/dm³), np. wzorzec 2: {$A2|3} / 2 = {$k2|3}. Współczynnik a to średnia z pięciu ilorazów:',
                  'a = ({$k1|3} + {$k2|3} + {$k3|3} + {$k4|3} + {$k5|3}) / 5 = {$a|3} – czyli stężenie 1 mg/dm³ daje absorbancję {$a|3}.',
                  '2. Stężenie w kolbie z próbki – proporcja:',
                  '~{$a|3} — 1 mg/dm³ | {$Ax|3} — c',
                  'c = {$Ax|3} · 1 / {$a|3} = {$ck|2} mg/dm³',
                  '3. W kolbie próbka była rozcieńczona: 25 cm³ próbki uzupełniono do 50 cm³, czyli 2 razy. Stężenie w próbce jest 2 razy większe:',
                  '~25 cm³ próbki — 50 cm³ w kolbie | {$ck|2} mg/dm³ w kolbie — x',
                  'x = {$ck|2} · 50 / 25 = {$cp|2} mg/dm³',
                  '4. Próbkę przed analizą zatężono 10 razy, więc w wodzie stężenie jest 10 razy mniejsze: {$cp|2} / 10 = {$cw|2} mg/dm³.',
                  '5. Wniosek: {$cw|2} mg/dm³ porównujesz z normą 0,2 mg/dm³ – woda {$wniosek}.'],
  'kryteria': [
   kr('Absorbancje pięciu wzorców zgodne ze wskazaniami', 'Przepisz absorbancje z wyświetlacza.', *[liczba(f'A{i}', f'A{i}', 0.0005) for i in (1, 2, 3, 4, 5)]),
   kr('Ilorazy A/c dla wzorców', 'Podziel absorbancję przez stężenie wzorca (1, 2, 3, 4, 5 mg/dm³).', *[liczba(f'k{i}', f'$A{i}/{i}', 0.0011) for i in (1, 2, 3, 4, 5)]),
   kr('Współczynnik a krzywej wzorcowej', 'Średnia z pięciu ilorazów A/c.', liczba('a', 'sr($k1,$k2,$k3,$k4,$k5)', 0.0011), pokaz=('sr($k1,$k2,$k3,$k4,$k5)', 3, '')),
   kr('Absorbancja próbki zgodna ze wskazaniem', 'Przepisz absorbancję próbki.', liczba('Ax', 'Ax', 0.0005)),
   kr('Stężenie żelaza w kolbie z próbką', 'c = A próbki / a.', liczba('ck', '$Ax/$a', 0.011), pokaz=('$Ax/$a', 2, ' mg/dm³')),
   kr('Stężenie w próbce z uwzględnieniem rozcieńczenia', 'Pomnóż przez 2 (25 cm³ → 50 cm³).', liczba('cp', '$ck*2', 0.021), pokaz=('$ck*2', 2, ' mg/dm³')),
   kr('Stężenie w wodzie z uwzględnieniem zatężenia', 'Podziel przez 10.', liczba('cw', '$cp/10', 0.006), pokaz=('$cp/10', 2, ' mg/dm³')),
   kr('Stężenia z dokładnością do 0,01', 'Dwa miejsca po przecinku.', miejsca('ck', 2), miejsca('cp', 2), miejsca('cw', 2)),
   kr('Wniosek spójny z wynikiem (norma: najwyżej 0,2 mg/dm³)', 'Porównaj stężenie w wodzie z 0,2 mg/dm³.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '0.2-$cw+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
P['protokol'].append({'tytul': 'Skąd ten poziom', 'tresc': UWAGA})
zapisz('11-spektrofotometria.json', P)
print('ok 9-11')

# ═════════════════════════ Kolejne zadania przewidywane – inne zadania z tymi samymi przyrządami
G_REFR, G_POL, G_SPEKTRO = 'Refraktometr Abbego', 'Polarymetr', 'Spektrofotometr UV-Vis'
for plik, grupa in (('09-refraktometria.json', G_REFR), ('10-polarymetria.json', G_POL), ('11-spektrofotometria.json', G_SPEKTRO)):
    sciezka = os.path.join(KAT, plik)
    d = json.load(open(sciezka, encoding='utf-8'))
    d['grupa'] = grupa
    zapisz(plik, d)

def zadanie(tresc, procedura):
    return [{'tytul': 'Zadanie egzaminacyjne', 'tresc': tresc}, {'tytul': 'Procedura', 'tresc': procedura}, {'tytul': 'Skąd ten poziom', 'tresc': UWAGA}]

def okular(id, et): return {'typ': 'refraktometr', 'id': id, 'etykieta': et}
def polar(id, et): return {'typ': 'polarymetr', 'id': id, 'etykieta': et}

# ── wspólne kroki refraktometru
def R_pryzmat1():
    return K('pryzmat1', 'Pryzmaty refraktometru otwarte, przemyte wodą destylowaną i osuszone miękką bibułą.', 'przemy|umyj|myję|opłucz|osusz|wytrz|czyszcz|czyść|otwórz|otwier;pryzmat|refraktometr', 'Otwórz pryzmaty, przemyj je wodą destylowaną i osusz miękką bibułą.', 'Resztki poprzedniej próbki zmieniają współczynnik załamania.', 'przemywam pryzmaty wodą destylowaną i osuszam bibułą', 'przyrzad', 'mycie', wykl='koniec|zakończ|po pomiar|na koniec')
def R_zero():
    return K('zero', 'Na pryzmat naniesiono wodę destylowaną; odczyt nD = 1,3330 – przyrząd wskazuje poprawnie.', 'sprawdz|kalibr|zeruj|nanoś|nanieś|naniesi|zmierz|mierz;wod', 'Nanieś 2–3 krople wody destylowanej, zamknij pryzmaty i sprawdź, czy przyrząd wskazuje nD = 1,3330.', 'Bez sprawdzenia na wodzie nie wiesz, czy przyrząd nie ma błędu systematycznego.', 'nanoszę wodę destylowaną i sprawdzam wskazanie refraktometru', 'przyrzad', 'pipetowanie', ['pryzmat1'], wykl='wzorc|próbk|cieczy|badan|albumin|białk|pryzmat wod')
def R_granica(po):
    return K('granica', 'W okularze ustawiono ostrą granicę pola jasnego i ciemnego na przecięciu nici, kompensatorem usunięto zabarwienie.', 'granic|ostroś|ostr|nici|krzyż|kompensat|pokrętł|pole|pola|okular', 'Patrząc w okular, ustaw pokrętłem granicę pól na przecięciu nici; zabarwienie usuń kompensatorem.', 'Rozmyta lub kolorowa granica daje błędny odczyt nD.', 'ustawiam ostrą granicę pól na przecięciu nici', 'przyrzad', 'pokretlo', [po], wykl='odczyt')
def R_odczyt(co, slowa_wykl='wod|wzorc'):
    return K('odczyt', f'Odczytano nD {co} ze skali w okularze oraz temperaturę.', 'odczyt|zapis|notuj|sprawdz|patrz|mierz|zmierz;nd|współczyn|załaman|skal|wynik|temperatur|wskazan|refrakc|okular', f'Spójrz w okular i odczytaj nD {co} (4 miejsca po przecinku) oraz temperaturę.', 'Współczynnik załamania zależy od temperatury.', 'odczytuję współczynnik załamania nD i temperaturę', 'przyrzad', 'okular', ['granica'], wykl=slowa_wykl)
def R_powtorz(co):
    return W('powtorz', f'powtarzam pomiar jeszcze dwa razy z nową porcją {co}', wymaga=['odczyt'], sprzet='przyrzad', animacja='okular', opis=f'Wykonano kolejne pomiary – razem trzy, każdy z nową porcją {co}.', podpowiedz=f'Powtórz pomiar jeszcze dwa razy, nanosząc nową porcję {co}.', dlaczego='Wynik to średnia z trzech zgodnych odczytów.', stan={})
def R_pryzmat2():
    return K('pryzmat2', 'Po pomiarach pryzmaty umyto wodą destylowaną i osuszono miękką bibułą.', 'przemy|umyj|myję|opłucz|osusz|wytrz|czyszcz|czyść;pryzmat|refraktometr', 'Po zakończeniu pomiarów umyj pryzmaty wodą destylowaną (lub etanolem) i osusz.', 'Zaschnięta próbka niszczy pryzmat i fałszuje kolejne pomiary.', 'po pomiarach myję i osuszam pryzmaty', 'przyrzad', 'mycie', ['powtorz'])

# ───────────────────────── 12. Refraktometria – białko, krzywa wzorcowa
P = {
 'id': '12-refraktometria-bialko', 'grupa': G_REFR, 'tytul': 'Białko w roztworze – refraktometr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Refraktometria – krzywa wzorcowa nD = f(c), białko (albumina)', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, oznacz stężenie białka (albuminy) w badanym roztworze metodą refraktometryczną z krzywą wzorcową.\nSporządź cztery roztwory wzorcowe albuminy, zmierz ich współczynniki załamania nD i wyznacz współczynnik kierunkowy krzywej wzorcowej.\nWykonaj trzy pomiary nD badanego roztworu, oblicz stężenie białka i oceń, czy zgadza się z deklaracją producenta: 6,0 g/100 cm³ (dopuszczalna różnica ±0,3 g/100 cm³).\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy umyj i osusz pryzmaty oraz uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg sporządzania wzorców i pomiarów (sprawdzenie przyrządu, nanoszenie próbek, ustawienie granicy pól, odczyt nD),\n- dokumentacja pomiarów i obliczeń – karta wyników z krzywą wzorcową,\n- uporządkowane stanowisko pracy.',
  '1. Sprawdzenie refraktometru\nPryzmaty przemyć wodą destylowaną i osuszyć. Zmierzyć nD wody destylowanej – w 20 °C: 1,3330. Pryzmaty termostatowane w 20 °C.\n2. Roztwory wzorcowe\nDo kolb miarowych 25 cm³ odmierzyć pipetą 5, 10, 15 i 20 cm³ roztworu podstawowego albuminy o stężeniu 10 g/100 cm³, uzupełnić wodą do kreski i wymieszać (nie wstrząsać – białko się pieni). Stężenia wzorców: 2, 4, 6 i 8 g/100 cm³.\n3. Pomiar wzorców\nZmierzyć nD wzorców od najmniejszego stężenia. Przed każdym pomiarem pryzmaty osuszyć.\n4. Pomiar próbki\nNanieść bagietką 2–3 krople badanego roztworu, ustawić granicę pól na przecięciu nici, odczytać nD. Pomiar wykonać trzy razy z nową porcją roztworu.\n5. Zakończenie\nPryzmaty umyć wodą destylowaną i osuszyć.\nObliczenia\nΔn = nD − nD wody. Dla każdego wzorca a = Δn / c, współczynnik krzywej – średnia z czterech wartości a (6 miejsc po przecinku).\nStężenie białka: c = (nD próbki − nD wody) / a, z dokładnością do 0,1 g/100 cm³.'),
 'kroki': [
  R_pryzmat1(), R_zero(),
  K('wzorce', 'Do kolb miarowych 25 cm³ odmierzono 5, 10, 15 i 20 cm³ roztworu albuminy, uzupełniono do kreski i wymieszano.', PIPETA + '|sporządz|przygotow|rozcieńcz;wzorc|albumin|białk|podstawow|roztw|kolb|miarow', 'Odmierz pipetą 5, 10, 15 i 20 cm³ roztworu podstawowego albuminy do kolb miarowych 25 cm³ i uzupełnij wodą do kreski.', 'Wzorce o znanym stężeniu tworzą krzywą wzorcową nD = f(c).', 'odmierzam pipetą roztwór albuminy do czterech kolb miarowych i uzupełniam do kreski', 'kolba', 'pipetowanie', [], True, wykl='pryzmat|nanoś|nanieś|=mierz|zmierz|próbk|badan', stan={'kolba': 'roztwor'}),
  K('pomiar_wz', 'Zmierzono nD czterech wzorców – od najmniejszego stężenia, z osuszaniem pryzmatów.', 'mierz|zmierz|pomiar|nanoś|nanieś|odczyt|sprawdz;wzorc', 'Zmierz nD wzorców od najmniejszego stężenia; przed każdym pomiarem osusz pryzmaty.', 'Od najmniejszego stężenia – resztka poprzedniego roztworu mniej zafałszuje wynik.', 'mierzę nD wzorców od najmniejszego stężenia', 'przyrzad', 'okular', ['wzorce', 'zero'], wykl='odmierz|pipet|sporządz'),
  K('probka', 'Na osuszony pryzmat naniesiono bagietką 2–3 krople badanego roztworu i zamknięto pryzmaty.', 'nanoś|nanieś|naniesi|nakład|nakrapl|kropl|umieść;próbk|badan|roztw', 'Osusz pryzmaty i nanieś bagietką 2–3 krople badanego roztworu.', 'Próbkę nanosi się bagietką, nie dotykając pryzmatu szkłem.', 'nanoszę bagietką badany roztwór na pryzmat', 'przyrzad', 'pipetowanie', ['pomiar_wz'], True, wykl='wzorc|wod'),
  R_granica('probka'), R_odczyt('próbki'), R_powtorz('roztworu'), R_pryzmat2(),
  *aparat_porzadki(['pryzmat2']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['albumina', '10 g/100 cm³'], 'wskaznik': ['próbka', 'białko'], 'kartaPo': 'odczyt', 'przyrzad': 'refraktometr', 'okular': 'x1'},
 'karta': {
  'tytul': 'Karta wyników – białko (refraktometria)',
  'losuj': [{'id': 'a', 'od': 0.00180, 'do': 0.00190}, {'id': 'cx', 'od': 5.4, 'do': 6.6}, {'id': 'nw', 'wybierz': [1.3330]}] +
           [{'id': f'n{i}', 'wzor': f'1.3330+a*{2*i}', 'szum': 0.00004, 'miejsca': 4} for i in (1, 2, 3, 4)] +
           [{'id': f'x{i}', 'wzor': '1.3330+a*cx', 'szum': 0.00008, 'miejsca': 4} for i in (1, 2, 3)],
  'odczyty': [okular('nw', 'Okular – woda destylowana')] + [okular(f'n{i}', f'Okular – wzorzec {2*i} g/100 cm³') for i in (1, 2, 3, 4)] + [okular(f'x{i}', f'Okular – próbka, pomiar {i}') for i in (1, 2, 3)] + [info('Deklaracja producenta', '6,0 g/100 cm³ ± 0,3')],
  'sekcje': [
   {'tytul': 'Krzywa wzorcowa', 'opis': 'Wzorce kolejno: 2, 4, 6 i 8 g/100 cm³. nD – 4 miejsca, a – 6 miejsc po przecinku.', 'tabela': {'wiersze': 4, 'kolumny': [{'naglowek': 'nD wzorca', 'pole': 'n{i}'}, {'naglowek': 'Δn = nD − nD wody', 'pole': 'd{i}'}, {'naglowek': 'a = Δn / c', 'pole': 'k{i}'}]},
    'pola': [pole('nw', 'nD wody =', None, 'kr'), pole('a', 'Współczynnik krzywej a (średnia) =', None, 'sr')]},
   {'tytul': 'Próbka', 'tabela': {'wiersze': 3, 'kolumny': [{'naglowek': 'nD próbki', 'pole': 'x{i}'}]},
    'pola': [pole('xsr', 'nD próbki (średnia) =', None, 'kr'), pole('c', 'Stężenie białka c =', 'g/100 cm³', 'kr'), pole('wniosek', 'Wynik (zgodny / niezgodny) z deklaracją:', szer='dl')]}],
  'brudnopis': ['Zależność nD od stężenia białka jest liniowa: Δn = a · c.', '~2 g/100 cm³ — Δn wzorca 1 | 1 g/100 cm³ — a', '~a — 1 g/100 cm³ | Δn próbki — c', 'Przykład na innych liczbach: Δn = 0,0110, a = 0,001850 → c = 0,0110 / 0,001850 = 5,9 g/100 cm³.'],
  'kryteria': [
   kr('nD wody i czterech wzorców zgodne z odczytem', 'Odczytaj skalę w okularze w miejscu czerwonej kreski.', liczba('nw', 'nw', 0.00006), *[liczba(f'n{i}', f'n{i}', 0.00006) for i in (1, 2, 3, 4)]),
   kr('Różnice Δn dla wzorców', 'Δn = nD wzorca − nD wody.', *[liczba(f'd{i}', f'$n{i}-$nw', 0.00006) for i in (1, 2, 3, 4)]),
   kr('Ilorazy a = Δn / c', 'Podziel Δn przez stężenie wzorca (2, 4, 6, 8).', *[liczba(f'k{i}', f'$d{i}/{2*i}', 0.0000051) for i in (1, 2, 3, 4)]),
   kr('Współczynnik krzywej wzorcowej', 'Średnia z czterech wartości a.', liczba('a', 'sr($k1,$k2,$k3,$k4)', 0.0000051), pokaz=('sr($k1,$k2,$k3,$k4)', 6, '')),
   kr('Trzy odczyty nD próbki i ich średnia', 'Odczyty nieróżniące się o więcej niż 0,0003.', *[liczba(f'x{i}', f'x{i}', 0.00006) for i in (1, 2, 3)], {'typ': 'rozrzut', 'pola': ['x1', 'x2', 'x3'], 'max': 0.0003}, liczba('xsr', 'sr($x1,$x2,$x3)', 0.00006)),
   kr('Stężenie białka z dokładnością do 0,1', 'c = (nD próbki − nD wody) / a.', liczba('c', '($xsr-$nw)/$a', 0.06), miejsca('c', 1), pokaz=('($xsr-$nw)/$a', 1, ' g/100 cm³')),
   kr('Wniosek spójny z wynikiem (6,0 ± 0,3 g/100 cm³)', 'Porównaj c z 6,0 g/100 cm³.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '0.3-abs($c-6)+0.000001', 'tak': ['zgodny', 'zgodna'], 'nie': ['niezgodny', 'niezgodna', 'nie zgodny', 'nie jest']}),
  ]},
}
zapisz('12-refraktometria-bialko.json', P)

# ───────────────────────── 13. Refraktometria – identyfikacja cieczy i czystość
CIECZE = [('etanol', 1.3611), ('aceton', 1.3588), ('propan-2-ol', 1.3776), ('glicerol', 1.4730), ('cykloheksan', 1.4262)]
NTAB = 'wg(idx,' + ','.join(str(n) for _, n in CIECZE) + ')'
P = {
 'id': '13-refraktometria-identyfikacja', 'grupa': G_REFR, 'tytul': 'Identyfikacja cieczy – refraktometr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Refraktometria – identyfikacja i ocena czystości cieczy', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, zidentyfikuj ciecz organiczną na podstawie współczynnika załamania światła nD i oceń jej czystość.\nSprawdź wskazanie refraktometru na wodzie destylowanej. Wykonaj trzy pomiary nD badanej cieczy, odczytaj temperaturę, przelicz wynik na 20 °C i porównaj z tabelą.\nCiecz uznaje się za czystą, jeśli nD20 różni się od wartości tablicowej najwyżej o 0,0005.\nWyniki, obliczenia, identyfikację i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – ciecze organiczne są lotne i palne, pracuj przy włączonym dygestorium. Po pracy umyj pryzmaty etanolem i osusz.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg pomiarów (sprawdzenie przyrządu, nanoszenie próbki, odczyt nD i temperatury),\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Sprawdzenie refraktometru\nPryzmaty przemyć i osuszyć, zmierzyć nD wody destylowanej (1,3330).\n2. Pomiar cieczy\nNanieść 2–3 krople badanej cieczy, szybko zamknąć pryzmaty (ciecz paruje). Ustawić granicę pól, usunąć zabarwienie kompensatorem, odczytać nD i temperaturę. Pomiar wykonać trzy razy.\n3. Zakończenie\nPryzmaty umyć etanolem, potem wodą i osuszyć.\nObliczenia\nnD20 = nD(t) + 0,0004 · (t − 20) – dla cieczy organicznych.\nWartości tablicowe nD20:\n- etanol 1,3611\n- aceton 1,3588\n- propan-2-ol 1,3776\n- glicerol 1,4730\n- cykloheksan 1,4262'),
 'kroki': [
  W('dygestorium', 'włączam dygestorium', nid='dygestorium') if False else K('dygestorium', 'Włączono wyciąg dygestorium – pracujesz z lotną cieczą organiczną.', 'włącz|uruchom;dygestor|wyciąg', 'Włącz dygestorium – ciecze organiczne są lotne i palne.', 'Pary rozpuszczalników organicznych są szkodliwe i palne.', 'włączam dygestorium', 'stol', 'przycisk', wykl='=wyłącz'),
  R_pryzmat1(), R_zero(),
  K('probka', 'Na pryzmat naniesiono 2–3 krople badanej cieczy i szybko zamknięto pryzmaty.', 'nanoś|nanieś|naniesi|nakład|nakrapl|kropl|umieść;ciecz|próbk|badan|substancj', 'Nanieś 2–3 krople badanej cieczy i od razu zamknij pryzmaty.', 'Ciecz organiczna szybko paruje – otwarte pryzmaty dałyby zawyżony, niestabilny odczyt.', 'nanoszę badaną ciecz na pryzmat i zamykam pryzmaty', 'przyrzad', 'pipetowanie', ['zero', 'dygestorium'], True, wykl='wod'),
  R_granica('probka'), R_odczyt('cieczy'), R_powtorz('cieczy'), R_pryzmat2(),
  *aparat_porzadki(['pryzmat2']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['ciecz', 'badana'], 'wskaznik': ['etanol', 'do mycia'], 'kartaPo': 'odczyt', 'przyrzad': 'refraktometr', 'okular': 'x1'},
 'karta': {
  'tytul': 'Karta wyników – identyfikacja cieczy',
  'losuj': [{'id': 'idx', 'wybierz': list(range(len(CIECZE)))}, {'id': 'zan', 'wybierz': [0, 0, 0.0021, -0.0018]}, {'id': 't', 'wybierz': [19, 21, 22, 23, 24]}, {'id': 'nw', 'wybierz': [1.3330]}, {'id': 'ntab', 'wzor': NTAB}] +
           [{'id': f'x{i}', 'wzor': 'ntab+zan-0.0004*(t-20)', 'szum': 0.00006, 'miejsca': 4} for i in (1, 2, 3)],
  'odczyty': [okular(f'x{i}', f'Okular – ciecz, pomiar {i}') for i in (1, 2, 3)] + [wysw('t', 'Termometr przy pryzmatach', 0, '°C')],
  'sekcje': [
   {'tytul': 'Pomiary', 'tabela': {'wiersze': 3, 'kolumny': [{'naglowek': 'nD cieczy', 'pole': 'x{i}'}]},
    'pola': [pole('t', 'Temperatura pomiaru:', '°C', 'kr'), pole('xsr', 'nD średnie =', None, 'kr'), pole('popr', 'Poprawka 0,0004 · (t − 20) =', None, 'kr'), pole('n20', 'nD20 =', None, 'kr')]},
   {'tytul': 'Identyfikacja i ocena', 'pola': [pole('ciecz', 'Badana ciecz to:', szer='dl'), pole('roznica', 'Różnica od wartości tablicowej =', None, 'kr'), pole('wniosek', 'Ciecz (czysta / zanieczyszczona):', szer='dl')]}],
  'brudnopis': ['Przeliczenie na 20 °C: nD maleje, gdy temperatura rośnie.', '~1 °C — 0,0004 | (t − 20) °C — poprawka', 'nD20 = nD średnie + poprawka (poniżej 20 °C poprawka jest ujemna).', 'Porównaj nD20 z tabelą – wybierz ciecz o najbliższej wartości, policz różnicę.'],
  'kryteria': [
   kr('Trzy odczyty nD zgodne ze wskazaniami', 'Odczytaj skalę w okularze – 4 miejsca po przecinku.', *[liczba(f'x{i}', f'x{i}', 0.00006) for i in (1, 2, 3)], *[miejsca(f'x{i}', 4) for i in (1, 2, 3)]),
   kr('Zapisana temperatura pomiaru', 'Przepisz temperaturę z termometru.', liczba('t', 't', 0.1)),
   kr('Średnia nD', 'Średnia z trzech odczytów.', liczba('xsr', 'sr($x1,$x2,$x3)', 0.00006), pokaz=('sr($x1,$x2,$x3)', 4, '')),
   kr('Poprawka temperaturowa i nD20', 'Poprawka = 0,0004 · (t − 20); nD20 = średnia + poprawka.', liczba('popr', '0.0004*($t-20)', 0.00002), liczba('n20', '$xsr+$popr', 0.00006), pokaz=('$xsr+$popr', 4, '')),
   kr('Poprawna identyfikacja cieczy', 'Wybierz ciecz z tabeli o nD20 najbliższym Twojemu wynikowi.', {'typ': 'tekstWg', 'pole': 'ciecz', 'wzor': 'idx', 'opcje': [[n] for n, _ in CIECZE]}),
   kr('Różnica od wartości tablicowej', '|nD20 − nD tablicowe|.', liczba('roznica', f'abs($n20-ntab)', 0.00007)),
   kr('Ocena czystości spójna z wynikiem (różnica ≤ 0,0005)', 'Czysta, jeśli różnica nie przekracza 0,0005.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '0.0005-abs($n20-ntab)+0.0000001', 'tak': ['czyst'], 'nie': ['zanieczyszcz', 'nieczyst', 'nie jest czyst']}),
  ]},
}
zapisz('13-refraktometria-identyfikacja.json', P)

# ── wspólne kroki polarymetru
def PL_lampa():
    return K('lampa', 'Włączono lampę sodową polarymetru i odczekano 5 minut.', 'włącz|uruchom|zapal;lamp|polarymetr', 'Włącz lampę sodową i odczekaj 5 minut.', 'Lampa sodowa musi się nagrzać, żeby świeciła stabilnym światłem 589 nm.', 'włączam lampę sodową polarymetru', 'przyrzad', 'przycisk', wykl='=wyłącz', stan={'lampa': True})
def PL_rurka_woda():
    return K('rurka_woda', 'Rurkę napełniono wodą destylowaną bez pęcherzyka powietrza i wytarto okienka.', 'napełn|nalew|wlew|wlej;rurk;wod', 'Napełnij rurkę polarymetryczną wodą destylowaną bez pęcherzyka powietrza i wytrzyj okienka.', 'Pęcherzyk powietrza na drodze światła uniemożliwia poprawny odczyt.', 'napełniam rurkę wodą destylowaną bez pęcherzyka powietrza', 'rurka', 'przelewanie', ['lampa'], stan={'rurka': True})
def PL_zero():
    return K('zero', 'Polarymetr wyzerowano na wodzie – równe zaciemnienie obu pól.', 'zeruj|wyzer|zero|ustaw;polarymetr|zero|pól|pola|wod', 'Włóż rurkę z wodą do polarymetru i ustaw zero – równe zaciemnienie obu pól.', 'Woda nie skręca płaszczyzny polaryzacji; to punkt odniesienia.', 'zeruję polarymetr na wodzie destylowanej', 'przyrzad', 'pokretlo', ['rurka_woda'], wykl='napełn')
def PL_rurka_proba(po):
    return K('rurka_proba', 'Rurkę przepłukano badanym roztworem i napełniono bez pęcherzyka powietrza.', 'przepłuk|przepłucz|napełn|nalew|wlew|wlej;rurk;roztw|próbk|badan|płyn', 'Przepłucz rurkę badanym roztworem, napełnij ją bez pęcherzyka i wytrzyj okienka.', 'Resztki wody rozcieńczyłyby próbkę i zaniżyły kąt skręcenia.', 'przepłukuję i napełniam rurkę badanym roztworem', 'rurka', 'przelewanie', ['zero'] + po, True)
def PL_odczyt():
    return K('odczyt', 'Obrócono analizator do zrównania pól i odczytano kąt skręcenia ze skali i noniusza.', 'odczyt|zmierz|mierz|pomiar;kąt|skręc|nonius|analizator|polarymetr', 'Obracaj analizator do zrównania zaciemnienia pól i odczytaj kąt ze skali i noniusza.', 'Kąt skręcenia jest proporcjonalny do stężenia i długości rurki.', 'odczytuję kąt skręcenia z noniusza', 'przyrzad', 'okular', ['rurka_proba'])
def PL_powtorz():
    return W('powtorz', 'powtarzam odczyt jeszcze dwa razy', wymaga=['odczyt'], sprzet='przyrzad', animacja='okular', opis='Wykonano kolejne odczyty – razem trzy.', podpowiedz='Wykonaj jeszcze dwa odczyty kąta.', dlaczego='Wynik to średnia z trzech odczytów.', stan={})
def PL_myj():
    return K('rurka_myj', 'Rurkę polarymetryczną umyto wodą destylowaną, lampę wyłączono.', 'umyj|myję|wypłucz|opłucz|płucz;rurk', 'Umyj rurkę wodą destylowaną i wyłącz lampę.', 'Zaschnięty cukier zabrudzi okienka rurki.', 'myję rurkę polarymetryczną wodą destylowaną', 'zlew', 'mycie', ['powtorz'], wykl='przepłuk|napełn')

# ───────────────────────── 14. Polarymetria – glukoza w płynie infuzyjnym
P = {
 'id': '14-polarymetria-glukoza', 'grupa': G_POL, 'tytul': 'Glukoza w płynie infuzyjnym – polarymetr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Polarymetria – glukoza (mutarotacja, rurka 2 dm)', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, oznacz stężenie glukozy w płynie infuzyjnym metodą polarymetryczną.\nPrzygotuj próbkę (ustal równowagę mutarotacji), wyzeruj polarymetr na wodzie i wykonaj trzy odczyty kąta skręcenia.\nOblicz stężenie glukozy i oceń, czy płyn spełnia deklarację: 5,00 g/100 cm³ (dopuszczalne odchylenie ±5%, czyli 4,75–5,25 g/100 cm³).\nWyniki, obliczenia i wniosek zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy umyj rurkę, wyłącz lampę i uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg przygotowania próbki i pomiarów,\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Przygotowanie próbki\nDo 50 cm³ płynu w zlewce dodać 2 krople roztworu amoniaku i odczekać 15 minut. Świeży roztwór glukozy zmienia kąt skręcenia (mutarotacja) – amoniak przyspiesza ustalenie się równowagi.\n2. Zerowanie\nWłączyć lampę sodową, odczekać 5 minut. Rurkę 2 dm napełnić wodą bez pęcherzyka, ustawić zero – równe zaciemnienie pól.\n3. Pomiar\nRurkę przepłukać i napełnić próbką, ustawić równe zaciemnienie pól, odczytać kąt ze skali i noniusza (dokładność 0,05°). Trzy odczyty.\nObliczenia\nc = (100 · α) / ([α] · l)\n- [α] glukozy (stan równowagi) = +52,7\n- l = 2 dm\nWynik z dokładnością do 0,01 g/100 cm³.'),
 'kroki': [
  PL_lampa(),
  K('mutarotacja', 'Do próbki dodano 2 krople amoniaku i odczekano 15 minut – ustaliła się równowaga mutarotacji.', 'amoniak|nh3|mutarot|odczek|poczek|15 minut', 'Dodaj do próbki 2 krople roztworu amoniaku i odczekaj 15 minut.', 'Bez ustalenia równowagi kąt skręcenia glukozy zmienia się w czasie – wynik byłby fałszywy.', 'dodaję 2 krople amoniaku do próbki i odczekuję 15 minut', 'kolba', 'pipetowanie', [], True, stan={'kolba': 'roztwor'}),
  PL_rurka_woda(), PL_zero(), PL_rurka_proba(['mutarotacja']), PL_odczyt(), PL_powtorz(), PL_myj(),
  *aparat_porzadki(['rurka_myj']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['glukoza', '5% – płyn'], 'wskaznik': ['NH₃', 'roztwór'], 'kartaPo': 'odczyt', 'przyrzad': 'polarymetr', 'okular': 'a1'},
 'karta': {
  'tytul': 'Karta wyników – glukoza (polarymetria)',
  'losuj': [{'id': 'c', 'od': 4.6, 'do': 5.4}] + [{'id': f'a{i}', 'wzor': 'c*52.7*2/100', 'szum': 0.05, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [polar(f'a{i}', f'Okular polarymetru – odczyt {i}') for i in (1, 2, 3)] + [info('Dane', 'rurka l = 2 dm, [α] glukozy = +52,7'), info('Deklaracja', '5,00 g/100 cm³ ± 5%')],
  'sekcje': [{'tytul': 'Dokumentacja z pomiarów', 'pola': [pole('a1', 'α₁ =', '°', 'kr'), pole('a2', 'α₂ =', '°', 'kr'), pole('a3', 'α₃ =', '°', 'kr'), pole('asr', 'α średnie =', '°', 'kr'), pole('c', 'Stężenie glukozy c =', 'g/100 cm³', 'kr'), pole('odch', 'Odchylenie od deklaracji =', '%', 'kr'), pole('wniosek', 'Płyn (spełnia / nie spełnia) deklarację:', szer='dl')]}],
  'brudnopis': ['Roztwór 1 g/100 cm³ glukozy w rurce 1 dm skręca o 0,527°, w rurce 2 dm – o 1,054°.', '~1,054° — 1 g/100 cm³ | α° — c g/100 cm³', 'Odchylenie: (c − 5,00) / 5,00 · 100%.'],
  'kryteria': [
   kr('Trzy odczyty kąta zgodne ze wskazaniami', 'Stopnie ze skali przy zerze noniusza, setne: kreska noniusza pokrywająca się ze skalą × 0,05°.', *[liczba(f'a{i}', f'a{i}', 0.026) for i in (1, 2, 3)]),
   kr('Średni kąt skręcenia', 'Średnia z trzech odczytów.', liczba('asr', 'sr($a1,$a2,$a3)', 0.011), pokaz=('sr($a1,$a2,$a3)', 2, '°')),
   kr('Stężenie glukozy z dokładnością do 0,01', 'c = 100 · α / (52,7 · 2).', liczba('c', '100*$asr/(52.7*2)', 0.011), miejsca('c', 2), pokaz=('100*$asr/(52.7*2)', 2, ' g/100 cm³')),
   kr('Odchylenie od deklaracji w %', '(c − 5,00) / 5,00 · 100%.', liczba('odch', '($c-5)/5*100', 0.11), pokaz=('($c-5)/5*100', 1, '%')),
   kr('Wniosek spójny z wynikiem (±5%)', 'Spełnia, jeśli odchylenie mieści się w ±5%.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '0.25-abs($c-5)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('14-polarymetria-glukoza.json', P)

# ───────────────────────── 15. Polarymetria – skręcalność właściwa i identyfikacja cukru
CUKRY = [('glukoza', 52.7), ('sacharoza', 66.5), ('galaktoza', 80.2), ('maltoza', 130.4)]
ALFA = 'wg(idx,' + ','.join(str(a) for _, a in CUKRY) + ')'
P = {
 'id': '15-polarymetria-identyfikacja', 'grupa': G_POL, 'tytul': 'Identyfikacja cukru – polarymetr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Polarymetria – skręcalność właściwa i identyfikacja', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, wyznacz skręcalność właściwą cukru w badanej próbce i zidentyfikuj ten cukier.\nSporządź roztwór: 10,00 g cukru w kolbie miarowej 100 cm³. Wyzeruj polarymetr i wykonaj trzy odczyty kąta skręcenia.\nOblicz skręcalność właściwą [α] i porównaj z wartościami tablicowymi.\nWyniki, obliczenia i identyfikację zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy umyj rurkę, wyłącz lampę i uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg sporządzenia roztworu i pomiarów,\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Roztwór\nOdważyć 10,00 g cukru, przenieść ilościowo do kolby miarowej 100 cm³, rozpuścić, uzupełnić wodą do kreski i wymieszać (c = 10,00 g/100 cm³).\n2. Zerowanie\nWłączyć lampę sodową, odczekać 5 minut, wyzerować polarymetr na wodzie (rurka 2 dm).\n3. Pomiar\nRurkę przepłukać i napełnić roztworem bez pęcherzyka, odczytać kąt ze skali i noniusza. Trzy odczyty.\nObliczenia\n[α] = (100 · α) / (l · c), l = 2 dm, c = 10,00 g/100 cm³. Wynik z dokładnością do 0,1.\nWartości tablicowe [α] (20 °C, 589 nm):\n- glukoza +52,7\n- sacharoza +66,5\n- galaktoza +80,2\n- maltoza +130,4'),
 'kroki': [
  PL_lampa(), WAGA_ON(),
  K('roztwor', 'Odważono 10,00 g cukru, przeniesiono ilościowo do kolby miarowej 100 cm³, uzupełniono do kreski i wymieszano.', 'odważ|zważ|sporządz|przygotow|rozpuść|rozpuszcz;cukr|10|roztw|próbk|substancj', 'Odważ 10,00 g cukru, przenieś do kolby miarowej 100 cm³ i uzupełnij wodą do kreski.', 'Skręcalność właściwą liczy się dla znanego stężenia – odważka musi być dokładna.', 'odważam 10,00 g cukru i sporządzam roztwór w kolbie miarowej 100 cm3', 'waga', 'wazenie', ['waga'], True, wykl='rurk|polarymetr', stan={'kolba': 'roztwor'}),
  PL_rurka_woda(), PL_zero(), PL_rurka_proba(['roztwor']), PL_odczyt(), PL_powtorz(), PL_myj(),
  *aparat_porzadki(['rurka_myj']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['cukier', 'nieznany'], 'wskaznik': ['woda', 'destylowana'], 'kartaPo': 'odczyt', 'przyrzad': 'polarymetr', 'okular': 'a1', 'masaWagi': 'm'},
 'karta': {
  'tytul': 'Karta wyników – identyfikacja cukru',
  'losuj': [{'id': 'idx', 'wybierz': list(range(len(CUKRY)))}, {'id': 'm', 'wybierz': [10.00]}, {'id': 'alfa', 'wzor': ALFA}] + [{'id': f'a{i}', 'wzor': 'alfa*2*10/100', 'szum': 0.05, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [polar(f'a{i}', f'Okular polarymetru – odczyt {i}') for i in (1, 2, 3)] + [info('Dane', 'l = 2 dm, c = 10,00 g/100 cm³')],
  'sekcje': [{'tytul': 'Dokumentacja z pomiarów', 'pola': [pole('a1', 'α₁ =', '°', 'kr'), pole('a2', 'α₂ =', '°', 'kr'), pole('a3', 'α₃ =', '°', 'kr'), pole('asr', 'α średnie =', '°', 'kr'), pole('sk', 'Skręcalność właściwa [α] =', None, 'kr'), pole('cukier', 'Badany cukier to:', szer='dl')]}],
  'brudnopis': ['[α] to kąt dla rurki 1 dm i stężenia 1 g/cm³ (100 g/100 cm³).', '~2 dm i 10 g/100 cm³ — α° | 1 dm i 100 g/100 cm³ — [α]', '[α] = α · (1 / 2) · (100 / 10) = 5 · α', 'Wybierz z tabeli cukier o najbliższej wartości [α].'],
  'kryteria': [
   kr('Trzy odczyty kąta zgodne ze wskazaniami', 'Stopnie ze skali przy zerze noniusza, setne z noniusza (× 0,05°).', *[liczba(f'a{i}', f'a{i}', 0.026) for i in (1, 2, 3)]),
   kr('Średni kąt skręcenia', 'Średnia z trzech odczytów.', liczba('asr', 'sr($a1,$a2,$a3)', 0.011), pokaz=('sr($a1,$a2,$a3)', 2, '°')),
   kr('Skręcalność właściwa z dokładnością do 0,1', '[α] = 100 · α / (2 · 10,00).', liczba('sk', '100*$asr/(2*10)', 0.06), miejsca('sk', 1), pokaz=('100*$asr/(2*10)', 1, '')),
   kr('Poprawna identyfikacja cukru', 'Porównaj [α] z tabelą w procedurze.', {'typ': 'tekstWg', 'pole': 'cukier', 'wzor': 'idx', 'opcje': [[n] for n, _ in CUKRY]}),
  ]},
}
zapisz('15-polarymetria-identyfikacja.json', P)

# ── wspólne kroki spektrofotometru
def SP_fala(nm):
    return K('fala', f'Włączono spektrofotometr i ustawiono długość fali {nm} nm.', f'włącz|ustaw|nastaw;spektrofot|fal|{nm}', f'Włącz spektrofotometr i ustaw długość fali {nm} nm.', f'Przy {nm} nm barwny związek pochłania najsilniej – pomiar jest najczulszy.', f'włączam spektrofotometr i ustawiam długość fali {nm} nm', 'przyrzad', 'przycisk', wykl='=wyłącz|widm', stan={'spektro': True})
def SP_kuweta(po):
    return K('kuweta', 'Kuwetę (trzymaną za matowe ścianki) przepłukano, napełniono do ¾ i wytarto.', 'kuwet|matow', 'Przepłucz kuwetę mierzonym roztworem, napełnij do ¾ i wytrzyj; trzymaj za matowe ścianki.', 'Odciski palców i krople na przezroczystych ściankach zawyżają absorbancję.', 'przepłukuję kuwetę, napełniam do trzech czwartych i wycieram', 'rurka', 'przelewanie', po, True, wykl='ślep|zer', stan={'kuweta': True})
def SP_slepa():
    return K('slepa', 'Przyrząd wyzerowano na ślepej próbie.', 'zeruj|wyzer|zero|kalibr', 'Wyzeruj spektrofotometr na ślepej próbie.', 'Absorbancja ma pochodzić tylko od oznaczanego związku, a nie od odczynników.', 'zeruję spektrofotometr na ślepej próbie', 'przyrzad', 'siegnij', ['kuweta'])
def SP_wzorce_pomiar():
    return K('pomiar_wz', 'Zmierzono absorbancję wzorców – od najmniejszego stężenia.', 'mierz|zmierz|pomiar|odczyt;wzorc', 'Zmierz absorbancję wzorców, zaczynając od najmniejszego stężenia.', 'Kolejność od najmniejszego stężenia ogranicza błąd przenoszenia.', 'mierzę absorbancję wzorców od najmniejszego stężenia', 'przyrzad', 'siegnij', ['slepa'], wykl='próbk|widm')
def SP_odczyt():
    return K('odczyt', 'Zmierzono absorbancję próbki.', 'mierz|zmierz|pomiar|odczyt;próbk', 'Na końcu zmierz absorbancję badanej próbki.', 'Absorbancję próbki porównujesz z krzywą wzorcową.', 'mierzę absorbancję próbki', 'przyrzad', 'siegnij', ['pomiar_wz'], wykl='wzorc')

def krzywa_kryteria(nwz, conc):
    return [
     kr(f'Absorbancje {nwz} wzorców zgodne ze wskazaniami', 'Przepisz absorbancje z wyświetlacza.', *[liczba(f'A{i}', f'A{i}', 0.0005) for i in range(1, nwz + 1)]),
     kr('Ilorazy A/c dla wzorców', 'Podziel absorbancję przez stężenie wzorca.', *[liczba(f'k{i}', f'$A{i}/{conc(i)}', 0.0011) for i in range(1, nwz + 1)]),
     kr('Współczynnik a krzywej wzorcowej', f'Średnia z {nwz} ilorazów A/c.', liczba('a', 'sr(' + ','.join(f'$k{i}' for i in range(1, nwz + 1)) + ')', 0.0011), pokaz=('sr(' + ','.join(f'$k{i}' for i in range(1, nwz + 1)) + ')', 3, '')),
     kr('Absorbancja próbki zgodna ze wskazaniem', 'Przepisz absorbancję próbki.', liczba('Ax', 'Ax', 0.0005)),
    ]

# ───────────────────────── 16. Spektrofotometria – KMnO₄: widmo, λmax i krzywa wzorcowa
LAMBDY = [485, 505, 525, 545, 565, 585]
P = {
 'id': '16-spektrofotometria-kmno4', 'grupa': G_SPEKTRO, 'tytul': 'Mangan (KMnO₄) – widmo i krzywa wzorcowa', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Spektrofotometria UV-Vis – widmo absorpcji, λmax, krzywa wzorcowa', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, wyznacz długość fali maksymalnej absorpcji (λmax) roztworu KMnO₄, a następnie oznacz stężenie KMnO₄ w badanym roztworze metodą krzywej wzorcowej.\nZmierz widmo absorpcji jednego wzorca w zakresie 485–585 nm, wybierz λmax. Przy λmax zmierz absorbancję pięciu wzorców i próbki.\nOblicz stężenie KMnO₄ w próbce i porównaj z deklaracją: 40 mg/dm³ (dopuszczalna różnica ±2 mg/dm³).\nWyniki, obliczenia i wniosek zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy uporządkuj stanowisko, roztwory przelej do pojemnika na odpady ciekłe.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg przygotowania roztworów i pomiarów (widmo, wzorce, ślepa próba, obsługa kuwety),\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Roztwory wzorcowe\nDo kolb miarowych 50 cm³ odmierzyć 2, 4, 6, 8 i 10 cm³ roztworu podstawowego KMnO₄ (100 mg/dm³), uzupełnić wodą do kreski. Stężenia: 4, 8, 12, 16 i 20 mg/dm³.\n2. Próbka\nDo kolby miarowej 50 cm³ odmierzyć 20 cm³ badanego roztworu i uzupełnić wodą do kreski (rozcieńczenie 2,5 raza).\n3. Widmo\nWyzerować spektrofotometr na wodzie przy każdej długości fali. Zmierzyć absorbancję wzorca 12 mg/dm³ przy 485, 505, 525, 545, 565 i 585 nm. λmax – długość fali o największej absorbancji.\n4. Krzywa i próbka\nPrzy λmax zmierzyć absorbancję wzorców od najmniejszego stężenia, na końcu próbki.\nObliczenia\na = średnia z A/c; c w kolbie = A / a; c w badanym roztworze = c · 2,5. Wynik z dokładnością do 0,1 mg/dm³.'),
 'kroki': [
  K('wzorce', 'Do kolb miarowych 50 cm³ odmierzono 2, 4, 6, 8 i 10 cm³ roztworu podstawowego KMnO₄ i uzupełniono do kreski.', PIPETA + ';wzorc|podstawow|kmno4|nadmanganian|manganian|kolb|roztw', 'Odmierz 2, 4, 6, 8 i 10 cm³ roztworu podstawowego KMnO₄ do kolb miarowych 50 cm³ i uzupełnij wodą.', 'Wzorce o znanych stężeniach tworzą krzywą wzorcową.', 'odmierzam pipetą roztwór podstawowy KMnO4 do pięciu kolb miarowych', 'kolba', 'pipetowanie', [], True, wykl='próbk|badan', stan={'kolba': 'fioletowy'}),
  K('probka', 'Do kolby miarowej 50 cm³ odmierzono 20 cm³ badanego roztworu i uzupełniono do kreski.', PIPETA + ';próbk|badan|20', 'Odmierz 20 cm³ badanego roztworu do kolby miarowej 50 cm³ i uzupełnij wodą.', 'Rozcieńczenie 2,5 raza musisz uwzględnić w obliczeniach.', 'odmierzam pipetą 20 cm3 badanego roztworu do kolby miarowej', 'kolba', 'pipetowanie', ['wzorce'], True, wykl='wzorc|podstawow'),
  K('widmo', 'Zmierzono widmo absorpcji wzorca 12 mg/dm³ w zakresie 485–585 nm (zerowanie na wodzie przy każdej długości fali).', 'widm|λmax|lambda|maksimum|długości fal|zakres', 'Zmierz absorbancję wzorca 12 mg/dm³ przy 485, 505, 525, 545, 565 i 585 nm, zerując na wodzie przy każdej długości fali.', 'λmax to długość fali, przy której pomiar jest najczulszy.', 'mierzę widmo absorpcji wzorca w zakresie 485–585 nm', 'przyrzad', 'przycisk', ['probka'], stan={'spektro': True}),
  K('fala', 'Ustawiono długość fali równą λmax.', 'ustaw|nastaw|wybier|wybór;λmax|lambda|maks|525', 'Ustaw długość fali odpowiadającą maksimum absorpcji.', 'Przy λmax pomiar jest najczulszy, a krzywa wzorcowa najbardziej stroma.', 'ustawiam długość fali λmax 525 nm', 'przyrzad', 'przycisk', ['widmo'], wykl='widm|zakres'),
  SP_kuweta(['fala']), SP_slepa(), SP_wzorce_pomiar(), SP_odczyt(),
  *aparat_porzadki(['odczyt']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['KMnO₄', '100 mg/dm³'], 'wskaznik': ['woda', 'destylowana'], 'kartaPo': 'odczyt', 'przyrzad': 'spektrofotometr'},
 'karta': {
  'tytul': 'Karta wyników – KMnO₄',
  'losuj': [{'id': 'a', 'od': 0.0440, 'do': 0.0480}, {'id': 'cx', 'od': 15.2, 'do': 16.8}] +
           [{'id': f'W{i}', 'wzor': f'a*12*exp(0-(({l}-525)/32)*(({l}-525)/32))', 'szum': 0.003, 'miejsca': 3} for i, l in enumerate(LAMBDY, 1)] +
           [{'id': f'A{i}', 'wzor': f'a*{4*i}', 'szum': 0.003, 'miejsca': 3} for i in (1, 2, 3, 4, 5)] + [{'id': 'Ax', 'wzor': 'a*cx', 'szum': 0.002, 'miejsca': 3}],
  'odczyty': [wysw(f'W{i}', f'Widmo – {l} nm', 3, 'A') for i, l in enumerate(LAMBDY, 1)] + [wysw(f'A{i}', f'Wzorzec {4*i} mg/dm³ (λmax)', 3, 'A') for i in (1, 2, 3, 4, 5)] + [wysw('Ax', 'Próbka (λmax)', 3, 'A'), info('Deklaracja', '40 mg/dm³ ± 2')],
  'sekcje': [
   {'tytul': 'Widmo absorpcji wzorca 12 mg/dm³', 'opis': 'Długości fali kolejno: 485, 505, 525, 545, 565, 585 nm.', 'tabela': {'wiersze': 6, 'kolumny': [{'naglowek': 'Absorbancja A', 'pole': 'W{i}'}]}, 'pola': [pole('lmax', 'λmax =', 'nm', 'kr')]},
   {'tytul': 'Krzywa wzorcowa przy λmax', 'opis': 'Stężenia wzorców: 4, 8, 12, 16, 20 mg/dm³.', 'tabela': {'wiersze': 5, 'kolumny': [{'naglowek': 'Absorbancja A', 'pole': 'A{i}'}, {'naglowek': 'A / c', 'pole': 'k{i}'}]}, 'pola': [pole('a', 'Współczynnik a (średnia z A/c) =', None, 'kr')]},
   {'tytul': 'Próbka', 'pola': [pole('Ax', 'Absorbancja próbki:', None, 'kr'), pole('ck', 'Stężenie w kolbie c =', 'mg/dm³', 'kr'), pole('cp', 'Stężenie w badanym roztworze =', 'mg/dm³', 'kr'), pole('wniosek', 'Wynik (zgodny / niezgodny) z deklaracją:', szer='dl')]}],
  'brudnopis': ['λmax: wybierz długość fali z największą absorbancją w tabeli widma.', '~a — 1 mg/dm³ | A próbki — c mg/dm³', 'Rozcieńczenie: 20 cm³ → 50 cm³, czyli 2,5 raza.', '~20 cm³ badanego roztworu — w 50 cm³ | stężenie w roztworze = 2,5 · c'],
  'kryteria': [
   kr('Absorbancje widma zgodne ze wskazaniami', 'Przepisz sześć wartości z wyświetlacza.', *[liczba(f'W{i}', f'W{i}', 0.0005) for i in range(1, 7)]),
   kr('Poprawnie wybrana λmax', 'Długość fali, przy której absorbancja jest największa.', liczba('lmax', '525', 0.5)),
   *krzywa_kryteria(5, lambda i: 4 * i),
   kr('Stężenie w kolbie i w badanym roztworze, do 0,1', 'c = A / a, potem × 2,5.', liczba('ck', '$Ax/$a', 0.06), liczba('cp', '$ck*2.5', 0.16), miejsca('ck', 1), miejsca('cp', 1), pokaz=('$Ax/$a*2.5', 1, ' mg/dm³')),
   kr('Wniosek spójny z wynikiem (40 ± 2 mg/dm³)', 'Porównaj z deklaracją.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '2-abs($cp-40)+0.000001', 'tak': ['zgodny', 'zgodna'], 'nie': ['niezgodny', 'niezgodna', 'nie zgodny', 'nie jest']}),
  ]},
}
zapisz('16-spektrofotometria-kmno4.json', P)

# ───────────────────────── 17. Spektrofotometria – białko metodą biuretową
P = {
 'id': '17-spektrofotometria-bialko', 'grupa': G_SPEKTRO, 'tytul': 'Białko metodą biuretową – spektrofotometr', 'zrodlo': 'Poziom przewidywany – podstawa programowa 2019', 'metoda': 'Spektrofotometria UV-Vis – białko metodą biuretową (540 nm)', 'czasMinut': 180,
 'protokol': zadanie(
  'Korzystając z zamieszczonej procedury, oznacz stężenie białka całkowitego w próbce metodą biuretową.\nPrzygotuj pięć wzorców albuminy, próbkę i ślepą próbę, dodaj odczynnik biuretowy, odczekaj na rozwinięcie barwy i zmierz absorbancję przy 540 nm.\nOblicz stężenie białka w próbce i oceń, czy mieści się w zakresie wartości prawidłowych dla surowicy: 60–80 g/dm³.\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – odczynnik biuretowy jest żrący (NaOH). Po pracy uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg przygotowania roztworów i pomiarów,\n- dokumentacja pomiarów i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Wzorce\nDo probówek odmierzyć 0,2; 0,4; 0,6; 0,8 i 1,0 cm³ roztworu wzorcowego albuminy 10 g/dm³ i uzupełnić wodą do 1,0 cm³ (zawartość białka: 2, 4, 6, 8, 10 mg).\n2. Próbka i ślepa próba\nPróbkę surowicy rozcieńczyć 10 razy; do probówki odmierzyć 1,0 cm³ rozcieńczenia. Ślepa próba: 1,0 cm³ wody.\n3. Reakcja\nDo każdej probówki dodać 4,0 cm³ odczynnika biuretowego, wymieszać i odczekać 30 minut (fioletowe zabarwienie kompleksu Cu²⁺ z wiązaniami peptydowymi).\n4. Pomiar\nUstawić 540 nm, wyzerować na ślepej próbie, zmierzyć wzorce od najmniejszej zawartości, na końcu próbkę.\nObliczenia\na = średnia z A/m (m – mg białka w probówce). m próbki = A / a [mg w 1 cm³ rozcieńczenia]. Stężenie w surowicy = m · 10 [mg/cm³ = g/dm³], z dokładnością do 0,1.'),
 'kroki': [
  K('wzorce', 'Do probówek odmierzono 0,2–1,0 cm³ wzorca albuminy i uzupełniono wodą do 1,0 cm³.', PIPETA + ';wzorc|albumin|probówk|roztw', 'Odmierz 0,2; 0,4; 0,6; 0,8 i 1,0 cm³ wzorca albuminy do probówek i uzupełnij wodą do 1,0 cm³.', 'Wzorce o znanej zawartości białka tworzą krzywą wzorcową.', 'odmierzam pipetą wzorzec albuminy do pięciu probówek', 'kolba', 'pipetowanie', [], True, wykl='próbk|surowic|ślep'),
  K('probka', 'Rozcieńczono surowicę 10 razy, odmierzono 1,0 cm³ do probówki; przygotowano ślepą próbę z wodą.', PIPETA + '|rozcieńcz;próbk|surowic|ślep', 'Rozcieńcz surowicę 10 razy i odmierz 1,0 cm³ do probówki; ślepa próba – 1,0 cm³ wody.', 'Surowica jest zbyt stężona; ślepa próba zawiera wszystko oprócz białka.', 'rozcieńczam surowicę 10 razy i odmierzam 1 cm3 do probówki, przygotowuję ślepą próbę', 'kolba', 'pipetowanie', ['wzorce'], True, wykl='wzorc|albumin|zeruj|zero'),
  K('biuret', 'Do każdej probówki dodano 4,0 cm³ odczynnika biuretowego, wymieszano i odczekano 30 minut – fioletowe zabarwienie.', 'biuret|odczynnik', 'Dodaj do każdej probówki 4,0 cm³ odczynnika biuretowego, wymieszaj i odczekaj 30 minut.', 'Kompleks Cu²⁺ z wiązaniami peptydowymi tworzy się powoli – pomiar przed czasem zaniży wynik.', 'dodaję odczynnik biuretowy do każdej probówki i odczekuję 30 minut', 'kolba', 'pipetowanie', ['probka'], True, stan={'kolba': 'fioletowy'}),
  SP_fala(540), SP_kuweta(['biuret', 'fala']), SP_slepa(), SP_wzorce_pomiar(), SP_odczyt(),
  *aparat_porzadki(['odczyt']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['odczynnik', 'biuretowy'], 'wskaznik': ['albumina', '10 g/dm³'], 'kartaPo': 'odczyt', 'przyrzad': 'spektrofotometr'},
 'karta': {
  'tytul': 'Karta wyników – białko (metoda biuretowa)',
  'losuj': [{'id': 'a', 'od': 0.0380, 'do': 0.0420}, {'id': 'mx', 'od': 5.6, 'do': 8.4}] +
           [{'id': f'A{i}', 'wzor': f'a*{2*i}', 'szum': 0.003, 'miejsca': 3} for i in (1, 2, 3, 4, 5)] + [{'id': 'Ax', 'wzor': 'a*mx', 'szum': 0.002, 'miejsca': 3}],
  'odczyty': [wysw(f'A{i}', f'Wzorzec {2*i} mg', 3, 'A') for i in (1, 2, 3, 4, 5)] + [wysw('Ax', 'Próbka', 3, 'A'), info('Zakres prawidłowy', '60–80 g/dm³')],
  'sekcje': [
   {'tytul': 'Krzywa wzorcowa (540 nm)', 'opis': 'Zawartość białka we wzorcach: 2, 4, 6, 8, 10 mg.', 'tabela': {'wiersze': 5, 'kolumny': [{'naglowek': 'Absorbancja A', 'pole': 'A{i}'}, {'naglowek': 'A / m', 'pole': 'k{i}'}]}, 'pola': [pole('a', 'Współczynnik a (średnia z A/m) =', None, 'kr')]},
   {'tytul': 'Próbka', 'pola': [pole('Ax', 'Absorbancja próbki:', None, 'kr'), pole('mp', 'Białko w probówce m =', 'mg', 'kr'), pole('cs', 'Stężenie białka w surowicy =', 'g/dm³', 'kr'), pole('wniosek', 'Wynik (w normie / poza normą):', szer='dl')]}],
  'brudnopis': ['~a — 1 mg białka | A próbki — m mg', 'm mg jest w 1 cm³ rozcieńczenia, surowicę rozcieńczono 10 razy:', '~1 cm³ rozcieńczenia — m mg | 1 cm³ surowicy — 10 · m mg', '1 mg/cm³ = 1 g/dm³.'],
  'kryteria': [
   *krzywa_kryteria(5, lambda i: 2 * i),
   kr('Zawartość białka w probówce', 'm = A / a.', liczba('mp', '$Ax/$a', 0.06), pokaz=('$Ax/$a', 2, ' mg')),
   kr('Stężenie w surowicy z dokładnością do 0,1', 'Pomnóż przez 10 (rozcieńczenie).', liczba('cs', '$mp*10', 0.6), miejsca('cs', 1), pokaz=('$mp*10', 1, ' g/dm³')),
   kr('Ocena spójna z wynikiem (60–80 g/dm³)', 'W normie, jeśli wynik mieści się w zakresie 60–80 g/dm³.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '10-abs($cs-70)+0.000001', 'tak': ['w normie', 'mieści', 'miesci', 'prawidłow'], 'nie': ['poza', 'nie mieści', 'nie miesci', 'nieprawidłow', 'nie jest w normie']}),
  ]},
}
zapisz('17-spektrofotometria-bialko.json', P)
print('ok 12-17')

# ═════════════════════════ Badanie wody (środowiskowe) – CHM.04.4 efekty 8–9: wskaźniki jakości wody, ocena według norm
G_WODA = 'Badanie wody (środowiskowe)'
UWAGA_W = 'Zadanie przewidywane: podstawa programowa 2019 (CHM.04.4, efekty 8–9) wymaga analiz fizykochemicznych wody i oceny jej jakości według norm, a stanowisko CKE ma pH-metr i konduktometr. Wartości norm: rozporządzenie Ministra Zdrowia w sprawie jakości wody przeznaczonej do spożycia przez ludzi. Procedura jest typowa, a nie przepisana z arkusza.'

def zad_w(tresc, proc):
    return [{'tytul': 'Zadanie egzaminacyjne', 'tresc': tresc}, {'tytul': 'Procedura', 'tresc': proc}, {'tytul': 'Skąd ten poziom', 'tresc': UWAGA_W}]

def pip_w(id, V, wymaga=None, wykl=None, kolor='bezbarwny', ktora=''):
    return K(id, f'Do kolby stożkowej odmierzono pipetą {V} cm³ badanej wody{ktora}.', PIPETA + f';{V}|wod|próbk', f'Odmierz pipetą {V} cm³ badanej wody do kolby stożkowej 250 cm³{ktora}.', 'Objętość próbki jest w mianowniku wzoru – musi być odmierzona pipetą jednomiarową.', f'odmierzam pipetą {V} cm3 badanej wody do kolby stożkowej', 'kolba', 'pipetowanie', wymaga or [], True, wykl=wykl, stan={'kolba': kolor})

def dod_w(id, opis, slowa, pod, dla, prz, wymaga, kolor=None, wykl=None, anim='pipetowanie'):
    return K(id, opis, slowa, pod, dla, prz, 'kolba', anim, wymaga, True, wykl=wykl, stan={'kolba': kolor} if kolor else None)

def miar_w(id, kolor, opis, pod, dla, prz, wymaga, poziom=0.6):
    return K(id, opis, 'miareczk|titruj|titrac', pod, dla, prz, 'statyw', 'miareczkowanie', wymaga, True, wykl='zestaw|montuj', stan={'kolba': kolor, 'biuretaPoziom': poziom, 'kolbaMiejsce': 'biureta'})

def odczyt_w(id, co, wymaga):
    return K(id, f'Odczytano objętość {co} zużytego do miareczkowania.', 'odczyt|zapis|notuj|sprawdz;objętoś|biuret|wynik|cm3|ml|menisk|zużyt', f'Odczytaj objętość {co} z biurety (dolny menisk).', 'Objętość titranta to dane do obliczeń.', 'odczytuję objętość z biurety', 'statyw', 'odczyt', wymaga, wykl='pęcherz|powietrz|wag|papier|ph')

def powt_w(wymaga, opis='Wykonano drugie oznaczenie z nową porcją wody.'):
    return K('powtorz', opis, 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|dwa razy|dwa oznacz|trzy oznacz|dwukrot|wykonać dwa|wykonać trzy|co najmniej|równoleg|następn', 'Powtórz oznaczenie z nową porcją wody.', 'Wynik to średnia z dwóch zgodnych oznaczeń.', 'powtarzam oznaczenie drugi raz', 'kolba', 'pipetowanie', wymaga, stan={'kolby': 2})

def norma(et, t): return info(et, t)

# ───────────────────────── 18. Twardość ogólna
P = {
 'id': '18-woda-twardosc', 'grupa': G_WODA, 'tytul': 'Twardość ogólna wody', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Kompleksometria – EDTA, czerń eriochromowa T, bufor amonowy pH 10', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz twardość ogólną badanej wody metodą kompleksometryczną.\nWykonaj dwa oznaczenia. Wynik podaj w mmol/dm³, w mg CaCO₃/dm³ oraz w stopniach niemieckich (°n). Oceń, czy woda spełnia wymaganie dla wody do spożycia: 60–500 mg CaCO₃/dm³.\nWyniki, równanie reakcji, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – bufor amonowy dodawaj pod włączonym dygestorium. Po pracy uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.\nOcenie podlegać będą:\n- przebieg oznaczenia (pipetowanie próbki, dodanie buforu i wskaźnika, miareczkowanie do zmiany barwy),\n- dokumentacja wyników i obliczeń – karta wyników,\n- uporządkowane stanowisko pracy.',
  '1. Do kolby stożkowej 250 cm³ odmierzyć pipetą 100 cm³ badanej wody.\n2. Pod dygestorium dodać 5 cm³ buforu amonowego (pH 10) i szczyptę czerni eriochromowej T – roztwór winnoczerwony.\n3. Miareczkować roztworem EDTA o stężeniu 0,02 mol/dm³ do zmiany barwy z winnoczerwonej na niebieską.\n4. Oznaczenie wykonać dwa razy.\nObliczenia\nT = (V · c · 1000) / Vp [mmol/dm³]\n- V – średnia objętość EDTA [cm³]\n- c – stężenie EDTA, 0,02 mol/dm³\n- Vp – objętość próbki, 100 cm³\nT [mg CaCO₃/dm³] = T [mmol/dm³] · 100,09\nT [°n] = T [mmol/dm³] · 5,6\nWyniki z dokładnością do 0,01 mmol/dm³, 1 mg/dm³ i 0,1 °n.'),
 'kroki': [
  pip_w('pipeta', 100, wykl='bufor|czerń|edta'),
  dod_w('bufor', 'Pod dygestorium dodano 5 cm³ buforu amonowego pH 10.', 'bufor|amonow|amoniak', 'Dodaj 5 cm³ buforu amonowego pH 10 – pod włączonym dygestorium.', 'Kompleksy Ca i Mg z EDTA są trwałe w pH ok. 10; amoniak ma drażniące opary.', 'dodaję 5 cm3 buforu amonowego pod dygestorium', ['pipeta'], anim='przelewanie'),
  dod_w('czern', 'Dodano szczyptę czerni eriochromowej T – roztwór winnoczerwony.', 'czerń|czerni|eriochrom|wskaźnik', 'Dodaj szczyptę czerni eriochromowej T.', 'Wskaźnik z jonami Ca²⁺ i Mg²⁺ jest winnoczerwony, wolny – niebieski.', 'dodaję szczyptę czerni eriochromowej T', ['bufor'], kolor='czerwony'),
  *zestaw('EDTA 0,02 mol/dm³'),
  miar_w('miareczkuj', 'niebieski', 'Miareczkowano EDTA do zmiany barwy z winnoczerwonej na niebieską.', 'Miareczkuj roztworem EDTA do zmiany barwy na niebieską.', 'EDTA wiąże Ca²⁺ i Mg²⁺ – gdy zabraknie jonów, wskaźnik wraca do barwy niebieskiej.', 'miareczkuję EDTA do niebieskiej barwy', ['zglos', 'czern']),
  odczyt_w('odczyt', 'EDTA', ['miareczkuj']),
  powt_w(['odczyt']),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', '0,02 mol/dm³'], 'wskaznik': ['czerń', 'eriochromowa T'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – twardość ogólna wody',
  'losuj': [{'id': 'T', 'od': 1.2, 'do': 5.6}] + [{'id': f'v{i}', 'wzor': 'T*100/(0.02*1000)', 'szum': 0.05, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), norma('Wymaganie dla wody do spożycia', '60–500 mg CaCO₃/dm³')],
  'sekcje': [
   {'tytul': 'Wyniki miareczkowania', 'pola': [pole('v1', 'V₁ EDTA =', 'cm³', 'kr'), pole('v2', 'V₂ EDTA =', 'cm³', 'kr'), pole('vsr', 'V średnie =', 'cm³', 'kr')]},
   {'tytul': 'Równanie reakcji', 'opis': 'EDTA zapisz jako H₂Y²⁻ (jon), np. Ca²⁺ + H₂Y²⁻ → …', 'pola': [pole('r1', 'Reakcja jonów wapnia z EDTA:', szer='max')]},
   {'tytul': 'Obliczenia i ocena', 'pola': [pole('tm', 'Twardość ogólna T =', 'mmol/dm³', 'kr'), pole('tc', 'T =', 'mg CaCO₃/dm³', 'kr'), pole('tn', 'T =', '°n', 'kr'), pole('wniosek', 'Woda (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'brudnopis': ['1 mol EDTA wiąże 1 mol jonów Ca²⁺ lub Mg²⁺.'],
  'kryteria': [
   kr('Objętości EDTA zgodne z odczytem', 'Dolny menisk, ±0,05 cm³.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Średnia objętość (wyniki różnią się najwyżej o 0,2 cm³)', 'Średnia z dwóch oznaczeń.', {'typ': 'rozrzut', 'pola': ['v1', 'v2'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2)', 0.026)),
   kr('Równanie reakcji kompleksowania', 'Ca²⁺ + H₂Y²⁻ → CaY²⁻ + 2H⁺', rown('r1', ['ca', 'h2y'], ['cay', '2h'])),
   kr('Twardość w mmol/dm³', 'T = V · 0,02 · 1000 / 100.', liczba('tm', '$vsr*0.02*1000/100', 0.006), pokaz=('$vsr*0.02*1000/100', 2, ' mmol/dm³')),
   kr('Twardość w mg CaCO₃/dm³', 'Pomnóż mmol/dm³ przez 100,09.', liczba('tc', '$tm*100.09', 1.1), pokaz=('$tm*100.09', 0, ' mg/dm³')),
   kr('Twardość w °n', 'Pomnóż mmol/dm³ przez 5,6.', liczba('tn', '$tm*5.6', 0.06), pokaz=('$tm*5.6', 1, ' °n')),
   kr('Ocena spójna z wynikiem (60–500 mg CaCO₃/dm³)', 'Porównaj z zakresem.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min($tc-60,500-$tc)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('18-woda-twardosc.json', P)

# ───────────────────────── 19. Twardość wapniowa i magnezowa
P = {
 'id': '19-woda-wapn-magnez', 'grupa': G_WODA, 'tytul': 'Wapń i magnez w wodzie', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Kompleksometria – twardość ogólna (czerń eriochromowa T) i wapniowa (mureksyd, pH 12)', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz w badanej wodzie twardość ogólną i twardość wapniową, a następnie oblicz zawartość wapnia i magnezu w mg/dm³.\nWykonaj po jednym oznaczeniu każdego rodzaju (próbki po 50 cm³). Oceń, czy zawartość magnezu nie przekracza 125 mg/dm³ (wartość dopuszczalna dla wody do spożycia).\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – NaOH jest żrący, bufor amonowy dodawaj pod dygestorium.\nCzas na wykonanie zadania: 180 minut.',
  '1. Twardość ogólna: do kolby odmierzyć pipetą 50 cm³ wody, dodać 2 cm³ buforu amonowego pH 10 i szczyptę czerni eriochromowej T. Miareczkować EDTA 0,02 mol/dm³ do barwy niebieskiej (V₁).\n2. Twardość wapniowa: do drugiej kolby odmierzyć 50 cm³ wody, dodać 2 cm³ NaOH 2 mol/dm³ (pH ok. 12 – magnez wytrąca się jako Mg(OH)₂) i szczyptę mureksydu. Miareczkować EDTA do zmiany barwy z różowej na fioletową (V₂).\nObliczenia\nCa [mg/dm³] = V₂ · 0,02 · 40,08 · 1000 / 50\nMg [mg/dm³] = (V₁ − V₂) · 0,02 · 24,31 · 1000 / 50\nWyniki z dokładnością do 0,1 mg/dm³.'),
 'kroki': [
  pip_w('pipeta', 50, wykl='bufor|czerń|edta|naoh|mureksyd|drug'),
  dod_w('bufor', 'Pod dygestorium dodano 2 cm³ buforu amonowego pH 10.', 'bufor|amonow|amoniak', 'Dodaj 2 cm³ buforu amonowego pH 10 – pod dygestorium.', 'W pH 10 EDTA wiąże jednocześnie wapń i magnez – to twardość ogólna.', 'dodaję 2 cm3 buforu amonowego pod dygestorium', ['pipeta'], anim='przelewanie'),
  dod_w('czern', 'Dodano czerń eriochromową T – roztwór winnoczerwony.', 'czerń|czerni|eriochrom', 'Dodaj szczyptę czerni eriochromowej T.', 'Czerń eriochromowa T reaguje z Mg²⁺ i Ca²⁺.', 'dodaję szczyptę czerni eriochromowej T', ['bufor'], kolor='czerwony'),
  *zestaw('EDTA 0,02 mol/dm³'),
  miar_w('miareczkuj', 'niebieski', 'Miareczkowano EDTA do barwy niebieskiej (twardość ogólna, V₁).', 'Miareczkuj EDTA do zmiany barwy na niebieską.', 'Niebieska barwa – wszystkie jony Ca²⁺ i Mg²⁺ związane przez EDTA.', 'miareczkuję EDTA do niebieskiej barwy', ['zglos', 'czern'], 0.7),
  odczyt_w('odczyt', 'EDTA (V₁)', ['miareczkuj']),
  K('pipeta2', 'Do drugiej kolby odmierzono pipetą 50 cm³ badanej wody.', PIPETA + '|drug;50|wod|próbk|kolb', 'Odmierz pipetą 50 cm³ wody do drugiej kolby stożkowej.', 'Twardość wapniową oznacza się w osobnej porcji wody.', 'odmierzam pipetą 50 cm3 wody do drugiej kolby', 'kolba', 'pipetowanie', ['odczyt'], True, wykl='bufor|czerń', stan={'kolba': 'bezbarwny', 'kolby': 2}),
  dod_w('naoh', 'Dodano 2 cm³ NaOH 2 mol/dm³ – pH ok. 12, magnez wytrącony jako Mg(OH)₂.', 'naoh|wodorotlen|zasad', 'Dodaj 2 cm³ roztworu NaOH 2 mol/dm³.', 'W pH 12 magnez wytrąca się jako Mg(OH)₂ i EDTA wiąże już tylko wapń.', 'dodaję 2 cm3 NaOH 2 mol/dm3', ['pipeta2'], anim='przelewanie'),
  dod_w('mureksyd', 'Dodano szczyptę mureksydu – roztwór różowy.', 'mureksyd|wskaźnik', 'Dodaj szczyptę mureksydu.', 'Mureksyd z Ca²⁺ jest różowy, wolny (pH 12) – fioletowy.', 'dodaję szczyptę mureksydu', ['naoh'], kolor='rozowy'),
  miar_w('miareczkuj2', 'fioletowy', 'Miareczkowano EDTA do zmiany barwy z różowej na fioletową (twardość wapniowa, V₂).', 'Miareczkuj EDTA do zmiany barwy z różowej na fioletową.', 'Fioletowa barwa – cały wapń związany przez EDTA.', 'miareczkuję drugą próbkę do fioletowej barwy', ['mureksyd'], 0.45),
  odczyt_w('odczyt2', 'EDTA (V₂)', ['miareczkuj2']) | {'id': 'odczyt2'},
  *porzadki(['odczyt2'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', '0,02 mol/dm³'], 'wskaznik': ['mureksyd', 'czerń ET'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – wapń i magnez',
  'losuj': [{'id': 'ca', 'od': 30, 'do': 110}, {'id': 'mg', 'od': 8, 'do': 40}, {'id': 'v2', 'wzor': 'ca*50/(0.02*40.08*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2}, {'id': 'v1', 'wzor': 'v2+mg*50/(0.02*24.31*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2}],
  'odczyty': [biur('v1', 'Biureta – twardość ogólna (V₁)'), biur('v2', 'Biureta – twardość wapniowa (V₂)'), norma('Magnez – wartość dopuszczalna', '125 mg/dm³')],
  'sekcje': [{'tytul': 'Wyniki i obliczenia', 'pola': [pole('v1', 'V₁ (ogólna) =', 'cm³', 'kr'), pole('v2', 'V₂ (wapniowa) =', 'cm³', 'kr'), pole('ca', 'Wapń =', 'mg/dm³', 'kr'), pole('mg', 'Magnez =', 'mg/dm³', 'kr'), pole('wniosek', 'Zawartość magnezu (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'kryteria': [
   kr('Objętości V₁ i V₂ zgodne z odczytem', 'Dolny menisk.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Zawartość wapnia', 'Ca = V₂ · 0,02 · 40,08 · 1000 / 50.', liczba('ca', '$v2*0.02*40.08*1000/50', 0.6), miejsca('ca', 1), pokaz=('$v2*0.02*40.08*1000/50', 1, ' mg/dm³')),
   kr('Zawartość magnezu (z różnicy V₁ − V₂)', 'Mg = (V₁ − V₂) · 0,02 · 24,31 · 1000 / 50.', liczba('mg', '($v1-$v2)*0.02*24.31*1000/50', 0.6), miejsca('mg', 1), pokaz=('($v1-$v2)*0.02*24.31*1000/50', 1, ' mg/dm³')),
   kr('Ocena spójna z wynikiem (Mg ≤ 125 mg/dm³)', 'Porównaj z wartością dopuszczalną.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '125-$mg+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('19-woda-wapn-magnez.json', P)

# ───────────────────────── 20. Zasadowość (P i M) – twardość węglanowa
P = {
 'id': '20-woda-zasadowosc', 'grupa': G_WODA, 'tytul': 'Zasadowość wody', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Alkacymetria – zasadowość wobec fenoloftaleiny (P) i oranżu metylowego (M), HCl 0,1 mol/dm³', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz zasadowość badanej wody wobec fenoloftaleiny (P) i wobec oranżu metylowego (M, zasadowość ogólna). Na podstawie zasadowości ogólnej oblicz twardość węglanową w mg CaCO₃/dm³.\nWykonaj dwa oznaczenia. Wyniki, równanie reakcji i obliczenia zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.',
  '1. Do kolby stożkowej odmierzyć pipetą 100 cm³ badanej wody, dodać 3 krople fenoloftaleiny. Jeśli pojawi się różowe zabarwienie, miareczkować HCl 0,1 mol/dm³ do odbarwienia (Vp). Jeśli roztwór pozostaje bezbarwny – zasadowość P = 0.\n2. Do tej samej próbki dodać 3 krople oranżu metylowego (barwa żółta) i miareczkować HCl do zmiany barwy na cebulkowopomarańczową. Vm – całkowita objętość HCl.\n3. Oznaczenie wykonać dwa razy.\nObliczenia\nZp = Vp · 0,1 · 1000 / 100 [mmol/dm³]\nZm = Vm · 0,1 · 1000 / 100 [mmol/dm³]\nTwardość węglanowa [mg CaCO₃/dm³] = Zm · 50,04\nWyniki z dokładnością do 0,01 mmol/dm³ i 1 mg/dm³.'),
 'kroki': [
  pip_w('pipeta', 100, wykl='fenol|oranż|hcl'),
  dod_w('fenol', 'Dodano 3 krople fenoloftaleiny – roztwór bezbarwny, więc zasadowość P = 0.', 'fenoloft', 'Dodaj 3 krople fenoloftaleiny i sprawdź barwę.', 'Bezbarwny roztwór oznacza pH < 8,3 – brak węglanów i wodorotlenków, P = 0.', 'dodaję 3 krople fenoloftaleiny', ['pipeta']),
  dod_w('oranz', 'Dodano 3 krople oranżu metylowego – roztwór żółty.', 'oranż|metyl', 'Dodaj 3 krople oranżu metylowego.', 'Oranż zmienia barwę w pH ok. 4,3 – wtedy cały HCO₃⁻ jest zobojętniony.', 'dodaję 3 krople oranżu metylowego', ['fenol'], kolor='zolty'),
  *zestaw('HCl 0,1 mol/dm³'),
  miar_w('miareczkuj', 'pomaranczowy', 'Miareczkowano HCl do zmiany barwy z żółtej na cebulkowopomarańczową.', 'Miareczkuj HCl do zmiany barwy z żółtej na cebulkowopomarańczową.', 'HCO₃⁻ + H⁺ → H₂O + CO₂ – zmiana barwy oranżu oznacza koniec reakcji.', 'miareczkuję HCl do zmiany barwy oranżu', ['zglos', 'oranz']),
  odczyt_w('odczyt', 'HCl (Vm)', ['miareczkuj']),
  powt_w(['odczyt']),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['HCl', '0,1 mol/dm³'], 'wskaznik': ['oranż', 'metylowy'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – zasadowość wody',
  'losuj': [{'id': 'Z', 'od': 1.0, 'do': 6.0}] + [{'id': f'v{i}', 'wzor': 'Z*100/(0.1*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [info('Fenoloftaleina', 'roztwór pozostał bezbarwny'), biur('v1', 'Biureta – oznaczenie 1 (Vm)'), biur('v2', 'Biureta – oznaczenie 2 (Vm)')],
  'sekcje': [
   {'tytul': 'Wyniki', 'pola': [pole('zp', 'Zasadowość P =', 'mmol/dm³', 'kr'), pole('v1', 'Vm₁ =', 'cm³', 'kr'), pole('v2', 'Vm₂ =', 'cm³', 'kr'), pole('vsr', 'Vm średnie =', 'cm³', 'kr')]},
   {'tytul': 'Równanie i obliczenia', 'pola': [pole('r1', 'Reakcja wodorowęglanów z HCl (jonowo):', szer='max'), pole('zm', 'Zasadowość ogólna Zm =', 'mmol/dm³', 'kr'), pole('tw', 'Twardość węglanowa =', 'mg CaCO₃/dm³', 'kr')]}],
  'kryteria': [
   kr('Zasadowość P = 0 (fenoloftaleina bezbarwna)', 'Bezbarwny roztwór – Vp = 0, więc P = 0.', liczba('zp', '0', 0.001)),
   kr('Objętości HCl zgodne z odczytem i ich średnia', 'Dolny menisk; średnia z dwóch.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05), liczba('vsr', 'sr($v1,$v2)', 0.026)),
   kr('Równanie reakcji', 'HCO₃⁻ + H⁺ → H₂O + CO₂', rown('r1', ['hco3', 'h'], ['h2o', 'co2'])),
   kr('Zasadowość ogólna', 'Zm = Vm · 0,1 · 1000 / 100.', liczba('zm', '$vsr*0.1*1000/100', 0.006), pokaz=('$vsr*0.1*1000/100', 2, ' mmol/dm³')),
   kr('Twardość węglanowa', 'Zm · 50,04.', liczba('tw', '$zm*50.04', 1.1), pokaz=('$zm*50.04', 0, ' mg CaCO₃/dm³')),
  ]},
}
zapisz('20-woda-zasadowosc.json', P)

# ───────────────────────── 21. Kwasowość
P = {
 'id': '21-woda-kwasowosc', 'grupa': G_WODA, 'tytul': 'Kwasowość wody', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Alkacymetria – kwasowość mineralna (oranż metylowy) i ogólna (fenoloftaleina), NaOH 0,05 mol/dm³', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz kwasowość mineralną i ogólną badanej wody.\nWykonaj dwa oznaczenia kwasowości ogólnej. Wyniki, obliczenia i wniosek zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.',
  '1. Do kolby stożkowej odmierzyć pipetą 100 cm³ badanej wody, dodać 3 krople oranżu metylowego. Barwa żółta oznacza brak kwasowości mineralnej (Km = 0).\n2. Do drugiej porcji 100 cm³ wody dodać 5 kropli fenoloftaleiny i miareczkować NaOH 0,05 mol/dm³ do słabo różowego zabarwienia, utrzymującego się 30 sekund (V).\n3. Oznaczenie kwasowości ogólnej wykonać dwa razy.\nObliczenia\nKo = V · 0,05 · 1000 / 100 [mmol/dm³]\nWynik z dokładnością do 0,01 mmol/dm³.'),
 'kroki': [
  pip_w('pipeta', 100, wykl='fenol|oranż|naoh'),
  dod_w('oranz', 'Dodano oranż metylowy – barwa żółta, kwasowość mineralna Km = 0.', 'oranż|metyl', 'Dodaj 3 krople oranżu metylowego i oceń barwę.', 'Żółta barwa (pH > 4,3) – w wodzie nie ma mocnych kwasów mineralnych.', 'dodaję 3 krople oranżu metylowego', ['pipeta'], kolor='zolty'),
  K('pipeta2', 'Do drugiej kolby odmierzono pipetą 100 cm³ badanej wody.', PIPETA + '|drug;100|wod|próbk|kolb', 'Odmierz pipetą 100 cm³ wody do drugiej kolby stożkowej.', 'Kwasowość ogólną oznacza się w osobnej porcji.', 'odmierzam pipetą 100 cm3 wody do drugiej kolby', 'kolba', 'pipetowanie', ['oranz'], True, wykl='oranż|fenol', stan={'kolba': 'bezbarwny', 'kolby': 2}),
  dod_w('fenol', 'Dodano 5 kropli fenoloftaleiny – roztwór bezbarwny.', 'fenoloft', 'Dodaj 5 kropli fenoloftaleiny.', 'Fenoloftaleina zmienia barwę w pH ok. 8,3 – wtedy zobojętnione są wszystkie kwasy, także CO₂.', 'dodaję 5 kropli fenoloftaleiny', ['pipeta2']),
  *zestaw('NaOH 0,05 mol/dm³'),
  miar_w('miareczkuj', 'rozowy', 'Miareczkowano NaOH do słabo różowej barwy utrzymującej się 30 s.', 'Miareczkuj NaOH do słabo różowej barwy utrzymującej się 30 sekund.', 'CO₂ + OH⁻ → HCO₃⁻ – różowa barwa oznacza nadmiar zasady.', 'miareczkuję NaOH do różowej barwy', ['zglos', 'fenol']),
  odczyt_w('odczyt', 'NaOH', ['miareczkuj']),
  powt_w(['odczyt']),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['NaOH', '0,05 mol/dm³'], 'wskaznik': ['fenoloftaleina', '1%'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – kwasowość wody',
  'losuj': [{'id': 'K', 'od': 0.2, 'do': 1.6}] + [{'id': f'v{i}', 'wzor': 'K*100/(0.05*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)],
  'odczyty': [info('Oranż metylowy', 'barwa żółta'), biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2')],
  'sekcje': [{'tytul': 'Wyniki i obliczenia', 'pola': [pole('km', 'Kwasowość mineralna Km =', 'mmol/dm³', 'kr'), pole('v1', 'V₁ NaOH =', 'cm³', 'kr'), pole('v2', 'V₂ NaOH =', 'cm³', 'kr'), pole('vsr', 'V średnie =', 'cm³', 'kr'), pole('ko', 'Kwasowość ogólna Ko =', 'mmol/dm³', 'kr')]}],
  'kryteria': [
   kr('Kwasowość mineralna = 0 (oranż żółty)', 'Żółta barwa oranżu – brak kwasów mineralnych.', liczba('km', '0', 0.001)),
   kr('Objętości NaOH zgodne z odczytem i średnia', 'Dolny menisk; średnia z dwóch.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05), liczba('vsr', 'sr($v1,$v2)', 0.026)),
   kr('Kwasowość ogólna z dokładnością do 0,01', 'Ko = V · 0,05 · 1000 / 100.', liczba('ko', '$vsr*0.05*1000/100', 0.006), miejsca('ko', 2), pokaz=('$vsr*0.05*1000/100', 2, ' mmol/dm³')),
  ]},
}
zapisz('21-woda-kwasowosc.json', P)

# ───────────────────────── 22. pH i przewodność
P = {
 'id': '22-woda-ph-przewodnosc', 'grupa': G_WODA, 'tytul': 'pH i przewodność wody', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Potencjometria i konduktometria – kalibracja pH-metru, pomiar pH, przewodności i temperatury', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, skalibruj pH-metr, zmierz pH, przewodność elektrolityczną właściwą i temperaturę badanej wody. Oceń jakość wody według wymagań dla wody do spożycia: pH 6,5–9,5; przewodność do 2500 µS/cm.\nWyniki i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp. Po pracy elektrody opłucz wodą destylowaną, mierniki wyłącz i uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.',
  '1. Włączyć miernik. Skalibrować pH-metr buforami pH 7,00 i 4,00 (elektrodę między buforami opłukać wodą destylowaną i osuszyć bibułą).\n2. Do zlewki 100 cm³ odmierzyć ok. 50 cm³ badanej wody. Opłukaną elektrodę zanurzyć w próbce, odczekać do ustalenia wskazania i odczytać pH. Pomiar wykonać trzy razy (wyjmując i ponownie zanurzając elektrodę).\n3. Opłukać elektrodę konduktometryczną, zanurzyć w próbce i odczytać przewodność [µS/cm] oraz temperaturę.\n4. Elektrody opłukać wodą destylowaną, mierniki wyłączyć.\nObliczenia\npH – średnia z trzech pomiarów, z dokładnością do 0,01.'),
 'kroki': [
  K('wlacz', 'Włączono miernik pH/przewodności.', 'włącz|uruchom;miernik|pehametr|ph-metr|phmetr|konduktometr|ph', 'Włącz miernik.', 'Miernik musi się ustabilizować przed kalibracją.', 'włączam pehametr', 'zlewka', 'przycisk', wykl='=wyłącz'),
  K('kalibracja', 'pH-metr skalibrowano buforami pH 7,00 i 4,00, opłukując elektrodę między buforami.', 'kalibr|wzorcuj|skalibr|bufor', 'Skalibruj pH-metr buforami pH 7,00 i 4,00; między buforami opłucz i osusz elektrodę.', 'Bez kalibracji wskazanie pH-metru może być obarczone błędem.', 'kalibruję pehametr buforami pH 7 i 4', 'zlewka', 'siegnij', ['wlacz']),
  K('elektroda1', 'Elektrodę opłukano wodą destylowaną i osuszono bibułą.', 'przemy|opłucz|opłuk|płucz|spłucz|osusz;elektrod', 'Opłucz elektrodę wodą destylowaną i osusz bibułą.', 'Resztki buforu zmieniłyby pH próbki.', 'opłukuję elektrodę wodą destylowaną i osuszam bibułą', 'zlewka', 'siegnij', ['kalibracja'], wykl='konduktometr|przewodn|po pomiar'),
  K('ph', 'Do zlewki odmierzono ok. 50 cm³ wody, zanurzono elektrodę i odczytano pH (trzy pomiary).', 'zmierz|mierz|pomiar|zanurz|odczyt|sprawdz|odmierz;ph|elektrod|pehametr|wod|zlewk', 'Odmierz do zlewki ok. 50 cm³ wody, zanurz elektrodę i odczytaj pH – trzy razy.', 'Kryterium: zanurzył elektrodę w próbce; wynik zapisujesz w karcie.', 'odmierzam 50 cm3 wody do zlewki i mierzę pH', 'zlewka', 'siegnij', ['elektroda1'], wykl='przewodn|konduktometr|kalibr|bufor|opłucz|osusz', stan={'zlewka': 'roztwor'}),
  K('przewodnosc', 'Elektrodę konduktometryczną opłukano, zanurzono w próbce i odczytano przewodność oraz temperaturę.', 'zmierz|mierz|pomiar|zanurz|odczyt|sprawdz;przewodn|konduktometr|µs|us|ms', 'Opłucz elektrodę konduktometryczną, zanurz w próbce i odczytaj przewodność i temperaturę.', 'Przewodność mówi o ilości rozpuszczonych soli w wodzie.', 'mierzę przewodność konduktometrem', 'zlewka', 'siegnij', ['ph']),
  K('elektroda2', 'Elektrody opłukano wodą destylowaną, mierniki wyłączono.', '=wyłącz|=odłącz|przemy|opłucz|opłuk|płucz|spłucz;elektrod|miernik|pehametr|konduktometr', 'Opłucz elektrody wodą destylowaną i wyłącz mierniki.', 'Elektrodę pH przechowuje się w roztworze KCl – nie może wyschnąć.', 'opłukuję elektrody i wyłączam mierniki', 'zlewka', 'siegnij', ['przewodnosc']),
  W('odpady', 'przelewam roztwory do pojemnika na odpady ciekłe', wymaga=['elektroda2']), W('myj', 'myję szkło laboratoryjne'), W('stol', 'wycieram stół', wymaga=['myj']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['bufor', 'pH 7,00'], 'wskaznik': ['bufor', 'pH 4,00'], 'kartaPo': 'przewodnosc', 'phmetr': True},
 'karta': {
  'tytul': 'Karta wyników – pH i przewodność',
  'losuj': [{'id': 'phx', 'od': 6.2, 'do': 8.6}] + [{'id': f'p{i}', 'wzor': 'phx', 'szum': 0.03, 'miejsca': 2} for i in (1, 2, 3)] + [{'id': 'k', 'od': 280, 'do': 2900, 'miejsca': 0}, {'id': 't', 'wybierz': [19.5, 20.1, 20.8, 21.4, 22.0]}],
  'odczyty': [wysw('p1', 'pH-metr – pomiar 1', 2, 'pH'), wysw('p2', 'pH-metr – pomiar 2', 2, 'pH'), wysw('p3', 'pH-metr – pomiar 3', 2, 'pH'), wysw('k', 'Konduktometr', 0, 'µS/cm'), wysw('t', 'Termometr', 1, '°C'), norma('Wymagania', 'pH 6,5–9,5; przewodność ≤ 2500 µS/cm')],
  'sekcje': [{'tytul': 'Wyniki i ocena', 'pola': [pole('p1', 'pH₁ =', None, 'kr'), pole('p2', 'pH₂ =', None, 'kr'), pole('p3', 'pH₃ =', None, 'kr'), pole('psr', 'pH średnie =', None, 'kr'), pole('k', 'Przewodność =', 'µS/cm', 'kr'), pole('t', 'Temperatura =', '°C', 'kr'), pole('oph', 'pH (spełnia / nie spełnia) wymaganie:', szer='dl'), pole('ok', 'Przewodność (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'kryteria': [
   kr('Trzy odczyty pH zgodne ze wskazaniami', 'Przepisz z wyświetlacza.', *[liczba(f'p{i}', f'p{i}', 0.005) for i in (1, 2, 3)]),
   kr('Średnie pH z dokładnością do 0,01', 'Średnia z trzech pomiarów.', liczba('psr', 'sr($p1,$p2,$p3)', 0.006), miejsca('psr', 2), pokaz=('sr($p1,$p2,$p3)', 2, '')),
   kr('Przewodność i temperatura zgodne ze wskazaniami', 'Przepisz z konduktometru.', liczba('k', 'k', 0.5), liczba('t', 't', 0.05)),
   kr('Ocena pH (6,5–9,5)', 'Porównaj średnie pH z zakresem.', {'typ': 'wybor', 'pole': 'oph', 'wzor': 'min($psr-6.5,9.5-$psr)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
   kr('Ocena przewodności (≤ 2500 µS/cm)', 'Porównaj z wartością dopuszczalną.', {'typ': 'wybor', 'pole': 'ok', 'wzor': '2500-$k+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('22-woda-ph-przewodnosc.json', P)

# ───────────────────────── 23. Chlorki w wodzie (Mohr, ślepa próba)
P = {
 'id': '23-woda-chlorki', 'grupa': G_WODA, 'tytul': 'Chlorki w wodzie', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Argentometria – metoda Mohra z próbą ślepą, AgNO₃ 0,05 mol/dm³', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz zawartość chlorków w badanej wodzie metodą Mohra. Wykonaj próbę ślepą i dwa oznaczenia.\nOceń, czy woda spełnia wymaganie dla wody do spożycia: chlorki do 250 mg/dm³.\nWyniki, równanie reakcji, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – AgNO₃ brudzi skórę, chromian(VI) potasu jest toksyczny. Mieszaniny przelej do pojemnika na odpady.\nCzas na wykonanie zadania: 180 minut.',
  '1. Sprawdzić papierkiem wskaźnikowym, czy pH wody mieści się w zakresie 6,5–10 (warunek metody Mohra).\n2. Do kolby stożkowej odmierzyć pipetą 100 cm³ badanej wody, dodać 1 cm³ roztworu K₂CrO₄ 10% i miareczkować AgNO₃ 0,05 mol/dm³ do pierwszego trwałego ceglastego zabarwienia (V). Wykonać dwa oznaczenia.\n3. Próba ślepa: 100 cm³ wody destylowanej z 1 cm³ K₂CrO₄ miareczkować tak samo (V₀).\nObliczenia\nCl⁻ [mg/dm³] = (V − V₀) · 0,05 · 35,45 · 1000 / 100\nWynik z dokładnością do 0,1 mg/dm³.'),
 'kroki': [
  K('papierek', 'Papierkiem wskaźnikowym sprawdzono pH wody – mieści się w zakresie 6,5–10.', 'papier|odczyn|ph', 'Sprawdź papierkiem wskaźnikowym odczyn badanej wody.', 'W odczynie kwasowym chromian przechodzi w dichromian, a w silnie zasadowym strąca się Ag₂O.', 'sprawdzam papierkiem wskaźnikowym odczyn wody', 'zlewka', 'odczyt', [], wykl='miareczk', stan={'zlewka': 'roztwor', 'papierek': 'zielony'}),
  pip_w('pipeta', 100, wymaga=['papierek'], wykl='chromian|k2cro4|ślep|destylowan'),
  dod_w('chromian', 'Dodano 1 cm³ roztworu K₂CrO₄ 10% – roztwór żółty.', 'chromian|k2cro4|chromianu', 'Dodaj 1 cm³ roztworu chromianu(VI) potasu 10%.', 'Po strąceniu AgCl nadmiar Ag⁺ tworzy ceglasty Ag₂CrO₄ – to koniec miareczkowania.', 'dodaję 1 cm3 chromianu potasu', ['pipeta'], kolor='zolty', wykl='ślep|destylowan'),
  *zestaw('AgNO₃ 0,05 mol/dm³'),
  miar_w('miareczkuj', 'ceglasty', 'Miareczkowano AgNO₃ do pierwszego trwałego ceglastego zabarwienia.', 'Miareczkuj AgNO₃ do pierwszej trwałej ceglastej barwy.', 'Najpierw strąca się biały AgCl, potem ceglasty Ag₂CrO₄.', 'miareczkuję azotanem srebra do ceglastej barwy', ['zglos', 'chromian'], 0.7),
  odczyt_w('odczyt', 'AgNO₃', ['miareczkuj']),
  powt_w(['odczyt']),
  K('slepa', 'Wykonano próbę ślepą: 100 cm³ wody destylowanej z K₂CrO₄ miareczkowano do ceglastej barwy (V₀).', 'ślep|destylowan', 'Wykonaj próbę ślepą z 100 cm³ wody destylowanej.', 'Do ceglastej barwy potrzebny jest mały nadmiar AgNO₃ – próbę ślepą odejmuje się od wyniku.', 'wykonuję próbę ślepą z wodą destylowaną', 'kolba', 'miareczkowanie', ['powtorz'], True, stan={'kolba': 'ceglasty'}),
  *porzadki(['slepa'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['AgNO₃', '0,05 mol/dm³'], 'wskaznik': ['K₂CrO₄', '10%'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – chlorki w wodzie',
  'losuj': [{'id': 'cl', 'od': 60, 'do': 320}, {'id': 'v0', 'wybierz': [0.15, 0.2, 0.25]}] + [{'id': f'v{i}', 'wzor': 'v0+cl*100/(0.05*35.45*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2} for i in (1, 2)] + [{'id': 'ph', 'wybierz': [7, 8]}],
  'odczyty': [{'typ': 'papierek', 'id': 'ph', 'etykieta': 'Papierek wskaźnikowy'}, biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), wysw('v0', 'Próba ślepa – zużyte AgNO₃', 2, 'cm³'), norma('Wymaganie', 'chlorki ≤ 250 mg/dm³')],
  'sekcje': [
   {'tytul': 'Wyniki', 'pola': [pole('ph', 'pH wody (papierek) =', None, 'kr'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('vsr', 'V średnie =', 'cm³', 'kr'), pole('v0', 'V₀ (próba ślepa) =', 'cm³', 'kr')]},
   {'tytul': 'Równanie, obliczenia, ocena', 'pola': [pole('r1', 'Reakcja oznaczania (jonowo):', szer='max'), pole('cl', 'Chlorki =', 'mg/dm³', 'kr'), pole('wniosek', 'Woda (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'kryteria': [
   kr('pH z papierka adekwatne do barwy', 'Porównaj barwę ze skalą.', liczba('ph', 'ph', 1)),
   kr('Objętości AgNO₃ i próby ślepej zgodne z odczytem', 'Dolny menisk.', liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05), liczba('v0', 'v0', 0.005), liczba('vsr', 'sr($v1,$v2)', 0.026)),
   kr('Równanie reakcji', 'Ag⁺ + Cl⁻ → AgCl↓', rown('r1', ['ag', 'cl'], ['agcl'])),
   kr('Zawartość chlorków (z odjęciem próby ślepej)', 'Cl⁻ = (V − V₀) · 0,05 · 35,45 · 1000 / 100.', liczba('cl', '($vsr-$v0)*0.05*35.45*1000/100', 0.6), miejsca('cl', 1), pokaz=('($vsr-$v0)*0.05*35.45*1000/100', 1, ' mg/dm³')),
   kr('Ocena spójna z wynikiem (≤ 250 mg/dm³)', 'Porównaj z wymaganiem.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '250-$cl+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('23-woda-chlorki.json', P)

# ───────────────────────── 24. Utlenialność (metoda nadmanganianowa, Kubla)
P = {
 'id': '24-woda-utlenialnosc', 'grupa': G_WODA, 'tytul': 'Utlenialność wody', 'zrodlo': 'Poziom przewidywany – badanie wody', 'metoda': 'Manganometria – utlenialność (metoda Kubla), KMnO₄ 0,002 mol/dm³', 'czasMinut': 180,
 'protokol': zad_w(
  'Korzystając z zamieszczonej procedury, oznacz utlenialność (indeks nadmanganianowy) badanej wody metodą Kubla. Wykonaj oznaczenie i próbę ślepą.\nOceń, czy woda spełnia wymaganie dla wody do spożycia: utlenialność do 5 mg O₂/dm³.\nWyniki, obliczenia i ocenę zapisz w karcie wyników.\nPamiętaj o zasadach bhp – stężony kwas siarkowy, gorące roztwory (rękawice, okulary). Po pracy uporządkuj stanowisko.\nCzas na wykonanie zadania: 180 minut.',
  '1. Do kolby stożkowej odmierzyć pipetą 100 cm³ badanej wody, dodać 5 cm³ H₂SO₄ (1 : 3) i 20 cm³ KMnO₄ 0,002 mol/dm³.\n2. Ogrzać do wrzenia i gotować dokładnie 10 minut.\n3. Do gorącego roztworu dodać 20 cm³ kwasu szczawiowego 0,005 mol/dm³ – roztwór się odbarwi.\n4. Gorący roztwór miareczkować KMnO₄ 0,002 mol/dm³ do słabo różowego zabarwienia (V₁).\n5. Próba ślepa: to samo z 100 cm³ wody destylowanej (V₀).\nObliczenia\nUtlenialność [mg O₂/dm³] = (V₁ − V₀) · 0,08 · 1000 / 100\n(1 cm³ KMnO₄ 0,002 mol/dm³ odpowiada 0,08 mg O₂.) Wynik z dokładnością do 0,1.'),
 'kroki': [
  pip_w('pipeta', 100, wykl='kwas|kmno4|ślep|destylowan|szczaw'),
  dod_w('kwas', 'Dodano 5 cm³ H₂SO₄ (1 : 3).', 'h2so4|siarkow|kwas', 'Dodaj 5 cm³ kwasu siarkowego (1 : 3).', 'KMnO₄ utlenia w środowisku kwasowym – redukuje się do Mn²⁺.', 'dodaję 5 cm3 kwasu siarkowego', ['pipeta'], wykl='szczaw', anim='przelewanie'),
  dod_w('kmno4', 'Dodano 20 cm³ KMnO₄ 0,002 mol/dm³ – roztwór różowy.', 'kmno4|nadmangan|manganian', 'Dodaj pipetą 20 cm³ KMnO₄ 0,002 mol/dm³.', 'Nadmiar KMnO₄ utlenia związki organiczne w wodzie.', 'dodaję 20 cm3 nadmanganianu potasu', ['kwas'], kolor='rozowy', wykl='miareczk'),
  K('gotuj', 'Roztwór ogrzano do wrzenia i gotowano dokładnie 10 minut.', 'ogrzew|ogrzej|gotuj|gotow|wrzen|podgrzew|podgrzej', 'Ogrzej do wrzenia i gotuj dokładnie 10 minut.', 'Czas gotowania jest częścią metody – inny czas da inny wynik.', 'ogrzewam do wrzenia i gotuję 10 minut', 'kolba', 'mieszanie', ['kmno4'], True),
  dod_w('szczaw', 'Do gorącego roztworu dodano 20 cm³ kwasu szczawiowego – roztwór odbarwił się.', 'szczaw|c2h2o4|h2c2o4', 'Do gorącego roztworu dodaj 20 cm³ kwasu szczawiowego 0,005 mol/dm³.', 'Kwas szczawiowy redukuje pozostały KMnO₄; jego nadmiar odmiareczkowuje się KMnO₄.', 'dodaję 20 cm3 kwasu szczawiowego', ['gotuj'], kolor='bezbarwny'),
  *zestaw('KMnO₄ 0,002 mol/dm³'),
  miar_w('miareczkuj', 'rozowy', 'Gorący roztwór miareczkowano KMnO₄ do słabo różowego zabarwienia.', 'Miareczkuj gorący roztwór KMnO₄ do słabo różowej barwy.', 'Różowa barwa – pierwszy nadmiar KMnO₄; KMnO₄ jest sam swoim wskaźnikiem.', 'miareczkuję nadmanganianem do różowej barwy', ['zglos', 'szczaw']),
  odczyt_w('odczyt', 'KMnO₄', ['miareczkuj']),
  K('slepa', 'Wykonano próbę ślepą ze 100 cm³ wody destylowanej (V₀).', 'ślep|destylowan', 'Wykonaj próbę ślepą ze 100 cm³ wody destylowanej, tak samo jak oznaczenie.', 'Próba ślepa uwzględnia KMnO₄ zużyty przez odczynniki i wodę destylowaną.', 'wykonuję próbę ślepą z wodą destylowaną', 'kolba', 'miareczkowanie', ['odczyt'], True, stan={'kolba': 'rozowy'}),
  *porzadki(['slepa'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['KMnO₄', '0,002 mol/dm³'], 'wskaznik': ['kwas', 'szczawiowy'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta wyników – utlenialność wody',
  'losuj': [{'id': 'u', 'od': 1.5, 'do': 7.0}, {'id': 'v0', 'wybierz': [0.3, 0.4, 0.5]}, {'id': 'v1', 'wzor': 'v0+u*100/(0.08*1000)', 'szum': 0.04, 'krok': 0.05, 'miejsca': 2}],
  'odczyty': [biur('v1', 'Biureta – oznaczenie (V₁)'), wysw('v0', 'Próba ślepa – zużyte KMnO₄', 2, 'cm³'), norma('Wymaganie', 'utlenialność ≤ 5 mg O₂/dm³')],
  'sekcje': [{'tytul': 'Wyniki i ocena', 'pola': [pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v0', 'V₀ =', 'cm³', 'kr'), pole('ut', 'Utlenialność =', 'mg O₂/dm³', 'kr'), pole('wniosek', 'Woda (spełnia / nie spełnia) wymaganie:', szer='dl')]}],
  'kryteria': [
   kr('Objętości V₁ i V₀ zgodne z odczytem', 'Dolny menisk.', liczba('v1', 'v1', 0.05), liczba('v0', 'v0', 0.005)),
   kr('Utlenialność z dokładnością do 0,1', '(V₁ − V₀) · 0,08 · 1000 / 100.', liczba('ut', '($v1-$v0)*0.08*1000/100', 0.06), miejsca('ut', 1), pokaz=('($v1-$v0)*0.08*1000/100', 1, ' mg O₂/dm³')),
   kr('Ocena spójna z wynikiem (≤ 5 mg O₂/dm³)', 'Porównaj z wymaganiem.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '5-$ut+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('24-woda-utlenialnosc.json', P)
print('ok woda 18-24')

# ═════════════════════════ Tabele wykazów sprzętu i odczynników – jak w arkuszach CKE, z kryteriami z zasad oceniania
def kol(prefix, n): return [f'{prefix}{i}' for i in range(1, n + 1)]
def wiersze(*prefiksy, n): return [[f'{p}{i}' for p in prefiksy] for i in range(1, n + 1)]
def wz(zawiera, oraz=(), rows=None): return {'typ': 'wiersz', 'wiersze': rows, 'zawiera': list(zawiera), 'oraz': list(oraz)}
def ls(pola, pozycje, mn): return {'typ': 'lista', 'pola': pola, 'pozycje': [p if isinstance(p, list) else [p] for p in pozycje], 'min': mn}
def tab_sprzet(tytul, opis, kolumny, n): return {'tytul': tytul, 'opis': opis, 'wykaz': True, 'tabela': {'wiersze': n, 'kolumny': [{'naglowek': h, 'pole': f'{p}{{i}}'} for h, p in kolumny]}}
ODCZ = [('Nazwa', 'on'), ('Wzór chemiczny', 'ow'), ('Stężenie – jeżeli dotyczy', 'os')]
WIERSZ_O = lambda pre, n: wiersze(pre + 'n', pre + 'w', pre + 's', n=n)

WYKAZY = {}
# 1. Mydło – Tabela 1 (przed dokumentacją)
R1 = wiersze('sm', n=4); P1 = kol('sp', 8); O1 = WIERSZ_O('o', 4)
WYKAZY['01-mydlo-naoh'] = (0, [
  tab_sprzet('Tabela 1. Wykaz sprzętu laboratoryjnego i odczynników chemicznych – sprzęt', 'Sprzęt niezbędny do oznaczenia zawartości wodorotlenku sodu w próbce mydła. Przy sprzęcie miarowym podaj pojemność.', [('Miarowy – należy podać pojemność', 'sm'), ('Pomocniczy', 'sp')], 8),
  tab_sprzet('Tabela 1. Wykaz sprzętu laboratoryjnego i odczynników chemicznych – odczynniki', 'Odczynniki chemiczne i substancje pomocnicze niezbędne do oznaczenia.', [(h, 'o' + p[1]) for h, p in ODCZ], 4)], [
  kr('Sprzęt miarowy: biureta 50 cm³', 'Biureta z pojemnością w kolumnie „Miarowy”.', wz(['biuret'], ['50'], R1)),
  kr('Sprzęt miarowy: cylinder miarowy 100 cm³', 'Cylinder z pojemnością.', wz(['cylind'], ['100'], R1)),
  kr('Sprzęt pomocniczy: waga laboratoryjna', 'Wpisz wagę w kolumnie „Pomocniczy”.', ls(P1, ['wag'], 1)),
  kr('Sprzęt pomocniczy: kolba stożkowa / kolby stożkowe', 'Kolba stożkowa w kolumnie „Pomocniczy”.', ls(P1, [['kolb']], 1)),
  kr('Co najmniej 4 z: zlewka, statyw, łapa, lejek, pipeta wkraplająca, tryskawka, bagietka', 'Dopisz sprzęt pomocniczy do miareczkowania.', ls(P1, ['zlewk', 'statyw', 'łap', 'lejek', ['wkrapla', 'pipeta wkra'], 'tryskawk', 'bagietk'], 4)),
  kr('Odczynnik: kwas solny, HCl, 0,01 mol/dm³', 'Nazwa lub wzór i stężenie w jednym wierszu.', wz(['kwas soln', 'hcl'], ['0.01'], O1)),
  kr('Odczynnik: oranż metylowy, 0,1%', 'Wskaźnik ze stężeniem.', wz(['oranż', 'c14h14n3nao3s'], ['0.1'], O1)),
  kr('Odczynnik: woda destylowana, H₂O', 'Woda też jest odczynnikiem.', wz(['wod', 'h2o'], [], O1)),
 ])
# 2. Ibuprofen – Tabela 2 (po dokumentacji)
PS, WS, PO, WO = kol('ps', 6), kol('ws', 10), WIERSZ_O('qp', 2), WIERSZ_O('qw', 4)
WYKAZY['02-ibuprofen'] = (1, [
  tab_sprzet('Tabela 2. Wykaz sprzętu i odczynników – przygotowanie próbki do badania', 'Dla sprzętu miarowego podaj pojemność; dla odczynników nazwę, wzór i stężenie.', [('Sprzęt', 'ps')], 6),
  tab_sprzet('Tabela 2. – przygotowanie próbki: próbka / odczynniki', '', [(h, 'qp' + p[1]) for h, p in ODCZ], 2),
  tab_sprzet('Tabela 2. – wykonanie oznaczenia: sprzęt', '', [('Sprzęt', 'ws')], 10),
  tab_sprzet('Tabela 2. – wykonanie oznaczenia: odczynniki', '', [(h, 'qw' + p[1]) for h, p in ODCZ], 4),
  {'tytul': 'Tabela 2. – wykaz środków ochrony indywidualnej', 'pola': [pole('soi_oczy', 'Ochrona oczu:', szer='dl'), pole('soi_rece', 'Ochrona rąk:', szer='dl'), pole('soi_cialo', 'Ochrona ciała:', szer='dl')]}], [
  kr('Przygotowanie próbki – co najmniej 3 z: naczynko wagowe / szkiełko zegarkowe, waga, moździerz, tłuczek, łyżeczka', 'Sprzęt do rozcierania i ważenia tabletki.', ls(PS, [['naczynk', 'szkiełk'], 'wag', 'moździerz', ['tłucz', 'pistel'], 'łyżecz'], 3)),
  kr('Wykonanie oznaczenia: waga laboratoryjna', '', ls(WS, ['wag'], 1)),
  kr('Wykonanie oznaczenia: cylinder miarowy 25 cm³', 'Z pojemnością.', wz(['cylind'], ['25'], wiersze('ws', n=10))),
  kr('Wykonanie oznaczenia: biureta 10 cm³', 'Z pojemnością.', wz(['biuret'], ['10'], wiersze('ws', n=10))),
  kr('Wykonanie oznaczenia – co najmniej 6 z: łyżeczka, naczynko/szkiełko, zlewka, kolba stożkowa, lejek, wkraplacz, statyw, łapa, łącznik, bagietka', '', ls(WS, ['łyżecz', ['naczynk', 'szkiełk'], 'zlewk', 'kolb', 'lejek', 'wkrapla', 'statyw', 'łap', 'łącznik', 'bagietk'], 6)),
  kr('Próbka: nurofen forte (400 mg)', 'Nazwa próbki.', wz(['nurofen', 'ibuprofen', 'tablet'], [], PO)),
  kr('Odczynnik: fenoloftaleina, C₂₀H₁₄O₄, 2%', '', wz(['fenoloft', 'c20h14o4'], ['2%'], WO)),
  kr('Odczynnik: wodorotlenek sodu, NaOH, 0,1 mol/dm³', '', wz(['wodorotlen', 'naoh'], ['0.1'], WO)),
  kr('Odczynnik: alkohol etylowy (etanol), C₂H₅OH, 96%', '', wz(['etanol', 'alkohol', 'c2h5oh'], ['96'], WO)),
  kr('Środki ochrony: okulary/gogle, rękawice, fartuch', 'Uzupełnij wykaz środków ochrony indywidualnej.', tekst('soi_oczy', 'okular', 'gogl'), tekst('soi_rece', 'rękawic'), tekst('soi_cialo', 'fartuch', 'odzież')),
 ])
# 6. Winkler – Tabela 1 i 2 (przed dokumentacją)
SM, SP, SM2, SP2, OD = wiersze('sm', n=5), kol('sp', 8), wiersze('sn', n=3), kol('sq', 4), wiersze('od', n=6)
WYKAZY['06-tlen-winkler'] = (0, [
  tab_sprzet('Tabela 1. Wykaz sprzętu – oznaczenie tlenu rozpuszczonego metodą Winklera', 'Sprzęt miarowy podaj z pojemnością.', [('Sprzęt miarowy (z pojemnością)', 'sm'), ('Pozostały sprzęt', 'sp')], 8),
  tab_sprzet('Tabela 1. Wykaz sprzętu – oznaczenie pH badanej wody', '', [('Sprzęt miarowy (z pojemnością)', 'sn'), ('Pozostały sprzęt', 'sq')], 4),
  tab_sprzet('Tabela 2. Wykaz odczynników chemicznych – oznaczenie tlenu rozpuszczonego', 'Nazwa lub wzór sumaryczny / stężenie.', [('Odczynniki (nazwa lub wzór / stężenie)', 'od')], 6)], [
  kr('Sprzęt miarowy: biureta 10 cm³', '', wz(['biuret'], ['10'], SM)),
  kr('Sprzęt miarowy: pipeta jednomiarowa 100 cm³', '', wz(['pipet'], ['100'], SM)),
  kr('Sprzęt miarowy: pipeta 2 cm³', 'Do wprowadzania odczynników pod powierzchnię wody.', wz(['pipet'], ['2'], SM)),
  kr('Sprzęt miarowy: pipeta wielomiarowa 5 cm³', '', wz(['pipet'], ['5'], SM)),
  kr('Pozostały sprzęt: kolba stożkowa', '', ls(kol('sp', 8), ['kolb'], 1)),
  kr('Pozostały sprzęt – co najmniej 3 z: butelka z korkiem na szlif, statyw, łapa, łącznik, gruszka/pompka, termometr', '', ls(kol('sp', 8), ['butelk', 'statyw', 'łap', 'łącznik', ['gruszk', 'pompk'], 'termometr'], 3)),
  kr('pH: cylinder miarowy 50 cm³', '', wz(['cylind'], ['50'], SM2)),
  kr('pH: pehametr z elektrodą', '', ls(kol('sq', 4), [['pehametr', 'ph-metr', 'phmetr', 'miernik'], ['elektrod']], 2)),
  kr('pH: zlewka i tryskawka', '', ls(kol('sq', 4), ['zlewk', 'tryskawk'], 2)),
  kr('Odczynnik: (zasadowy roztwór) jodku potasu, KI', '', wz(['ki', 'jodek', 'jodk'], [], OD)),
  kr('Odczynnik: siarczan(VI) manganu(II), MnSO₄', '', wz(['mnso4', 'siarczan mangan', 'siarczanu mangan', 'mangan'], [], OD)),
  kr('Odczynnik: kwas siarkowy(VI), H₂SO₄ – stężony (95%)', '', wz(['h2so4', 'siarkow'], [], OD)),
  kr('Odczynnik: tiosiarczan sodu, Na₂S₂O₃, 0,0250 mol/dm³', '', wz(['na2s2o3', 'tiosiarczan'], ['0.025'], OD)),
  kr('Odczynnik: skrobia, 0,5%', '', wz(['skrobi', 'c6h10o5'], ['0.5'], OD)),
 ])
# 7. Ocet – Tabela 4 (na końcu)
PR, PT, PW = kol('pr', 5), kol('pt', 12), kol('pw', 10)
WYKAZY['07-ocet'] = (99, [
  tab_sprzet('Tabela 4. Wykaz sprzętu – przygotowanie próbki octu do badań', 'Zapisz nazwy sprzętów i pojemność naczyń miarowych.', [('Sprzęt', 'pr')], 5),
  tab_sprzet('Tabela 4. – oznaczenie metodą miareczkowania potencjometrycznego', '', [('Sprzęt', 'pt')], 12),
  tab_sprzet('Tabela 4. – oznaczenie metodą miareczkowania wobec wskaźnika', '', [('Sprzęt', 'pw')], 10)], [
  kr('Przygotowanie próbki: kolba miarowa 100 cm³', '', wz(['kolb'], ['100'], wiersze('pr', n=5))),
  kr('Przygotowanie próbki: pipeta jednomiarowa 10 cm³', '', wz(['pipet'], ['10'], wiersze('pr', n=5))),
  kr('Przygotowanie próbki – co najmniej 2 z: lejek, zlewka, tryskawka, gruszka, wkraplacz', '', ls(PR, ['lejek', 'zlewk', 'tryskawk', 'gruszk', 'wkrapla'], 2)),
  kr('Potencjometrycznie: pehametr i elektroda', '', ls(PT, [['pehametr', 'ph-metr', 'phmetr'], ['elektrod']], 2)),
  kr('Potencjometrycznie: cylinder 100 cm³ i pipeta jednomiarowa 20 cm³', '', wz(['cylind'], ['100'], wiersze('pt', n=12)), wz(['pipet'], ['20'], wiersze('pt', n=12))),
  kr('Potencjometrycznie: mieszadło magnetyczne', '', ls(PT, ['mieszadł'], 1)),
  kr('Potencjometrycznie: biureta 25 cm³ i co najmniej 4 z: czujnik temperatury, statyw do elektrody, tryskawka, gruszka, lejek, statyw, łapa, łącznik, zlewka', '', wz(['biuret'], ['25'], wiersze('pt', n=12)), ls(PT, ['czujnik', 'statyw', 'tryskawk', 'gruszk', 'lejek', 'łap', 'łącznik', 'zlewk'], 4)),
  kr('Wobec wskaźnika: kolba stożkowa', '', ls(PW, ['kolb'], 1)),
  kr('Wobec wskaźnika: cylinder 50 cm³ i pipeta jednomiarowa 20 cm³', '', wz(['cylind'], ['50'], wiersze('pw', n=10)), wz(['pipet'], ['20'], wiersze('pw', n=10))),
  kr('Wobec wskaźnika: biureta 25 cm³ i co najmniej 3 z: gruszka, lejek, statyw, łapa, łącznik, zlewka, tryskawka, wkraplacz', '', wz(['biuret'], ['25'], wiersze('pw', n=10)), ls(PW, ['gruszk', 'lejek', 'statyw', 'łap', 'łącznik', 'zlewk', 'tryskawk', 'wkrapla'], 3)),
 ])
# 8. Fosfor – Tabela 1 (przed dokumentacją)
A_M, A_P, B_M, B_P, C_M, C_P = kol('am', 3), kol('ap', 10), kol('bm', 2), kol('bp', 3), kol('cm', 4), kol('cp', 8)
OD8 = [[f'od{i}'] for i in range(1, 7)]
WYKAZY['08-fosfor'] = (0, [
  tab_sprzet('Tabela 1. Wykaz sprzętu i odczynników – przygotowanie próbki do badań', 'Sprzęt miarowy podaj wraz z pojemnością.', [('Sprzęt miarowy (z pojemnością)', 'am'), ('Sprzęt pomocniczy', 'ap')], 10),
  tab_sprzet('Tabela 1. – badanie odczynu', '', [('Sprzęt miarowy (z pojemnością)', 'bm'), ('Sprzęt pomocniczy', 'bp')], 3),
  tab_sprzet('Tabela 1. – wykonanie oznaczenia zawartości fosforu', '', [('Sprzęt miarowy (z pojemnością)', 'cm'), ('Sprzęt pomocniczy', 'cp')], 8),
  tab_sprzet('Tabela 1. – odczynniki i substancje pomocnicze', 'Nazwa i stężenie – jeżeli dotyczy.', [('Odczynnik (nazwa, stężenie)', 'od')], 6)], [
  kr('Przygotowanie: kolba miarowa 250 cm³ i cylinder 250 cm³', '', wz(['kolb'], ['250'], [[x] for x in A_M]), wz(['cylind'], ['250'], [[x] for x in A_M])),
  kr('Przygotowanie – co najmniej 6 sprzętów pomocniczych, w tym waga i mieszadło magnetyczne', 'Np. waga, łyżeczka, zestaw do sączenia, moździerz, naczynko wagowe, mieszadło, zlewki, szkiełko zegarkowe, lejek, bagietka, tryskawka.', ls(A_P, ['wag', 'łyżecz', ['sącz', 'pierścień'], 'moździerz', 'naczynk', 'mieszadł', 'zlewk', 'szkiełk', 'lejek', 'bagietk', 'tryskawk'], 6), ls(A_P, ['wag', 'mieszadł'], 2)),
  kr('Badanie odczynu: cylinder 25 cm³ i zlewka', '', wz(['cylind'], ['25'], [[x] for x in B_M]), ls(B_P, ['zlewk'], 1)),
  kr('Wykonanie oznaczenia: pipeta jednomiarowa 50 cm³, cylinder 250 cm³, biureta 25 cm³', '', wz(['pipet'], ['50'], [[x] for x in C_M]), wz(['cylind'], ['250'], [[x] for x in C_M]), wz(['biuret'], ['25'], [[x] for x in C_M])),
  kr('Wykonanie oznaczenia – co najmniej 4 z: zlewki, mieszadło, statyw, łapa, gruszka/pompka, lejek, tryskawka', '', ls(C_P, ['zlewk', 'mieszadł', 'statyw', 'łap', ['gruszk', 'pompk'], 'lejek', 'tryskawk'], 4)),
  kr('Odczynnik: wodorotlenek sodu 0,1 mol/dm³ i 0,5 mol/dm³', '', wz(['wodorotlen', 'naoh'], ['0.1'], OD8), wz(['wodorotlen', 'naoh'], ['0.5'], OD8)),
  kr('Odczynnik: oranż metylowy', '', wz(['oranż'], [], OD8)),
  kr('Odczynnik: fenoloftaleina', '', wz(['fenoloft'], [], OD8)),
  kr('Odczynnik: chlorek wapnia, CaCl₂, 30%', '', wz(['chlorek wap', 'cacl2'], ['30'], OD8)),
 ])
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    if d['id'] not in WYKAZY: continue
    gdzie, sekcje, kryteria = WYKAZY[d['id']]
    k = d['karta']
    k['sekcje'] = [s for s in k['sekcje'] if not s.get('wykaz') and not s['tytul'].startswith('Tabela 2. –') and 'Tabela 4. –' not in s['tytul'] and 'Tabela 1. –' not in s['tytul']]
    k['sekcje'][gdzie:gdzie] = sekcje
    k['kryteria'] = [c for c in k['kryteria'] if not c.get('wykaz')] + [dict(c, wykaz=True) for c in kryteria]
    zapisz(plik, d)
# nazwy tabel jak w arkuszach CKE
TYTULY = {
 '01-mydlo-naoh': {'Wyniki oznaczenia zawartości NaOH': 'Tabela 2. Dokumentacja z przeprowadzonych badań analitycznych – oznaczenie NaOH', 'Wyniki badania odczynu': 'Tabela 2. – badanie odczynu', 'Równanie reakcji podczas miareczkowania': 'Tabela 3. Równanie reakcji chemicznej'},
 '04-tlenek-cynku': {'Wyniki miareczkowania': 'Tabela 1. Dokumentacja z oznaczania zawartości tlenku cynku w próbce pasty cynkowej – wyniki miareczkowania', 'Dane do obliczeń': 'Tabela 1. – dane do obliczeń', 'Obliczenia i ocena': 'Tabela 1. – obliczenia i ocena'},
 '05-nacl-mohr': {'Część A': 'Tabela 1. Dokumentacja z wykonania oznaczenia zawartości soli – część A', 'Część B': 'Tabela 1. – część B: wyniki badań analitycznych'},
 '06-tlen-winkler': {'Tabela 3. Dokumentacja z badań': 'Tabela 3. Dokumentacja z przeprowadzonych badań analitycznych', 'Tabela 4. Ocena wody': 'Tabela 4. Ocena badanej próbki wody na podstawie uzyskanych wyników i norm'},
 '08-fosfor': {'Tabela 2. Dokumentacja z badań': 'Tabela 2. Dokumentacja z przeprowadzonych badań analitycznych', 'Tabela 3. Obliczenia zawartości fosforu': 'Tabela 3. Dokumentacja z obliczeń zawartości fosforu'},
}
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    if d['id'] in TYTULY:
        for s in d['karta']['sekcje']: s['tytul'] = TYTULY[d['id']].get(s['tytul'], s['tytul'])
        zapisz(plik, d)
print('ok wykazy')

# Wykaz sprzętu i odczynników (Tabela 1) także w zadaniach przewidywanych – tak jak w arkuszach CKE.
# miarowe: (rdzeń, pojemność); pomocnicze: rdzenie (synonimy jako lista); odczynniki: (synonimy, stężenie lub '')
PRZEW = {
 '09-refraktometria': ([], ['refraktometr', ['bagietk'], ['bibuł'], 'zlewk', 'wag', 'tryskawk'], [(['sacharoz', 'cukier'], ''), (['wod', 'h2o'], '')]),
 '10-polarymetria': ([('pipet', '25'), ('kolb', '100')], ['polarymetr', 'rurk', 'zlewk', 'lejek', 'tryskawk', ['gruszk', 'pompk']], [(['wod', 'h2o'], '')]),
 '11-spektrofotometria': ([('pipet', '25'), ('kolb', '50')], ['spektrofotometr', 'kuwet', 'zlewk', 'tryskawk', ['gruszk', 'pompk']], [(['żelaz', 'fe'], '50'), (['kwas soln', 'hcl'], '2'), (['rodan', 'kscn', 'tiocyjan'], '10')]),
 '12-refraktometria-bialko': ([('pipet', '20'), ('kolb', '25')], ['refraktometr', 'bagietk', ['bibuł'], 'zlewk', ['gruszk', 'pompk']], [(['albumin', 'białk'], '10'), (['wod', 'h2o'], '')]),
 '13-refraktometria-identyfikacja': ([], ['refraktometr', 'bagietk', ['bibuł'], ['dygestor', 'wyciąg'], 'termometr'], [(['etanol', 'alkohol', 'c2h5oh'], '')]),
 '14-polarymetria-glukoza': ([], ['polarymetr', 'rurk', 'zlewk', 'wkrapla', 'tryskawk'], [(['amoniak', 'nh3'], '')]),
 '15-polarymetria-identyfikacja': ([('kolb', '100')], ['polarymetr', 'rurk', 'wag', ['łyżecz', 'naczynk'], 'lejek'], [(['wod', 'h2o'], '')]),
 '16-spektrofotometria-kmno4': ([('pipet', '20'), ('kolb', '50')], ['spektrofotometr', 'kuwet', 'zlewk', ['gruszk', 'pompk']], [(['kmno4', 'nadmangan', 'manganian'], '100')]),
 '17-spektrofotometria-bialko': ([('pipet', '1')], ['spektrofotometr', 'kuwet', 'probówk', 'statyw'], [(['albumin', 'białk'], '10'), (['odczynnik biuret', 'biuretow'], '')]),
 '18-woda-twardosc': ([('pipet', '100'), ('biuret', '25')], ['kolb', 'statyw', 'łap', 'lejek', 'zlewk', 'łyżecz', ['dygestor', 'wyciąg']], [(['edta', 'wersenian'], '0.02'), (['bufor', 'amonow'], '10'), (['czerń', 'eriochrom'], '')]),
 '19-woda-wapn-magnez': ([('pipet', '50'), ('biuret', '25')], ['kolb', 'statyw', 'łap', 'lejek', 'zlewk', 'łyżecz'], [(['edta', 'wersenian'], '0.02'), (['bufor', 'amonow'], '10'), (['czerń', 'eriochrom'], ''), (['naoh', 'wodorotlen'], '2'), (['mureksyd'], '')]),
 '20-woda-zasadowosc': ([('pipet', '100'), ('biuret', '25')], ['kolb', 'statyw', 'łap', 'lejek', 'zlewk'], [(['hcl', 'kwas soln'], '0.1'), (['fenoloft'], ''), (['oranż'], '')]),
 '21-woda-kwasowosc': ([('pipet', '100'), ('biuret', '25')], ['kolb', 'statyw', 'łap', 'lejek', 'zlewk'], [(['naoh', 'wodorotlen'], '0.05'), (['fenoloft'], ''), (['oranż'], '')]),
 '22-woda-ph-przewodnosc': ([('cylind', '50')], [['pehametr', 'ph-metr', 'phmetr', 'miernik'], 'elektrod', 'konduktometr', ['termometr', 'czujnik'], 'zlewk', 'tryskawk'], [(['bufor'], '4'), (['bufor'], '7')]),
 '23-woda-chlorki': ([('pipet', '100'), ('biuret', '25')], ['kolb', 'statyw', 'łap', 'lejek', 'zlewk', ['papier']], [(['agno3', 'azotan srebr', 'azotan(v) srebr'], '0.05'), (['k2cro4', 'chromian'], '10')]),
 '24-woda-utlenialnosc': ([('pipet', '100'), ('pipet', '20'), ('biuret', '25')], ['kolb', ['płyt', 'łaźni', 'palnik'], 'statyw', 'łap', 'zlewk'], [(['kmno4', 'nadmangan', 'manganian'], '0.002'), (['h2so4', 'siarkow'], ''), (['szczaw', 'c2h2o4', 'h2c2o4'], '0.005')]),
}
NAZWA_MIAR = {'pipet': 'pipeta jednomiarowa', 'kolb': 'kolba miarowa', 'biuret': 'biureta', 'cylind': 'cylinder miarowy'}
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    if d['id'] not in PRZEW or not d.get('karta'): continue
    miar, pom, odcz = PRZEW[d['id']]
    nm, npo, no = max(3, len(miar) + 1), len(pom) + 2, len(odcz) + 1
    SMr, SPk, ODr = wiersze('wm', n=nm), kol('wp', npo), WIERSZ_O('wo', no)
    sekcje = [
      tab_sprzet('Tabela 1. Wykaz sprzętu laboratoryjnego – sprzęt', 'Sprzęt niezbędny do wykonania oznaczenia. Przy sprzęcie miarowym podaj pojemność.', [('Miarowy – należy podać pojemność', 'wm'), ('Pomocniczy / aparatura', 'wp')], max(nm, npo)),
      tab_sprzet('Tabela 1. Wykaz odczynników chemicznych', 'Nazwa, wzór chemiczny i stężenie – jeżeli dotyczy.', [(h, 'wo' + p[1]) for h, p in ODCZ], no)]
    kryt = [kr(f'Sprzęt miarowy: {NAZWA_MIAR[r]} {c} cm³', 'Sprzęt miarowy wpisz razem z pojemnością.', wz([r], [c], SMr)) for r, c in miar]
    mn = max(2, len(pom) - 1)
    kryt.append(kr(f'Sprzęt pomocniczy i aparatura – co najmniej {mn} pozycji', 'Wypisz przyrząd, na którym mierzysz, i sprzęt pomocniczy.', ls(kol('wp', max(nm, npo)), pom, mn)))
    for syn, st in odcz:
        kryt.append(kr(f'Odczynnik: {syn[0]}' + (f', {st.replace(".", ",")}' if st else ''), 'Nazwa lub wzór' + (' i stężenie' if st else '') + ' w jednym wierszu.', wz(syn, [st] if st else [], ODr)))
    k = d['karta']
    k['sekcje'] = [s for s in k['sekcje'] if not s.get('wykaz')]
    k['sekcje'][0:0] = sekcje
    k['kryteria'] = [c for c in k['kryteria'] if not c.get('wykaz')] + [dict(c, wykaz=True) for c in kryt]
    zad = d['protokol'][0]
    zdanie = 'W tabeli 1 karty wyników sporządź wykaz sprzętu laboratoryjnego (sprzęt miarowy z pojemnością) i odczynników chemicznych niezbędnych do wykonania oznaczenia.'
    if zdanie not in zad['tresc']:
        zad['tresc'] = zad['tresc'].replace('\n', '\n' + zdanie + '\n', 1)
    zapisz(plik, d)
print('ok wykazy przewidywane')

# ───────────────────────── 25. Woda utleniona – CHM.04 styczeń 2026, zadanie 02 (z arkusza CKE)
P = {
 'id': '25-woda-utleniona', 'tytul': 'Nadtlenek wodoru w wodzie utlenionej', 'zrodlo': 'CHM.04 – styczeń 2026, zadanie 02', 'metoda': 'Manganometria (KMnO₄ 0,02 mol/dm³) + ocena jakości preparatu', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonych w arkuszu egzaminacyjnym procedur wykonaj ocenę jakości preparatu Woda utleniona oraz oznaczenie zawartości nadtlenku wodoru w tym preparacie.\nZmontuj zestaw do miareczkowania, napełnij biuretę titrantem.\nZgłoś Przewodniczącemu Zespołu Nadzorującego (ZN) przez podniesienie ręki, gotowość do oceny przygotowanego zestawu do miareczkowania.\nObserwacje i wnioski dotyczące jakości preparatu zapisz w tabeli 1.\nWyniki badań analitycznych i obliczenia zawartości nadtlenku wodoru w preparacie zapisz w tabeli 2.\nZ przygotowanego na stanowisku zestawu wybierz sprzęt laboratoryjny i odczynniki chemiczne niezbędne do przeprowadzenia badań analitycznych - uzupełnij tabelę 3.\nPodczas wykonywania oznaczeń pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko po zakończeniu pracy, rozmontuj zestaw do miareczkowania. Mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niezużyte odczynniki, próbkę do badań i wodę destylowaną pozostaw na stanowisku.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będzie 5 rezultatów:\n- ocena jakości preparatu – tabela 1,\n- zmontowany zestaw do miareczkowania,\n- dokumentacja z przeprowadzonego oznaczenia zawartości nadtlenku wodoru w preparacie – tabela 2,\n- wykaz sprzętu laboratoryjnego i odczynników chemicznych – tabela 3,\n- uporządkowane stanowisko po zakończeniu pracy\noraz przebieg wykonania oceny jakości preparatu Woda utleniona i oznaczenia zawartości nadtlenku wodoru w preparacie.'},
  {'tytul': 'Procedura oceny jakości preparatu Woda utleniona', 'tresc': '1. Postać\nBezbarwna, przezroczysta ciecz.\n2. Tożsamość – potwierdzenie obecności nadtlenku wodoru\nDo probówki odmierzyć 2 cm³ preparatu, dodać 0,5 cm³ roztworu kwasu siarkowego(VI) o stężeniu 0,1 mol/dm³, a następnie 0,5 cm³ roztworu manganianu(VII) potasu o stężeniu 0,02 mol/dm³. W czasie kilku sekund roztwór odbarwia się, co świadczy o obecności nadtlenku wodoru w preparacie.'},
  {'tytul': 'Procedura', 'tresc': 'Oznaczenie zawartości nadtlenku wodoru w preparacie Woda utleniona\nOdważyć 10 g preparatu z dokładnością 0,001 g, przenieść ilościowo do kolby miarowej o pojemności 100 cm³, uzupełnić wodą destylowaną do kreski i wymieszać. Odmierzyć 10 cm³ powstałego roztworu do kolby stożkowej, dodać 20 cm³ roztworu kwasu siarkowego(VI) o stężeniu 1 mol/dm³ i natychmiast miareczkować roztworem manganianu(VII) potasu o stężeniu 0,02 mol/dm³ do trwałej zmiany zabarwienia na różowy kolor, utrzymującej się co najmniej 1 minutę. Oznaczenie wykonać trzykrotnie.\nZa wynik miareczkowania należy przyjąć średnią arytmetyczną z co najmniej dwóch wyników oznaczeń, nieróżniących się między sobą o więcej niż 0,2 cm³ użytego do miareczkowania titranta.\nObliczenie wyników\nCW = C · V · 0,085 · W · 100% / Vp\n- C – stężenie titranta [mol/dm³]\n- V – średnia objętość zużytego titranta [cm³]\n- W – współmierność kolby z pipetą (10)\n- Vp – objętość próbki użytej do miareczkowania [cm³]\nZgodnie z normą zawartość procentowa nadtlenku wodoru (CW) w preparacie wynosi od 2,5% do 3,5%.\nWnioski\nOtrzymany wynik procentowej zawartości nadtlenku wodoru porównać z podaną normą i na tej podstawie ocenić zgodność preparatu Woda utleniona z normą.'},
  {'tytul': 'Wyciąg z karty charakterystyki', 'tresc': 'Kwas siarkowy(VI) 0,1 mol/dm³ – nie jest sklasyfikowany jako niebezpieczny. Okulary ochronne, rękawice nitrylowe, ubranie ochronne.\nKwas siarkowy(VI) 1 mol/dm³ – UWAGA. H315 Działa drażniąco na skórę. H319 Działa drażniąco na oczy. Okulary ochronne lub osłona twarzy, rękawice nitrylowe, ubranie ochronne.\nManganian(VII) potasu 0,02 mol/dm³ – H411 Działa toksycznie na organizmy wodne, powodując długotrwałe skutki. Okulary, rękawice, ubranie ochronne.'}],
 'kroki': [
  K('postac', 'Oceniono postać preparatu: bezbarwna, przezroczysta ciecz.', 'ocen|sprawdz|ogląd|obejrz|opisz|postać|wygląd;postać|wygląd|barw|przezrocz|preparat|ciecz', 'Oceń postać preparatu – barwę i przezroczystość.', 'Postać to pierwszy punkt oceny jakości preparatu (tabela 1).', 'oceniam postać preparatu – bezbarwna przezroczysta ciecz', 'zlewka', 'siegnij', [], wykl='probówk|kmno4|manganian'),
  K('tozsamosc', 'W probówce: 2 cm³ preparatu + 0,5 cm³ H₂SO₄ 0,1 mol/dm³ + 0,5 cm³ KMnO₄ 0,02 mol/dm³ – roztwór odbarwił się w kilka sekund.', 'probówk|tożsamoś|odbarw|potwierdz;preparat|h2so4|kwas|kmno4|manganian|nadtlen|2 cm', 'Do probówki odmierz 2 cm³ preparatu, dodaj 0,5 cm³ H₂SO₄ 0,1 mol/dm³ i 0,5 cm³ KMnO₄ 0,02 mol/dm³ – obserwuj odbarwienie.', '2MnO₄⁻ + 5H₂O₂ + 6H⁺ → 2Mn²⁺ + 5O₂ + 8H₂O – fioletowy MnO₄⁻ odbarwia się, co potwierdza obecność H₂O₂.', 'do probówki odmierzam 2 cm3 preparatu, dodaję kwas siarkowy i manganian potasu', 'probowki', 'pipetowanie', [], True, stan={'probowki': '#f1f0f5'}),
  WAGA_ON(),
  K('odwaz', 'Odważono ok. 10 g preparatu z dokładnością 0,001 g.', 'odważ|naważ|zważ|ważę|waż;preparat|10|próbk|wod|utlenion', 'Odważ ok. 10 g preparatu z dokładnością do 0,001 g.', 'Masa odważki to dana do tabeli 2.', 'odważam 10 g preparatu', 'waga', 'wazenie', ['waga'], True, wykl='kmno4|probówk', stan={'kolba': 'bezbarwny'}),
  K('miarowa', 'Odważkę przeniesiono ilościowo do kolby miarowej 100 cm³, uzupełniono wodą do kreski i wymieszano.', 'przenieś|przenoś|przelej|przelew|uzupełn|dopełn;miarow|kresk|100', 'Przenieś ilościowo odważkę do kolby miarowej 100 cm³, uzupełnij wodą destylowaną do kreski i wymieszaj.', 'Współmierność W = 10: do miareczkowania bierzesz 10 cm³ ze 100 cm³.', 'przenoszę odważkę do kolby miarowej 100 cm3 i uzupełniam do kreski', 'miarowa', 'przelewanie', ['odwaz']),
  *zestaw('KMnO₄ 0,02 mol/dm³'),
  K('pipeta', 'Do kolby stożkowej odmierzono pipetą 10 cm³ roztworu z kolby miarowej.', PIPETA + ';10|roztw|próbk|kolb', 'Odmierz pipetą 10 cm³ roztworu z kolby miarowej do kolby stożkowej.', 'Vp = 10 cm³ – objętość próbki do wzoru.', 'odmierzam pipetą 10 cm3 roztworu do kolby stożkowej', 'kolba', 'pipetowanie', ['miarowa'], True, wykl='probówk|2 cm|20 cm|h2so4|kwas|kresk|uzupełn|odważ', stan={'kolba': 'bezbarwny'}),
  K('kwas', 'Dodano 20 cm³ H₂SO₄ 1 mol/dm³ (cylinder miarowy).', 'h2so4|kwas|siarkow', 'Dodaj cylindrem 20 cm³ kwasu siarkowego(VI) 1 mol/dm³.', 'Manganian(VII) utlenia w środowisku kwasowym – redukuje się do bezbarwnego Mn²⁺.', 'dodaję 20 cm3 kwasu siarkowego 1 mol/dm3', 'kolba', 'przelewanie', ['pipeta'], True, wykl='probówk|0.5|0,5'),
  K('miareczkuj', 'Natychmiast miareczkowano KMnO₄ do trwałego różowego zabarwienia, utrzymującego się co najmniej 1 minutę.', 'miareczk|titruj|titrac', 'Natychmiast miareczkuj KMnO₄ do trwałej różowej barwy utrzymującej się co najmniej 1 minutę.', 'KMnO₄ jest sam swoim wskaźnikiem – pierwszy nadmiar barwi roztwór na różowo.', 'miareczkuję manganianem potasu do trwałej różowej barwy', 'statyw', 'miareczkowanie', ['zglos', 'kwas'], True, wykl='zestaw|montuj|powtórz|drug|trzec|kolejn|jeszcze|ponown', stan={'kolba': 'rozowy', 'biuretaPoziom': 0.55, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['miareczkuj']),
  K('powtorz', 'Oznaczenie wykonano trzykrotnie.', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|trzec|trzykrot|3 razy|trzy razy|dwa razy|równoleg|następn', 'Powtórz oznaczenie – razem trzy miareczkowania.', 'Za wynik przyjmuje się średnią z co najmniej dwóch zgodnych oznaczeń.', 'powtarzam oznaczenie jeszcze dwa razy', 'kolba', 'pipetowanie', ['odczyt'], True, stan={'kolby': 3}),
  *porzadki(['powtorz']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['KMnO₄', '0,02 mol/dm³'], 'wskaznik': ['H₂SO₄', '1 mol/dm³'], 'masaWagi': 'm', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'wyposazenie': ['miarowa', 'probowki'], 'arkuszNr': 2},
 'karta': {
  'tytul': 'Karta – woda utleniona (zadanie 02)',
  'losuj': [{'id': 'cw', 'od': 2.2, 'do': 3.8}, {'id': 'm', 'od': 9.95, 'do': 10.05, 'miejsca': 3}] + [{'id': f'v{i}', 'wzor': 'cw*10/(0.02*0.085*10*100)', 'szum': 0.06, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [waga('m', 'Waga – odważka preparatu', 3), biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), biur('v3', 'Biureta – oznaczenie 3'), info('Tożsamość', 'roztwór w probówce odbarwił się w ciągu kilku sekund'), info('Norma', 'CW od 2,5% do 3,5%')],
  'sekcje': [
   {'tytul': 'Tabela 1. Ocena jakości preparatu', 'pola': [pole('postac', 'Postać:', szer='max'), pole('obs', 'Tożsamość – obserwacje:', szer='max'), pole('toz', 'Wniosek (Stwierdzam obecność / Nie stwierdzam obecności) … nadtlenku wodoru w badanym preparacie:', szer='dl')]},
   {'tytul': 'Tabela 2. Dokumentacja z przeprowadzonego oznaczenia zawartości nadtlenku wodoru w preparacie', 'opis': 'Masa z dokładnością do 0,001 g; średnia do 0,01 cm³; wynik do 0,1%.', 'pola': [pole('m', 'Masa odważonego preparatu m =', 'g', 'kr'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('v3', 'V₃ =', 'cm³', 'kr'), pole('vsr', 'Średnia arytmetyczna V =', 'cm³', 'kr'), pole('cw', 'Zawartość nadtlenku wodoru w badanym preparacie wynosi:', '%', 'kr'), pole('wniosek', 'Badany preparat (spełnia wymagania normy / nie spełnia wymagań normy) pod względem zawartości nadtlenku wodoru:', szer='dl')]},
   tab_sprzet('Tabela 3. Wykaz sprzętu – ocena jakości preparatu', 'W przypadku sprzętu miarowego zapisz pojemność.', [('Sprzęt laboratoryjny', 'jq')], 5),
   tab_sprzet('Tabela 3. Wykaz sprzętu – oznaczenie zawartości nadtlenku wodoru', 'W przypadku sprzętu miarowego zapisz pojemność.', [('Sprzęt laboratoryjny', 'oz')], 12),
   tab_sprzet('Tabela 3. Odczynniki chemiczne (nazwa, wzór, stężenie)', '', [(h, 'r' + p[1]) for h, p in ODCZ], 5)],
  'kryteria': [
   kr('Postać: bezbarwna, przezroczysta ciecz', 'Opisz barwę i przejrzystość.', tekst('postac', 'bezbarw'), tekst('postac', 'przezrocz', 'klarown', 'przejrzyst')),
   kr('Tożsamość – obserwacja: roztwór odbarwił się', 'Co stało się z barwą KMnO₄?', tekst('obs', 'odbarw', 'bezbarw', 'zanik')),
   kr('Wniosek: stwierdzam obecność nadtlenku wodoru', 'Odbarwienie potwierdza H₂O₂.', {'typ': 'wybor', 'pole': 'toz', 'wzor': '1', 'tak': ['stwierdzam obecno'], 'nie': ['nie stwierdzam']}),
   kr('Masa odważki z dokładnością do 0,001 g', 'Przepisz z wagi – trzy miejsca po przecinku.', liczba('m', 'm', 0.0005), miejsca('m', 3)),
   kr('Trzy objętości titranta zgodne z odczytem', 'Dolny menisk… dla KMnO₄ (ciemny roztwór) odczytuj górny menisk.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('Średnia z co najmniej dwóch wyników różniących się najwyżej o 0,2 cm³, do 0,01', 'Średnia arytmetyczna.', {'typ': 'rozrzut', 'pola': ['v1', 'v2', 'v3'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2,$v3)', 0.011), miejsca('vsr', 2), pokaz=('sr($v1,$v2,$v3)', 2, ' cm³')),
   kr('Zawartość nadtlenku wodoru z dokładnością do 0,1%', 'CW = 0,02 · V · 0,085 · 10 · 100% / 10.', liczba('cw', '0.02*$vsr*0.085*10*100/10', 0.06), miejsca('cw', 1), pokaz=('0.02*$vsr*0.085*10*100/10', 1, '%')),
   kr('Wniosek spójny z wynikiem (norma 2,5–3,5%)', 'Porównaj CW z normą.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min($cw-2.5,3.5-$cw)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
   kr('Wykaz – ocena jakości: probówka i sprzęt do odmierzania (pipeta / cylinder)', 'Wpisz sprzęt do próby tożsamości.', ls(kol('jq', 5), ['probówk', ['pipet', 'cylind', 'wkrapla']], 2)),
   kr('Wykaz – oznaczenie: kolba miarowa 100 cm³ i pipeta jednomiarowa 10 cm³', 'Sprzęt miarowy z pojemnością.', wz(['kolb'], ['100'], wiersze('oz', n=12)), wz(['pipet'], ['10'], wiersze('oz', n=12))),
   kr('Wykaz – oznaczenie: biureta i cylinder miarowy (20 cm³ kwasu)', 'Sprzęt miarowy z pojemnością.', ls(kol('oz', 12), ['biuret', 'cylind'], 2)),
   kr('Wykaz – oznaczenie: co najmniej 4 z: waga, naczynko wagowe, kolba stożkowa, statyw, łapa, lejek, tryskawka, zlewka', '', ls(kol('oz', 12), ['wag', 'naczynk', 'kolb', 'statyw', 'łap', 'lejek', 'tryskawk', 'zlewk'], 4)),
   kr('Odczynnik: kwas siarkowy(VI) 0,1 mol/dm³ i 1 mol/dm³', '', wz(['h2so4', 'siarkow'], ['0.1'], WIERSZ_O('r', 5)), wz(['h2so4', 'siarkow'], ['1 mol', '1mol'][:1], WIERSZ_O('r', 5))),
   kr('Odczynnik: manganian(VII) potasu, KMnO₄, 0,02 mol/dm³', '', wz(['kmno4', 'manganian', 'nadmanganian'], ['0.02'], WIERSZ_O('r', 5))),
   kr('Odczynnik: woda destylowana', '', wz(['wod', 'h2o'], [], WIERSZ_O('r', 5))),
  ]},
}
zapisz('25-woda-utleniona.json', P)
print('ok 25')

# ───────────────────────── 26. Wapń w Calcium musującym – CHM.04 styczeń 2024, zadanie 02 (z arkusza CKE)
P = {
 'id': '26-calcium', 'tytul': 'Wapń w tabletce Calcium musującym', 'zrodlo': 'CHM.04 – styczeń 2024, zadanie 02', 'metoda': 'Kompleksometria – EDTA, mureksyd, pH 12–13', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Zgodnie z zamieszczoną w arkuszu egzaminacyjnym procedurą wykonaj oznaczenie zawartości wapnia w preparacie farmaceutycznym - tabletce Calcium musującym.\nW Tabeli 1. sporządź dokumentację z przeprowadzonych badań. Zapisz otrzymane wyniki analizy, oblicz zawartość wapnia w preparacie farmaceutycznym w mg oraz zawartość procentową wapnia w jednej tabletce. Porównaj otrzymane wyniki z danymi producenta i zapisz wnioski wynikające z przeprowadzonych badań.\nSporządź wykaz sprzętu laboratoryjnego oraz wykaz odczynników chemicznych niezbędnych do przeprowadzenia badań – uzupełnij Tabelę 2. i Tabelę 3.\nPamiętaj o przestrzeganiu zasad dobrej praktyki laboratoryjnej, ergonomii i organizacji pracy oraz przepisów bhp, p.poż i ochrony środowiska. Uporządkuj stanowisko po zakończeniu prac.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut\nOcenie podlegać będą 4 rezultaty:\n- Dokumentacja z przeprowadzonych badań – Tabela 1.,\n- Wykaz sprzętu laboratoryjnego – Tabela 2.,\n- Wykaz odczynników chemicznych – Tabela 3.,\n- uporządkowane stanowisko po zakończeniu pracy\noraz przebieg przygotowania próbki do badań oraz wykonania oznaczenia zawartości wapnia w Calcium musującym.'},
  {'tytul': 'Procedura', 'tresc': 'Do oznaczania wapnia stosuje się metodę miareczkowania kompleksometrycznego roztworem EDTA (wersenianu disodu). Oznaczenie to można prowadzić w obecności soli magnezu, lecz wtedy należy prowadzić je w środowisku wysokiego pH, tak aby cały magnez wytrącił się w postaci wodorotlenku (pH od 12 do 13). Jako wskaźnik stosuje się mureksyd, który zmienia zabarwienie z różowego na fioletowy.\nPrzygotowanie próbki do badań\nJedną tabletkę Calcium musującego zważyć w naczynku wagowym i umieścić w zlewce o pojemności 150 – 200 cm³. Dodać 100 cm³ wody destylowanej i odczekać aż tabletka się rozpuści. Następnie roztwór przenieść ilościowo do kolby miarowej o pojemności 200 cm³, dopełnić wodą destylowaną do kreski, zamknąć korkiem i wymieszać.\nWykonanie oznaczenia\nDo kolby stożkowej odmierzyć 20 cm³ roztworu z przygotowanej próbki do badań. Roztwór w kolbie zalkalizować do pH 13 dodając, małymi porcjami roztworu NaOH o stężeniu 1 mol/dm³ (sprawdzić papierkiem wskaźnikowym). Dodać szczyptę mureksydu, wymieszać i miareczkować roztworem EDTA o stężeniu 0,02 mol/dm³ do zmiany barwy z różowej na fioletową.\nOznaczenie wykonać co najmniej trzy razy.\nZa wynik miareczkowania należy przyjąć średnią arytmetyczną (VEDTA) co najmniej dwóch równoległych oznaczeń, nieróżniących się między sobą o więcej niż 0,2 cm³ użytego do miareczkowania roztworu.\nObliczanie wyników\nm = VEDTA · CEDTA · 40 · 10\n- VEDTA – średnia objętość EDTA zużytego do miareczkowania [cm³]\n- CEDTA – stężenie molowe EDTA [mol/dm³]\n- 40 – masa molowa wapnia [g/mol]\n- 10 – współmierność kolby miarowej z pipetą\nObliczyć zawartość procentową wapnia w tabletce Calcium.\nInterpretacja wyników\nNa podstawie uzyskanych wyników oceń, czy zawartość wapnia w jednej tabletce jest zgodna z wartością podaną przez producenta.\nUporządkowanie stanowiska pracy\nPo zakończeniu prac należy uporządkować stanowisko. Rozmontować i uporządkować zestaw do miareczkowania. Mieszaniny poreakcyjne przelać do pojemnika na odpady ciekłe. Niezużyte roztwory, próbkę do badań i wodę destylowaną pozostawić na stanowisku.'},
  {'tytul': 'Wyciąg z kart charakterystyk', 'tresc': 'Wodorotlenek sodu NaOH, roztwór 1 mol/dm³ – NIEBEZPIECZEŃSTWO. H290 Może powodować korozję metali. H314 Powoduje poważne oparzenia skóry oraz uszkodzenia oczu. Gogle lub szczelne okulary, rękawice nitrylowe, odzież ochronna.\nMureksyd C₈H₈N₆O₆, substancja stała – nie jest sklasyfikowany jako niebezpieczny.\nEDTA (wersenian disodu) C₁₀H₁₄N₂O₈Na₂, roztwór 0,02 mol/dm³ – nie jest sklasyfikowany jako niebezpieczny.\nDane producenta (na opakowaniu na stanowisku): 300 mg wapnia w jednej tabletce.'}],
 'kroki': [
  WAGA_ON(),
  K('waz', 'Tabletkę zważono w naczynku wagowym.', 'zważ|odważ|ważę|waż;tablet|calcium|naczynk|próbk', 'Zważ tabletkę Calcium w naczynku wagowym.', 'Masa tabletki mt jest potrzebna do zawartości procentowej.', 'ważę tabletkę calcium w naczynku wagowym', 'waga', 'wazenie', ['waga'], True, stan={'zlewka': 'roztwor'}),
  K('rozpusc', 'Tabletkę umieszczono w zlewce, dodano 100 cm³ wody destylowanej i odczekano do rozpuszczenia.', 'rozpuść|rozpuszcz|odczek|wrzuć|umieść|dodaj|wlej|nalej;wod|tablet|zlewk|100', 'Umieść tabletkę w zlewce, dodaj 100 cm³ wody i odczekaj, aż się rozpuści.', 'Tabletka musująca rozpuszcza się z wydzieleniem CO₂ – trzeba poczekać do końca.', 'umieszczam tabletkę w zlewce, dodaję 100 cm3 wody i odczekuję aż się rozpuści', 'zlewka', 'przelewanie', ['waz'], True, wykl='miarow|kresk'),
  K('miarowa', 'Roztwór przeniesiono ilościowo do kolby miarowej 200 cm³, dopełniono do kreski, zamknięto korkiem i wymieszano.', 'przenieś|przenoś|przelej|przelew|dopełn|uzupełn;miarow|kresk|200', 'Przenieś ilościowo roztwór do kolby miarowej 200 cm³, dopełnij do kreski, zamknij korkiem i wymieszaj.', 'Współmierność 10: do miareczkowania bierzesz 20 cm³ z 200 cm³.', 'przenoszę roztwór do kolby miarowej 200 cm3 i dopełniam do kreski', 'miarowa', 'przelewanie', ['rozpusc']),
  *zestaw('EDTA 0,02 mol/dm³'),
  K('pipeta', 'Do kolby stożkowej odmierzono 20 cm³ roztworu próbki.', PIPETA + ';20|roztw|próbk', 'Odmierz pipetą 20 cm³ roztworu z kolby miarowej do kolby stożkowej.', '20 cm³ z 200 cm³ – współmierność 10.', 'odmierzam pipetą 20 cm3 roztworu do kolby stożkowej', 'kolba', 'pipetowanie', ['miarowa'], True, wykl='kresk|dopełn|uzupełn|naoh|mureksyd|200|przenoś|przenieś|przelej', stan={'kolba': 'bezbarwny'}),
  K('naoh', 'Roztwór zalkalizowano NaOH 1 mol/dm³ małymi porcjami do pH 13 (sprawdzono papierkiem wskaźnikowym).', 'naoh|wodorotlen|alkaliz|zalkaliz|ph 13', 'Dodawaj małymi porcjami NaOH 1 mol/dm³ do pH 13 – sprawdzaj papierkiem wskaźnikowym.', 'W pH 12–13 magnez wytrąca się jako Mg(OH)₂ i EDTA wiąże już tylko wapń.', 'alkalizuję roztwór NaOH do pH 13 sprawdzając papierkiem', 'kolba', 'pipetowanie', ['pipeta'], True),
  K('mureksyd', 'Dodano szczyptę mureksydu i wymieszano – roztwór różowy.', 'mureksyd|wskaźnik', 'Dodaj szczyptę mureksydu i wymieszaj.', 'Mureksyd z jonami Ca²⁺ jest różowy, wolny (pH 13) – fioletowy.', 'dodaję szczyptę mureksydu i mieszam', 'kolba', 'pipetowanie', ['naoh'], True, stan={'kolba': 'rozowy'}),
  K('miareczkuj', 'Miareczkowano EDTA do zmiany barwy z różowej na fioletową.', 'miareczk|titruj|titrac', 'Miareczkuj EDTA do zmiany barwy z różowej na fioletową.', 'Ca²⁺ + H₂Y²⁻ → CaY²⁻ + 2H⁺ – fiolet oznacza, że cały wapń jest związany.', 'miareczkuję EDTA do fioletowej barwy', 'statyw', 'miareczkowanie', ['zglos', 'mureksyd'], True, wykl='zestaw|montuj|powtórz|drug|trzec|kolejn|jeszcze|ponown', stan={'kolba': 'fioletowy', 'biuretaPoziom': 0.3, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['miareczkuj']),
  K('powtorz', 'Oznaczenie wykonano co najmniej trzy razy.', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|trzec|trzykrot|3 razy|trzy razy|co najmniej|równoleg|następn', 'Powtórz oznaczenie – razem co najmniej trzy miareczkowania.', 'Wynik to średnia z co najmniej dwóch zgodnych oznaczeń.', 'powtarzam oznaczenie jeszcze dwa razy', 'kolba', 'pipetowanie', ['odczyt'], True, stan={'kolby': 3}),
  *porzadki(['powtorz']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', '0,02 mol/dm³'], 'wskaznik': ['mureksyd', 'C₈H₈N₆O₆'], 'masaWagi': 'mt', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'wyposazenie': ['miarowa']},
 'karta': {
  'tytul': 'Karta – wapń w Calcium (zadanie 02)',
  'losuj': [{'id': 'ca', 'od': 272, 'do': 328}, {'id': 'mt', 'od': 3950, 'do': 4100, 'miejsca': 0}] + [{'id': f'v{i}', 'wzor': 'ca/(0.02*40*10)', 'szum': 0.06, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [wysw('mt', 'Waga – masa tabletki', 0, 'mg'), biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), biur('v3', 'Biureta – oznaczenie 3'), info('Opakowanie', 'wapń: 300 mg w jednej tabletce')],
  'sekcje': [
   {'tytul': 'Tabela 1. Dokumentacja z przeprowadzonych badań', 'pola': [pole('mt', '1. Masa tabletki mt =', 'mg', 'kr'), pole('v1', '2. Oznaczenie 1. V₁ =', 'cm³', 'kr'), pole('v2', 'Oznaczenie 2. V₂ =', 'cm³', 'kr'), pole('v3', 'Oznaczenie 3. V₃ =', 'cm³', 'kr'), pole('vsr', 'Średnia (wyniki różniące się najwyżej o 0,2 cm³) VEDTA =', 'cm³', 'kr'), pole('m', '3. Zawartość wapnia w tabletce Calcium (do całości):', 'mg', 'kr'), pole('proc', '4. Zawartość procentowa wapnia w tabletce (do 0,1):', '%', 'kr'), pole('dekl', '5. Zawartość wapnia deklarowana przez producenta:', 'mg', 'kr'), pole('wynik', 'Zawartość wapnia w tabletce – wynik analizy:', 'mg', 'kr'), pole('wniosek', 'Wniosek (zgodna / niezgodna z deklaracją producenta):', szer='max')]},
   tab_sprzet('Tabela 2. Wykaz sprzętu – przygotowanie próbki do badań', 'Zapisz nazwy sprzętów i pojemność naczyń miarowych.', [('Sprzęt', 'gp')], 6),
   tab_sprzet('Tabela 2. Wykaz sprzętu – wykonanie oznaczenia zawartości wapnia', '', [('Sprzęt', 'go')], 10),
   {'tytul': 'Tabela 3. Wykaz odczynników chemicznych', 'pola': [pole('t_n', '1. Titrant – nazwa:', szer='dl'), pole('t_w', 'wzór sumaryczny:', szer='sr'), pole('t_s', 'stężenie roztworu:', szer='kr'), pole('w_n', '2. Wskaźnik – nazwa:', szer='dl'), pole('w_w', 'wzór sumaryczny:', szer='sr'), pole('a_n', '3. Alkalizacja próbki – nazwa:', szer='dl'), pole('a_w', 'wzór sumaryczny:', szer='sr'), pole('a_s', 'stężenie roztworu:', szer='kr')]}],
  'kryteria': [
   kr('Masa tabletki zgodna z odczytem', 'Przepisz z wagi.', liczba('mt', 'mt', 0.5)),
   kr('Trzy objętości EDTA zgodne z odczytem', 'Dolny menisk.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('Średnia z co najmniej dwóch wyników różniących się najwyżej o 0,2 cm³', 'Średnia arytmetyczna.', {'typ': 'rozrzut', 'pola': ['v1', 'v2', 'v3'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2,$v3)', 0.011), pokaz=('sr($v1,$v2,$v3)', 2, ' cm³')),
   kr('Zawartość wapnia w tabletce, do całości', 'm = VEDTA · 0,02 · 40 · 10.', liczba('m', '$vsr*0.02*40*10', 0.6), miejsca('m', 0), pokaz=('$vsr*0.02*40*10', 0, ' mg')),
   kr('Zawartość procentowa wapnia, do 0,1', '% = m / mt · 100.', liczba('proc', '$m/$mt*100', 0.06), miejsca('proc', 1), pokaz=('$m/$mt*100', 1, '%')),
   kr('Dane producenta i wynik analizy przepisane', 'Producent: 300 mg; wynik – Twoja zawartość wapnia.', liczba('dekl', '300', 0.5), liczba('wynik', '$m', 0.6)),
   kr('Wniosek spójny z wynikiem (przyjęte ±10% od 300 mg)', 'Porównaj wynik z deklaracją.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': '30-abs($m-300)+0.000001', 'tak': ['zgodn'], 'nie': ['niezgodn', 'nie jest zgodn', 'nie zgodn']}),
   kr('Przygotowanie próbki: kolba miarowa 200 cm³', '', wz(['kolb'], ['200'], wiersze('gp', n=6))),
   kr('Przygotowanie próbki – co najmniej 3 z: waga, naczynko wagowe, zlewka 150–200 cm³, lejek, tryskawka, bagietka', '', ls(kol('gp', 6), ['wag', 'naczynk', 'zlewk', 'lejek', 'tryskawk', 'bagietk'], 3)),
   kr('Oznaczenie: pipeta jednomiarowa 20 cm³ i biureta', '', wz(['pipet'], ['20'], wiersze('go', n=10)), ls(kol('go', 10), ['biuret'], 1)),
   kr('Oznaczenie – co najmniej 4 z: kolba stożkowa, statyw, łapa, lejek, gruszka, łyżeczka, papierek wskaźnikowy, zlewka, tryskawka', '', ls(kol('go', 10), ['kolb', 'statyw', 'łap', 'lejek', ['gruszk', 'pompk'], 'łyżecz', 'papier', 'zlewk', 'tryskawk'], 4)),
   kr('Titrant: EDTA (wersenian disodu), C₁₀H₁₄N₂O₈Na₂, 0,02 mol/dm³', '', tekst('t_n', 'edta', 'wersenian'), liczba('t_s', '0.02', 0.0001)),
   kr('Wskaźnik: mureksyd, C₈H₈N₆O₆', '', tekst('w_n', 'mureksyd')),
   kr('Alkalizacja: wodorotlenek sodu, NaOH, 1 mol/dm³', '', tekst('a_n', 'wodorotlen', 'naoh'), tekst('a_w', 'naoh'), liczba('a_s', '1', 0.0001)),
  ]},
}
zapisz('26-calcium.json', P)

# ───────────────────────── 27. Roztwór wzorcowy CuSO₄ i λmax – CHM.04 czerwiec 2025, zadanie 02 (z arkusza CKE)
LAMBDY_CU = [790, 800, 810, 820, 830]
P = {
 'id': '27-cuso4-widmo', 'tytul': 'Roztwór wzorcowy CuSO₄ i λmax', 'zrodlo': 'CHM.04 – czerwiec 2025, zadanie 02', 'metoda': 'Spektrofotometria – roztwór wzorcowy, widmo A(λ), analityczna długość fali', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonych w arkuszu egzaminacyjnym procedur oraz z materiałów i sprzętu przygotowanych na stanowisku, przygotuj roztwór wzorcowy CuSO₄ oraz wykonaj serię pomiarów spektrofotometrycznych roztworu wzorcowego.\nZgłoś Przewodniczącemu Zespołu Nadzorującego przez podniesienie ręki gotowość do oceny wykonania pomiarów spektrofotometrycznych dla roztworu wzorcowego CuSO₄.\nW tabeli 1 zapisz obliczenia niezbędne do przygotowania 50 cm³ roztworu wzorcowego CuSO₄ o stężeniu 0,1 mol/dm³ oraz otrzymane wyniki z przeprowadzonych badań analitycznych.\nNa podstawie otrzymanych wyników sporządź wykres zależności absorbancji (A) od długości fali (λ) roztworu wzorcowego. Odczytaj z wykresu wartość analitycznej długości fali (λmax).\nSporządź wykaz sprzętu laboratoryjnego i odczynników chemicznych niezbędnych do przygotowania roztworu wzorcowego CuSO₄ oraz wykonania pomiarów spektrofotometrycznych – uzupełnij tabelę 2.\nPodczas wykonywania oznaczenia pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko po zakończeniu pracy. Mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niezużyte odczynniki i wodę destylowaną pozostaw na stanowisku.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będą 4 rezultaty:\n- dokumentacja z przygotowania roztworu wzorcowego CuSO₄ oraz z przeprowadzonych badań analitycznych - tabela 1,\n- wykres zależności absorbancji (A) od długości fali (λ) roztworu wzorcowego CuSO₄,\n- wykaz sprzętu laboratoryjnego i odczynników chemicznych - tabela 2,\n- uporządkowane stanowisko po zakończeniu pracy\noraz przebieg sporządzenia roztworu wzorcowego CuSO₄ i wykonania pomiarów absorbancji.'},
  {'tytul': 'Procedura', 'tresc': 'Procedura sporządzenia roztworu wzorcowego CuSO₄\nW celu przygotowania roztworu o stężeniu 0,1 mol/dm³ odważyć obliczoną ilość CuSO₄·5H₂O z dokładnością do 0,01 g i przenieść ilościowo do kolby miarowej o pojemności 50 cm³, uzupełnić wodą destylowaną do kreski i dokładnie wymieszać.\nProcedura wyznaczenia analitycznej długości fali (λmax) dla roztworu wzorcowego CuSO₄\n1. Wykonanie pomiarów spektrofotometrycznych\nUwaga: Spektrofotometr jest włączony i skalibrowany.\nUstawić odpowiednią długość fali i postępować zgodnie z instrukcją obsługi oraz zasadami pomiarów spektrofotometrycznych.\nOdczytać wartości absorbancji (A) dla roztworu wzorcowego wobec wody destylowanej (próba ślepa) dla długości fali światła: 790 nm, 800 nm, 810 nm, 820 nm, 830 nm. Wyniki pomiarów zapisać w Tabeli 1. Przy każdej zmianie długości fali należy wyzerować spektrofotometr.\nPo zakończeniu pomiarów przepłukać kuwetę wodą destylowaną i wyzerować spektrofotometr.\nUwaga. Na potrzeby egzaminu nie wyłączać spektrofotometru.\n2. Sporządzenie wykresu zależności absorbancji od długości fali światła\nKorzystając z danych zawartych w Tabeli 1, sporządzić wykres zależności absorbancji (A) od długości fali światła (λ) dla roztworu wzorcowego CuSO₄.\n3. Wyznaczenie analitycznej długości fali (λmax)\nNa wykresie zaznaczyć analityczną długość fali (λmax), dla której występuje maksimum absorbancji. Odczytać z wykresu wartość długości fali λmax. Uzupełnić wniosek pod wykresem.'},
  {'tytul': 'Wyciąg z karty charakterystyki', 'tresc': 'Siarczan(VI) miedzi(II) – woda (1/5), CuSO₄·5H₂O cz.d.a. – NIEBEZPIECZEŃSTWO.\nH302 Działa szkodliwie po połknięciu. H318 Powoduje poważne uszkodzenia oczu. H400 / H410 Działa bardzo toksycznie na organizmy wodne.\nGogle ochronne / szczelne okulary ochronne, rękawice nitrylowe, odzież ochronna.\nMasa molowa CuSO₄·5H₂O: 249,68 g/mol.'}],
 'kroki': [
  WAGA_ON(),
  K('odwaz', 'Odważono 1,25 g CuSO₄·5H₂O z dokładnością do 0,01 g.', 'odważ|naważ|zważ|ważę|waż;cuso4|siarczan|miedz|1.25|1,25|sól|substancj|obliczon', 'Odważ obliczoną masę CuSO₄·5H₂O (1,25 g) z dokładnością do 0,01 g.', 'm = c · V · M = 0,1 · 0,05 · 249,68 = 1,25 g.', 'odważam 1,25 g siarczanu miedzi', 'waga', 'wazenie', ['waga'], True, stan={'zlewka': 'niebieski'}),
  K('miarowa', 'Odważkę przeniesiono ilościowo do kolby miarowej 50 cm³, uzupełniono do kreski i dokładnie wymieszano.', 'przenieś|przenoś|przesyp|przelej|przelew|uzupełn|dopełn|rozpuść|rozpuszcz;miarow|kresk|50', 'Przenieś ilościowo odważkę do kolby miarowej 50 cm³, uzupełnij wodą do kreski i wymieszaj.', 'Dokładne stężenie wzorca wymaga przeniesienia ilościowego i dopełnienia do kreski.', 'przenoszę odważkę do kolby miarowej 50 cm3 i uzupełniam do kreski', 'miarowa', 'przelewanie', ['odwaz']),
  K('kuweta', 'Kuwetę (trzymaną za matowe ścianki) przepłukano roztworem wzorcowym, napełniono do ¾ i wytarto.', 'kuwet|matow', 'Przepłucz kuwetę roztworem wzorcowym, napełnij do ¾ i wytrzyj; trzymaj za matowe ścianki.', 'Krople i odciski na ściankach zawyżają absorbancję.', 'przepłukuję kuwetę roztworem wzorcowym i napełniam do trzech czwartych', 'rurka', 'przelewanie', ['miarowa'], True, wykl='po pomiar|na koniec|wod', stan={'kuweta': True}),
  K('pomiary', 'Przy 790, 800, 810, 820 i 830 nm zerowano przyrząd na wodzie destylowanej i odczytano absorbancję wzorca.', 'mierz|zmierz|pomiar|odczyt|ustaw|zeruj|wyzer;absorb|fal|nm|790|widm|wzorc|spektrofot', 'Dla każdej długości fali (790–830 nm) wyzeruj spektrofotometr na wodzie destylowanej i odczytaj absorbancję wzorca.', 'Przy każdej zmianie długości fali trzeba zerować – próba ślepa ma inną absorbancję przy każdej λ.', 'przy każdej długości fali zeruję na wodzie i odczytuję absorbancję', 'przyrzad', 'siegnij', ['kuweta'], wykl='kuwet|przepłuk|napełn'),
  K('zglos', 'Zgłoszono gotowość do oceny wykonania pomiarów spektrofotometrycznych.', 'zgłoś|zgłasz|podnieś|podnos|gotowoś', 'Zgłoś przez podniesienie ręki gotowość do oceny pomiarów.', 'Pomiary ocenia się bezpośrednio po zgłoszeniu.', 'zgłaszam gotowość do oceny pomiarów', 'stol', 'reka', ['pomiary']),
  K('plucz', 'Po pomiarach kuwetę przepłukano wodą destylowaną i wyzerowano spektrofotometr (bez wyłączania).', 'przepłuk|przepłucz|płucz|opłucz|zeruj|wyzer;kuwet|wod|spektrofot|po pomiar', 'Przepłucz kuwetę wodą destylowaną i wyzeruj spektrofotometr – nie wyłączaj go.', 'Na potrzeby egzaminu spektrofotometr zostaje włączony.', 'przepłukuję kuwetę wodą destylowaną i zeruję spektrofotometr', 'przyrzad', 'siegnij', ['zglos'], wykl='wzorc|napełn'),
  W('odpady', 'przelewam roztwory do pojemnika na odpady ciekłe', wymaga=['plucz']), W('myj', 'myję szkło laboratoryjne'), W('wylacz_wage', 'wyłączam wagę', wymaga=['plucz']), W('stol', 'wycieram stół', wymaga=['myj', 'wylacz_wage']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['CuSO₄·5H₂O', 'cz.d.a.'], 'wskaznik': ['woda', 'destylowana'], 'masaWagi': 'm', 'kartaPo': 'pomiary', 'przyrzad': 'spektrofotometr', 'wyposazenie': ['miarowa']},
 'karta': {
  'tytul': 'Karta – roztwór wzorcowy CuSO₄ (zadanie 02)',
  'losuj': [{'id': 'm', 'od': 1.24, 'do': 1.26, 'miejsca': 2}, {'id': 'amax', 'od': 0.95, 'do': 1.15}, {'id': 'lm', 'wybierz': [800, 810, 820], 'ukryty': True}] + [{'id': f'A{i}', 'wzor': f'amax*exp(0-(({l}-lm)/28)*(({l}-lm)/28))', 'szum': 0.002, 'miejsca': 3} for i, l in enumerate(LAMBDY_CU, 1)],
  'odczyty': [wysw('m', 'Waga – odważka CuSO₄·5H₂O', 2, 'g')] + [wysw(f'A{i}', f'Spektrofotometr – {l} nm', 3, 'A') for i, l in enumerate(LAMBDY_CU, 1)],
  'sekcje': [
   {'tytul': 'Tabela 1. Dokumentacja z przygotowania roztworu wzorcowego CuSO₄ oraz z przeprowadzonych badań analitycznych', 'opis': 'Masa molowa CuSO₄·5H₂O wynosi 249,68 g/mol. Wynik obliczeń podaj z dokładnością do 0,01 g.', 'pola': [pole('mobl', 'Masa CuSO₄·5H₂O niezbędna do przygotowania 50 cm³ roztworu o stężeniu 0,1 mol/dm³ wynosi', 'g', 'kr')]},
   {'tytul': 'Tabela 1. – wyniki z przeprowadzonych badań analitycznych', 'opis': 'λ z dokładnością do całości [nm], A z dokładnością do 0,001.', 'tabela': {'wiersze': 5, 'kolumny': [{'naglowek': 'Długość fali λ [nm]', 'pole': 'l{i}'}, {'naglowek': 'Absorbancja A', 'pole': 'A{i}'}]}},
   {'tytul': 'Wykres zależności absorbancji (A) od długości fali (λ) roztworu wzorcowego CuSO₄', 'wykres': {'x': [f'l{i}' for i in range(1, 6)], 'y': [f'A{i}' for i in range(1, 6)], 'podpisX': 'λ [nm]', 'podpisY': 'A'}, 'pola': [pole('lmax', 'Wniosek: analityczna długość fali (λmax), dla której występuje maksimum absorbancji roztworu wzorcowego CuSO₄, wynosi', 'nm', 'kr')]},
   tab_sprzet('Tabela 2. Wykaz sprzętu i odczynników – przygotowanie roztworu wzorcowego CuSO₄', 'Dla sprzętu miarowego zapisz pojemność; odczynniki: wzór, nazwa, czystość lub stężenie.', [('Sprzęt laboratoryjny', 'xs'), ('Odczynniki chemiczne', 'xo')], 6),
   tab_sprzet('Tabela 2. – wykonanie pomiarów spektrofotometrycznych', '', [('Sprzęt laboratoryjny', 'ys'), ('Odczynniki chemiczne', 'yo')], 4)],
  'kryteria': [
   kr('Obliczona masa CuSO₄·5H₂O, do 0,01 g', 'm = 0,1 mol/dm³ · 0,05 dm³ · 249,68 g/mol.', liczba('mobl', '0.1*0.05*249.68', 0.006), miejsca('mobl', 2)),
   kr('Długości fali 790–830 nm wpisane po kolei', 'Wpisz 790, 800, 810, 820, 830.', *[liczba(f'l{i}', str(l), 0.5) for i, l in enumerate(LAMBDY_CU, 1)]),
   kr('Absorbancje zgodne z odczytem, do 0,001', 'Przepisz z wyświetlacza.', *[liczba(f'A{i}', f'A{i}', 0.0005) for i in range(1, 6)], *[miejsca(f'A{i}', 3) for i in range(1, 6)]),
   kr('Analityczna długość fali λmax odczytana z wykresu', 'Maksimum absorbancji.', liczba('lmax', 'lm', 0.5)),
   kr('Przygotowanie wzorca: kolba miarowa 50 cm³', '', wz(['kolb'], ['50'], wiersze('xs', n=6))),
   kr('Przygotowanie wzorca – co najmniej 3 z: waga, naczynko wagowe, łyżeczka, lejek, tryskawka, bagietka, zlewka', '', ls(kol('xs', 6), ['wag', 'naczynk', 'łyżecz', 'lejek', 'tryskawk', 'bagietk', 'zlewk'], 3)),
   kr('Odczynnik: CuSO₄·5H₂O (siarczan(VI) miedzi(II)–woda 1/5), cz.d.a.', '', ls(kol('xo', 6), [['cuso4', 'siarczan']], 1)),
   kr('Odczynnik: woda destylowana', '', ls(kol('xo', 6) + kol('yo', 4), [['wod', 'h2o']], 1)),
   kr('Pomiary: spektrofotometr i kuweta', '', ls(kol('ys', 4), ['spektrofot', 'kuwet'], 2)),
  ]},
}
zapisz('27-cuso4-widmo.json', P)
print('ok 26-27')

# ───────────────────────── 28. Chlorki w soli fizjologicznej – CHM.04 styczeń 2023, zadanie 02 (z arkusza CKE)
P = {
 'id': '28-sol-fizjologiczna', 'tytul': 'Chlorki w soli fizjologicznej', 'zrodlo': 'CHM.04 – styczeń 2023, zadanie 02', 'metoda': 'Argentometria – metoda Mohra, AgNO₃ 0,01 mol/dm³', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonej w arkuszu egzaminacyjnym procedury, przeprowadź argentometryczne oznaczenie zawartości chlorków w preparacie farmaceutycznym – soli fizjologicznej.\nSporządź wykaz sprzętu laboratoryjnego oraz odczynników chemicznych niezbędnych do przeprowadzenia oznaczenia zawartości chlorków – uzupełnij Tabelę 1.\nZmontuj zestaw do miareczkowania. Napełnij biuretę titrantem.\nZgłoś Przewodniczącemu Zespołu Nadzorującego (ZN) przez podniesienie ręki, gotowość do oceny przygotowanego zestawu do miareczkowania i biurety napełnionej titrantem.\nPrzeprowadź miareczkowanie argentometryczne. Otrzymane wyniki i obliczenia zapisz w Tabeli 2. Na podstawie danych producenta i otrzymanych wyników dokonaj oceny preparatu farmaceutycznego. Zapisz równania reakcji zachodzących podczas oznaczenia.\nPodczas wykonywania oznaczenia pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko po zakończeniu pracy.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będą 4 rezultaty:\n- wykaz sprzętu laboratoryjnego oraz odczynników chemicznych (Tabela 1),\n- zmontowany zestaw do miareczkowania i biureta napełniona titrantem,\n- dokumentacja z przeprowadzonych badań analitycznych (Tabela 2),\n- uporządkowane stanowisko po zakończeniu pracy\noraz przebieg przygotowania próbki do badań i wykonania oznaczenia zawartości chlorków w soli fizjologicznej.'},
  {'tytul': 'Procedura', 'tresc': 'Oznaczanie zawartości chlorków polega na reakcji strącania trudno rozpuszczalnego osadu chlorku srebra. Jony chlorkowe ilościowo wiążą się z jonami srebra. Miareczkowanie prowadzi się względem chromianu(VI) potasu, który wytrąca się jako barwny osad chromianu(VI) srebra(I) zaraz po zmiareczkowaniu wszystkich jonów chlorkowych.\nOdczynniki: cz.d.a. i woda destylowana.\nPrzygotowanie próbki do badań\nPróbkę soli fizjologicznej (0,9% roztwór NaCl, 5 cm³) przenieść ilościowo do kolby miarowej o pojemności 100 cm³, dopełnić wodą destylowaną do kreski, zamknąć korkiem, wymieszać i opisać.\nWykonanie oznaczenia\nDo trzech kolb stożkowych o pojemności 250–300 cm³ odmierzyć pipetą po 25 cm³ roztworu z przygotowanej próbki do badań. Dodać po 3-4 krople roztworu chromianu(VI) potasu o stężeniu 1 mol/dm³. Tak przygotowane próbki miareczkować mianowanym roztworem azotanu(V) srebra(I) o stężeniu 0,01 mol/dm³ do pojawienia się pomarańczowego zabarwienia od wytrąconego osadu chromianu(VI) srebra(I).\nObliczenia\nZa wynik miareczkowania należy przyjąć średnią arytmetyczną co najmniej dwóch wyników oznaczeń, nie różniących się między sobą o więcej niż 0,2 cm³ użytego do miareczkowania roztworu azotanu(V) srebra(I).\nmCl⁻ = VAgNO₃ · CAgNO₃ · M · W [mg]\n- VAgNO₃ – średnia objętość roztworu AgNO₃ [cm³]\n- CAgNO₃ – stężenie roztworu AgNO₃ [0,01 mmol/cm³]\n- M – masa molowa chlorków [35,45 mg/mmol]\n- W – współmierność kolby miarowej i pipety (100 : 25 = 4)\nObliczyć stężenie procentowe chlorku sodu w soli fizjologicznej (MNa = 23 g/mol, MCl = 35,45 g/mol, gęstość 1 g/cm³).\nZagospodarowanie odpadów\nMieszaniny poreakcyjne przelać do pojemnika na odpady ciekłe. Niezużyte roztwory, próbkę do badań i wodę destylowaną pozostawić na stanowisku.'}],
 'kroki': [
  K('miarowa', 'Próbkę soli fizjologicznej (5 cm³) przeniesiono ilościowo do kolby miarowej 100 cm³, dopełniono do kreski, zamknięto i wymieszano.', 'przenieś|przenoś|przelej|przelew|dopełn|uzupełn|odmierz|pipet;miarow|kresk|100|fizjolog|5 cm', 'Przenieś ilościowo 5 cm³ soli fizjologicznej do kolby miarowej 100 cm³, dopełnij wodą do kreski, zamknij i wymieszaj.', 'Współmierność W = 4: z 100 cm³ bierzesz po 25 cm³.', 'przenoszę 5 cm3 soli fizjologicznej do kolby miarowej 100 cm3 i dopełniam do kreski', 'miarowa', 'przelewanie', []),
  K('opisz', 'Kolbę opisano (rodzaj próbki).', 'opis|opisz|podpis|etykiet|oznacz', 'Opisz kolbę z próbką do badań.', 'Procedura każe kolbę opisać.', 'opisuję kolbę z próbką', 'miarowa', 'siegnij', ['miarowa']),
  *zestaw('AgNO₃ 0,01 mol/dm³'),
  K('pipeta', 'Do trzech kolb stożkowych odmierzono pipetą po 25 cm³ roztworu próbki.', PIPETA + ';25|roztw|próbk|kolb', 'Odmierz pipetą po 25 cm³ roztworu do trzech kolb stożkowych.', '25 cm³ ze 100 cm³ – współmierność 4.', 'odmierzam pipetą po 25 cm3 roztworu do trzech kolb stożkowych', 'kolba', 'pipetowanie', ['opisz'], True, wykl='kresk|dopełn|100|5 cm|chromian', stan={'kolba': 'bezbarwny', 'kolby': 3}),
  K('chromian', 'Dodano po 3–4 krople K₂CrO₄ 1 mol/dm³ – roztwór żółty.', 'chromian|k2cro4|wskaźnik', 'Dodaj do każdej kolby 3–4 krople chromianu(VI) potasu 1 mol/dm³.', 'Po wytrąceniu całego AgCl nadmiar Ag⁺ tworzy pomarańczowy Ag₂CrO₄.', 'dodaję po 4 krople chromianu potasu', 'kolba', 'pipetowanie', ['pipeta'], True, stan={'kolba': 'zolty'}),
  K('miareczkuj', 'Miareczkowano AgNO₃ do pojawienia się pomarańczowego zabarwienia osadu Ag₂CrO₄.', 'miareczk|titruj|titrac', 'Miareczkuj AgNO₃ do pojawienia się pomarańczowego zabarwienia.', 'Ag⁺ + Cl⁻ → AgCl↓, potem 2Ag⁺ + CrO₄²⁻ → Ag₂CrO₄↓.', 'miareczkuję azotanem srebra do pomarańczowej barwy', 'statyw', 'miareczkowanie', ['zglos', 'chromian'], True, wykl='zestaw|montuj|powtórz|drug|trzec|kolejn|jeszcze|ponown', stan={'kolba': 'ceglasty', 'biuretaPoziom': 0.55, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['miareczkuj']),
  K('powtorz', 'Zmiareczkowano trzy próbki.', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|trzec|trzy|pozostał|równoleg|następn', 'Zmiareczkuj pozostałe dwie próbki.', 'Wynik to średnia z co najmniej dwóch zgodnych oznaczeń.', 'miareczkuję pozostałe dwie próbki', 'kolba', 'pipetowanie', ['odczyt'], True),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['AgNO₃', '0,01 mol/dm³'], 'wskaznik': ['K₂CrO₄', '1 mol/dm³'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'wyposazenie': ['miarowa']},
 'karta': {
  'tytul': 'Karta – chlorki w soli fizjologicznej (zadanie 02)',
  'losuj': [{'id': 'cp', 'od': 0.84, 'do': 0.96}] + [{'id': f'v{i}', 'wzor': 'cp/100*5000*35.45/58.45/(0.01*35.45*4)', 'szum': 0.06, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [biur('v1', 'Biureta – próbka 1'), biur('v2', 'Biureta – próbka 2'), biur('v3', 'Biureta – próbka 3'), info('Opakowanie', 'Sól fizjologiczna – 0,9% roztwór NaCl')],
  'sekcje': [
   tab_sprzet('Tabela 1. Wykaz sprzętu laboratoryjnego oraz odczynników chemicznych', 'Sprzęt pomocniczy, sprzęt miarowy (z pojemnością), odczynniki (nazwa, wzór, stężenie).', [('Sprzęt laboratoryjny pomocniczy', 'fp'), ('Sprzęt miarowy (z pojemnością)', 'fm'), ('Odczynniki chemiczne (nazwa, wzór, stężenie)', 'fo')], 8),
   {'tytul': 'Tabela 2. Dokumentacja z przeprowadzonych badań analitycznych', 'opis': 'Wyniki obliczeń (mCl⁻, Cp) podaj z dokładnością do pierwszego miejsca po przecinku.', 'pola': [pole('v1', '1. V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('v3', 'V₃ =', 'cm³', 'kr'), pole('vsr', '2. Średnia objętość AgNO₃ =', 'cm³', 'kr'), pole('mcl', '3. Zawartość chlorków w soli fizjologicznej wynosi:', 'mg', 'kr'), pole('cpn', '4. Stężenie procentowe NaCl w soli fizjologicznej wynosi:', '%', 'kr'), pole('ocena', '5. Ocena preparatu w oparciu o dane producenta (zgodny / niezgodny):', szer='max'), pole('r1', '6. AgNO₃ z NaCl – zapis cząsteczkowy:', szer='max'), pole('r2', 'zapis jonowy skrócony:', szer='max'), pole('r3', '7. AgNO₃ z K₂CrO₄ – zapis cząsteczkowy:', szer='max'), pole('r4', 'zapis jonowy skrócony:', szer='max')]}],
  'kryteria': [
   kr('Wykaz – sprzęt pomocniczy: co najmniej 4 z: kolby stożkowe, statyw, łapa, lejek, zlewka, gruszka, tryskawka', '', ls(kol('fp', 8), ['kolb', 'statyw', 'łap', 'lejek', 'zlewk', ['gruszk', 'pompk'], 'tryskawk'], 4)),
   kr('Wykaz – sprzęt miarowy: kolba miarowa 100 cm³, pipeta 25 cm³, biureta', '', wz(['kolb'], ['100'], wiersze('fm', n=8)), wz(['pipet'], ['25'], wiersze('fm', n=8)), ls(kol('fm', 8), ['biuret'], 1)),
   kr('Wykaz – odczynniki: AgNO₃ 0,01 mol/dm³ i K₂CrO₄ 1 mol/dm³', '', wz(['agno3', 'azotan'], ['0.01'], wiersze('fo', n=8)), wz(['k2cro4', 'chromian'], ['1'], wiersze('fo', n=8))),
   kr('Trzy objętości AgNO₃ zgodne z odczytem', 'Dolny menisk.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('Średnia z wyników różniących się najwyżej o 0,2 cm³', '', {'typ': 'rozrzut', 'pola': ['v1', 'v2', 'v3'], 'max': 0.2}, liczba('vsr', 'sr($v1,$v2,$v3)', 0.011)),
   kr('Masa chlorków, do 0,1 mg', 'mCl⁻ = V · 0,01 · 35,45 · 4.', liczba('mcl', '$vsr*0.01*35.45*4', 0.06), miejsca('mcl', 1), pokaz=('$vsr*0.01*35.45*4', 1, ' mg')),
   kr('Stężenie procentowe NaCl, do 0,1', 'mNaCl = mCl · 58,45/35,45; Cp = mNaCl / 5000 mg · 100%.', liczba('cpn', '$mcl*58.45/35.45/5000*100', 0.06), miejsca('cpn', 1), pokaz=('$mcl*58.45/35.45/5000*100', 1, '%')),
   kr('Ocena spójna z wynikiem (deklaracja 0,9%; wynik po zaokrągleniu 0,9%)', 'Porównaj z 0,9%.', {'typ': 'wybor', 'pole': 'ocena', 'wzor': '0.05-abs($cpn-0.9)+0.000001', 'tak': ['zgodn', 'spełnia'], 'nie': ['niezgodn', 'nie spełnia', 'nie jest zgodn']}),
   kr('Równania AgNO₃ z NaCl', 'AgNO₃ + NaCl → AgCl↓ + NaNO₃; Ag⁺ + Cl⁻ → AgCl↓', rown('r1', ['agno3', 'nacl'], ['agcl', 'nano3']), rown('r2', ['ag', 'cl'], ['agcl'])),
   kr('Równania AgNO₃ z K₂CrO₄', '2AgNO₃ + K₂CrO₄ → Ag₂CrO₄↓ + 2KNO₃; 2Ag⁺ + CrO₄²⁻ → Ag₂CrO₄↓', rown('r3', ['2agno3', 'k2cro4'], ['ag2cro4', '2kno3']), rown('r4', ['2ag', 'cro4'], ['ag2cro4'])),
  ]},
}
zapisz('28-sol-fizjologiczna.json', P)

# ───────────────────────── 29. Sól w marynacie z błędami – CHM.04 styczeń 2023, zadanie 03 (procedura jak w zadaniu 5, inna karta)
d = json.load(open(os.path.join(KAT, '05-nacl-mohr.json'), encoding='utf-8'))
d = copy.deepcopy(d)
d['id'] = '29-marynata-bledy'
d['tytul'] = 'Sól w marynacie – błąd bezwzględny i względny'
d['zrodlo'] = 'CHM.04 – styczeń 2023, zadanie 03'
d.pop('arkuszStron', None)
d['protokol'][0]['tresc'] = 'Korzystając z zamieszczonej w arkuszu egzaminacyjnym procedury, przygotuj próbkę do badań i wykonaj oznaczenie zawartości soli NaCl w marynacie do papryki.\nZmontuj zestaw do sączenia oraz zestaw do miareczkowania. Napełnij biuretę titrantem.\nZgłoś przewodniczącemu Zespołu Nadzorującego (ZN), przez podniesienie ręki, gotowość do oceny: zmontowanego zestawu do sączenia oraz zestawu do miareczkowania z biuretą napełnioną titrantem.\nSporządź dokumentację z wykonania oznaczenia zawartości soli w marynacie do papryki, uzupełniając część A i B tabeli.\nOblicz błąd bezwzględny i względny, jakim jest obarczona informacja o zawartości NaCl na opakowaniu badanego produktu.\nPodczas pracy przestrzegaj zasad organizacji pracy, przepisów bezpieczeństwa i higieny pracy oraz przeciwpożarowych. Uporządkuj stanowisko pracy po wykonaniu badań analitycznych.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będzie 5 rezultatów:\n- zmontowany zestaw do sączenia,\n- zmontowany zestaw do miareczkowania z biuretą napełnioną titrantem,\n- Tabela Część A dokumentacji z wykonania oznaczenia,\n- Tabela Część B dokumentacji z wykonania oznaczenia,\n- uporządkowane stanowisko pracy po wykonaniu badań analitycznych\noraz przebieg wykonania oznaczenia zawartości soli w marynacie do papryki.'
for s in d['protokol']:
    if s['tytul'] == 'Procedura' and 'Błąd bezwzględny' not in s['tresc']:
        s['tresc'] += '\nObliczyć błąd bezwzględny i względny, jakim jest obarczona informacja o zawartości NaCl w badanym produkcie, przyjmując, że uzyskany wynik analizy jest wartością rzeczywistą.\nBłąd bezwzględny: Δx = |x − xi| (x – wynik analizy, xi – wartość na etykiecie)\nBłąd względny: Δxwzgl. = Δx / x · 100%'
k = d['karta']
k['tytul'] = 'Karta – sól w marynacie (zadanie 03)'
k['sekcje'] = [s for s in k['sekcje'] if 'Obliczenia błędów' not in s['tytul']]
k['sekcje'].append({'tytul': 'Obliczenia błędów i wnioski', 'pola': [pole('db', 'Błąd bezwzględny Δx =', 'g/1 kg', 'kr'), pole('dw', 'Błąd względny Δxwzgl. =', '%', 'kr')]})
k['kryteria'] = [c for c in k['kryteria'] if not c.get('bledy')] + [
  dict(kr('Błąd bezwzględny', 'Δx = |średnia w g/1 kg − wartość z etykiety|.', liczba('db', 'abs($gsr-$etyk)', 0.06), pokaz=('abs($gsr-$etyk)', 1, ' g/1 kg')), bledy=True),
  dict(kr('Błąd względny', 'Δxwzgl. = Δx / x · 100%, gdzie x – Twój wynik.', liczba('dw', '$db/$gsr*100', 0.6), pokaz=('$db/$gsr*100', 1, '%')), bledy=True)]
zapisz('29-marynata-bledy.json', d)
print('ok 28-29')

# ───────────────────────── 30. Aktywny tlen w proszku do prania + pH – CHM.04 czerwiec 2023, zadanie 02 (z arkusza CKE)
P = {
 'id': '30-proszek-tlen', 'tytul': 'Aktywny tlen i pH proszku do prania', 'zrodlo': 'CHM.04 – czerwiec 2023, zadanie 02', 'metoda': 'Jodometria (Na₂S₂O₃ 0,1000 mol/dm³, skrobia) + pomiar pH', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonych w arkuszu egzaminacyjnym procedur przeprowadź oznaczenie zawartości aktywnego tlenu w proszku do prania oraz dokonaj pomiaru pH roztworu proszku do prania.\nSporządź wykaz sprzętu laboratoryjnego niezbędnego do przeprowadzenia oznaczenia zawartości aktywnego tlenu oraz pomiaru pH – uzupełnij Tabelę 1.\nSporządź wykaz odczynników chemicznych niezbędnych do przeprowadzenia oznaczenia zawartości aktywnego tlenu – uzupełnij Tabelę 2.\nOtrzymane wyniki oznaczeń i obliczenia zapisz w Tabeli 3.\nNa podstawie uzyskanych wyników dokonaj oceny badanego proszku do prania – uzupełnij Tabelę 4.\nPodczas wykonywania oznaczeń pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko pracy po zakończeniu zadania.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będzie 5 rezultatów:\n- Tabela 1. Wykaz sprzętu laboratoryjnego,\n- Tabela 2. Wykaz odczynników chemicznych,\n- Tabela 3. Dokumentacja z przeprowadzonych badań analitycznych,\n- Tabela 4. Ocena badanego proszku do prania,\n- Uporządkowane stanowisko po zakończeniu badań analitycznych\noraz przebieg wykonania oznaczenia zawartości aktywnego tlenu w proszku do prania i wykonania pomiaru pH roztworu proszku do prania.'},
  {'tytul': 'Procedura', 'tresc': 'Procedura przygotowania próbki do badań\nPróbkę proszku do prania utrzeć w moździerzu.\nProcedura oznaczania zawartości aktywnego tlenu metodą miareczkowania redoksometrycznego\nMetoda polega na redukcji związków zawierających aktywny tlen jodkiem potasu, a następnie na odmiareczkowaniu wydzielonego jodu roztworem tiosiarczanu(VI) sodu wobec skrobi jako wskaźnika.\nWykonanie oznaczenia\nDo kolby stożkowej odważyć 1,0±0,1 g roztartego uprzednio w moździerzu proszku do prania, dodać 100 cm³ wody destylowanej, przykryć szkiełkiem zegarkowym i mieszać do rozpuszczenia proszku.\nNastępnie dodać 10 cm³ roztworu H₂SO₄ (1+4), 1 cm³ roztworu (NH₄)₂MoO₄ o stężeniu 3% (m/m) i około 2 g KI. Kolbę przykryć szkiełkiem zegarkowym, wymieszać zawartość i odstawić w ciemne miejsce na 10 minut.\nTak przygotowaną próbkę miareczkować mianowanym roztworem Na₂S₂O₃ o stężeniu 0,1000 mol/dm³ do uzyskania lekko żółtego zabarwienia (rozjaśnienia roztworu). Dodać 2 cm³ wskaźnika i dalej miareczkować do zaniku zabarwienia skrobi.\nOdczytać z biurety objętość zużytego roztworu Na₂S₂O₃, wynik zanotować.\nObliczanie wyników\nX = V · C · 0,08 / m · 100%\n- X – zawartość aktywnego tlenu, %\n- V – objętość roztworu Na₂S₂O₃ zużyta na zmiareczkowanie badanej próbki, cm³\n- C – stężenie molowe roztworu Na₂S₂O₃, mol/dm³\n- 0,08 – ilość tlenu równoważna 1 cm³ roztworu Na₂S₂O₃ o stężeniu 0,10 mol/dm³\n- m – masa odważki proszku do prania, g\nZa wynik końcowy należy przyjąć średnią arytmetyczną wyników co najmniej dwóch oznaczeń, nieróżniących się między sobą o więcej niż 0,2%.\nProcedura wykonania pomiaru pH\nDo zlewki o pojemności 150 cm³ odważyć 1,0±0,1 g roztartego w moździerzu proszku do prania, dodać 100 cm³ wody destylowanej i wymieszać do rozpuszczenia proszku.\nZmontować zestaw do pomiaru pH. W roztworze proszku do prania zanurzyć elektrodę i czujnik temperatury, włączyć pehametr i odczytać wartość pH.\nPomiary (dla tego samego roztworu) wykonać co najmniej trzykrotnie. Po każdym pomiarze należy elektrodę przemyć wodą destylowaną i osuszyć bibułą.\nZa wynik końcowy należy przyjąć średnią arytmetyczną wyników co najmniej dwóch pomiarów, nieróżniących się więcej niż o 0,2. Po wykonaniu pomiarów rozmontować zestaw i uporządkować jego elementy.\nUwaga: pehametr został wcześniej wykalibrowany.\nOcena badanego proszku do prania\nProducent określa zawartość aktywnego tlenu w badanym proszku do prania na 5,0-15,0%. Według normy pH roztworu proszku do prania powinno być niższe niż 11,0.\nZagospodarowanie odpadów\nMieszaniny poreakcyjne przelać do pojemnika na odpady ciekłe. Niezużytą próbkę i odczynniki chemiczne pozostawić na stanowisku egzaminacyjnym.'},
  {'tytul': 'Wyciąg z kart charakterystyki', 'tresc': 'Tiosiarczan(VI) sodu Na₂S₂O₃, roztwór mianowany 0,1000 mol/dm³ – nie jest sklasyfikowany jako niebezpieczny.\nKwas siarkowy(VI) H₂SO₄, roztwór (1+4) – Niebezpieczeństwo. H314 Powoduje poważne oparzenia skóry oraz uszkodzenia oczu. Okulary lub osłona twarzy, rękawice nitrylowe, ubranie ochronne.\nMolibdenian amonu (NH₄)₂MoO₄, roztwór 3% (m/m) – nie jest sklasyfikowany jako niebezpieczny.\nJodek potasu KI, cz.d.a. – nie jest sklasyfikowany jako niebezpieczny.'}],
 'kroki': [
  K('utrzyj', 'Próbkę proszku do prania utarto w moździerzu.', 'utrzyj|ucier|rozcier|rozetrzyj|utarc|rozdrobn|moździerz', 'Utrzyj próbkę proszku do prania w moździerzu.', 'Roztarty proszek jest jednorodny i szybciej się rozpuszcza.', 'ucieram proszek w moździerzu', 'stol', 'mieszanie', []),
  WAGA_ON(),
  K('odwaz', 'Do kolby stożkowej odważono 1,0±0,1 g roztartego proszku.', 'odważ|naważ|zważ|ważę|waż;proszk|1 g|1.0|próbk|kolb', 'Odważ do kolby stożkowej 1,0±0,1 g roztartego proszku.', 'Masa odważki m jest w mianowniku wzoru.', 'odważam 1 g proszku do kolby stożkowej', 'waga', 'wazenie', ['waga', 'utrzyj'], True, wykl='zlewk|ph', stan={'kolba': 'bezbarwny'}),
  K('rozpusc', 'Dodano 100 cm³ wody, przykryto szkiełkiem zegarkowym i mieszano do rozpuszczenia proszku.', 'dodaj|dodaję|wlej|nalej|odmierz|rozpuść|rozpuszcz|miesz|przykryj|przykryw;wod|100|szkiełk|proszk', 'Dodaj 100 cm³ wody destylowanej, przykryj szkiełkiem zegarkowym i mieszaj do rozpuszczenia.', 'Szkiełko chroni przed rozpryskiem i stratą próbki.', 'dodaję 100 cm3 wody, przykrywam szkiełkiem i mieszam do rozpuszczenia', 'kolba', 'mieszanie', ['odwaz'], True, wykl='zlewk|kwas|h2so4|ki|jodek'),
  K('odczynniki', 'Dodano 10 cm³ H₂SO₄ (1+4), 1 cm³ (NH₄)₂MoO₄ 3% i ok. 2 g KI.', 'h2so4|kwas|siarkow|molibden|nh4|ki|jodek|jodk', 'Dodaj 10 cm³ H₂SO₄ (1+4), 1 cm³ molibdenianu amonu 3% i ok. 2 g KI.', 'Aktywny tlen utlenia jodki do jodu (molibdenian katalizuje reakcję); wydzielony jod odmiareczkowujesz tiosiarczanem.', 'dodaję 10 cm3 kwasu siarkowego, 1 cm3 molibdenianu amonu i 2 g jodku potasu', 'kolba', 'pipetowanie', ['rozpusc'], True, stan={'kolba': 'brunatny'}),
  K('ciemne', 'Kolbę przykryto, wymieszano i odstawiono w ciemne miejsce na 10 minut.', 'ciemn|odstaw|odczek|10 minut|poczek|przykryj', 'Przykryj kolbę szkiełkiem, wymieszaj i odstaw w ciemne miejsce na 10 minut.', 'Światło przyspiesza utlenianie jodków tlenem z powietrza – wynik byłby zawyżony.', 'przykrywam kolbę, mieszam i odstawiam w ciemne miejsce na 10 minut', 'kolba', 'siegnij', ['odczynniki']),
  *zestaw('Na₂S₂O₃ 0,1000 mol/dm³'),
  K('miareczkuj', 'Miareczkowano Na₂S₂O₃ do lekko żółtego zabarwienia (rozjaśnienia roztworu).', 'miareczk|titruj|titrac', 'Miareczkuj tiosiarczanem do lekko żółtego zabarwienia.', 'I₂ + 2S₂O₃²⁻ → 2I⁻ + S₄O₆²⁻ – skrobię dodaje się dopiero przy jasnożółtej barwie.', 'miareczkuję tiosiarczanem do lekko żółtej barwy', 'statyw', 'miareczkowanie', ['zglos', 'ciemne'], True, wykl='zestaw|montuj|powtórz|drug|kolejn|jeszcze|ponown|skrobi|zanik|odbarw|bezbarw', stan={'kolba': 'slomkowy', 'biuretaPoziom': 0.75, 'kolbaMiejsce': 'biureta'}),
  K('skrobia', 'Dodano 2 cm³ skrobi – roztwór granatowy.', 'skrobi|wskaźnik', 'Dodaj 2 cm³ roztworu skrobi.', 'Skrobia z jodem daje granatową barwę – jej zanik to koniec miareczkowania.', 'dodaję 2 cm3 skrobi', 'kolba', 'pipetowanie', ['miareczkuj'], True, wykl='zanik|odbarw', stan={'kolba': 'granatowy'}),
  K('odbarw', 'Miareczkowano dalej do zaniku granatowego zabarwienia skrobi.', 'zanik|odbarw|bezbarw|do końca|dalej|miareczk', 'Miareczkuj dalej do zaniku zabarwienia skrobi.', 'Zanik barwy – cały jod przereagował z tiosiarczanem.', 'miareczkuję do zaniku zabarwienia', 'statyw', 'miareczkowanie', ['skrobia'], True, wykl='zestaw|montuj|powtórz|drug|kolejn|jeszcze|ponown|żółt', stan={'kolba': 'bezbarwny', 'biuretaPoziom': 0.65, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['odbarw']),
  K('powtorz', 'Wykonano drugie oznaczenie z nową odważką.', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|dwa razy|co najmniej|równoleg|następn', 'Wykonaj drugie oznaczenie z nową odważką proszku.', 'Wynik to średnia z co najmniej dwóch oznaczeń różniących się najwyżej o 0,2%.', 'powtarzam oznaczenie z drugą odważką', 'kolba', 'pipetowanie', ['odczyt'], True, stan={'kolby': 2}),
  K('zlewka_ph', 'Do zlewki 150 cm³ odważono 1,0±0,1 g proszku, dodano 100 cm³ wody i rozpuszczono.', 'odważ|naważ|zważ|waż|rozpuść|rozpuszcz|dodaj|przygotuj;zlewk|150|ph', 'Do zlewki 150 cm³ odważ 1,0 g proszku, dodaj 100 cm³ wody i wymieszaj do rozpuszczenia.', 'Roztwór do pomiaru pH robi się osobno – bez odczynników z oznaczenia.', 'do zlewki odważam 1 g proszku, dodaję 100 cm3 wody i rozpuszczam', 'zlewka', 'przelewanie', ['waga', 'utrzyj'], True, stan={'zlewka': 'roztwor'}),
  K('ph', 'Zmontowano zestaw do pomiaru pH, zanurzono elektrodę i czujnik temperatury, włączono pehametr i odczytano pH – trzy razy, przemywając i osuszając elektrodę po każdym pomiarze.', 'zmierz|mierz|pomiar|zanurz|odczyt|montuj|zmontuj|włącz|sprawdz;ph|elektrod|pehametr|czujnik', 'Zanurz elektrodę i czujnik temperatury, włącz pehametr i odczytaj pH – trzy razy, przemywając elektrodę po każdym pomiarze.', 'Średnia z co najmniej dwóch pomiarów różniących się najwyżej o 0,2.', 'zanurzam elektrodę i czujnik temperatury, włączam pehametr i mierzę pH trzy razy', 'zlewka', 'siegnij', ['zlewka_ph'], True, wykl='rozmont|zdemont'),
  K('rozmontuj_ph', 'Po pomiarach elektrodę przemyto, zestaw do pomiaru pH rozmontowano i uporządkowano.', 'rozmont|zdemont|demont|przemy|opłucz|=wyłącz;ph|elektrod|pehametr|zestaw do pomiaru', 'Przemyj elektrodę, rozmontuj zestaw do pomiaru pH i uporządkuj jego elementy.', 'Procedura każe rozmontować zestaw po pomiarach.', 'przemywam elektrodę i rozmontowuję zestaw do pomiaru pH', 'zlewka', 'siegnij', ['ph']),
  *porzadki(['powtorz', 'rozmontuj_ph']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['Na₂S₂O₃', '0,1000 mol/dm³'], 'wskaznik': ['skrobia', 'roztwór'], 'masaWagi': 'm1', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'phmetr': True},
 'karta': {
  'tytul': 'Karta – proszek do prania (zadanie 02)',
  'losuj': [{'id': 'x', 'od': 3.5, 'do': 16.5}, {'id': 'm1', 'od': 0.95, 'do': 1.08, 'miejsca': 1}, {'id': 'm2', 'od': 0.95, 'do': 1.08, 'miejsca': 1},
            {'id': 'v1', 'wzor': 'x*m1/(0.1*0.08*100)', 'szum': 0.03, 'krok': 0.05, 'miejsca': 2}, {'id': 'v2', 'wzor': 'x*m2/(0.1*0.08*100)', 'szum': 0.03, 'krok': 0.05, 'miejsca': 2},
            {'id': 'phx', 'od': 9.8, 'do': 11.5}] + [{'id': f'p{i}', 'wzor': 'phx', 'szum': 0.06, 'miejsca': 1} for i in (1, 2, 3)],
  'odczyty': [wysw('m1', 'Waga – odważka 1', 1, 'g'), wysw('m2', 'Waga – odważka 2', 1, 'g'), biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), wysw('p1', 'Pehametr – pomiar 1', 1, 'pH'), wysw('p2', 'Pehametr – pomiar 2', 1, 'pH'), wysw('p3', 'Pehametr – pomiar 3', 1, 'pH'), info('Producent / norma', 'aktywny tlen 5,0–15,0%; pH roztworu poniżej 11,0')],
  'sekcje': [
   tab_sprzet('Tabela 1. Wykaz sprzętu – oznaczanie zawartości aktywnego tlenu', 'Sprzęt miarowy: należy podać pojemność.', [('Sprzęt miarowy (z pojemnością)', 'tm'), ('Pozostały sprzęt', 'tp')], 10),
   tab_sprzet('Tabela 1. Wykaz sprzętu – pomiar pH', '', [('Sprzęt miarowy (z pojemnością)', 'hm'), ('Pozostały sprzęt', 'hp')], 6),
   tab_sprzet('Tabela 2. Wykaz odczynników chemicznych – oznaczanie aktywnego tlenu', 'Nazwa lub wzór sumaryczny; stężenie roztworu lub czystość dla substancji stałych.', [('Nazwa lub wzór sumaryczny', 'qn'), ('Stężenie lub czystość', 'qs')], 6),
   {'tytul': 'Tabela 3. Dokumentacja z przeprowadzonych badań analitycznych', 'opis': 'Wyniki ważenia, obliczeń i pomiaru pH podaj z dokładnością do pierwszego miejsca po przecinku.', 'pola': [pole('m1', 'm₁ =', 'g', 'kr'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('x1', 'X₁ =', '%', 'kr'), pole('m2', 'm₂ =', 'g', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('x2', 'X₂ =', '%', 'kr'), pole('xsr', 'Średnia X =', '%', 'kr'), pole('p1', 'pH – pomiar 1:', None, 'kr'), pole('p2', 'pH – pomiar 2:', None, 'kr'), pole('p3', 'pH – pomiar 3:', None, 'kr'), pole('psr', 'Średnie pH =', None, 'kr')]},
   {'tytul': 'Tabela 4. Ocena badanego proszku do prania', 'pola': [pole('prod', 'Zawartość aktywnego tlenu – według producenta:', '%', 'sr'), pole('wx', 'Zawartość aktywnego tlenu – wynik oznaczenia:', '%', 'kr'), pole('norma', 'pH – według normy:', None, 'sr'), pole('wph', 'pH – wynik pomiaru:', None, 'kr'), pole('wniosek', 'Wniosek:', szer='max')]}],
  'kryteria': [
   kr('Wykaz – oznaczanie tlenu: biureta, cylinder miarowy (100 cm³ wody, 10 cm³ kwasu), pipeta 1 cm³', 'Sprzęt miarowy z pojemnością.', ls(kol('tm', 10), ['biuret', 'cylind'], 2), wz(['pipet'], ['1'], wiersze('tm', n=10))),
   kr('Wykaz – oznaczanie tlenu: co najmniej 5 z: moździerz, waga, kolba stożkowa, szkiełko zegarkowe, łyżeczka, statyw, łapa, lejek, tryskawka', '', ls(kol('tp', 10), ['moździerz', 'wag', 'kolb', 'szkiełk', 'łyżecz', 'statyw', 'łap', 'lejek', 'tryskawk'], 5)),
   kr('Wykaz – pomiar pH: cylinder miarowy 100 cm³, zlewka 150 cm³, pehametr z elektrodą i czujnikiem temperatury', '', wz(['cylind'], ['100'], wiersze('hm', n=6)), ls(kol('hp', 6), ['zlewk', ['pehametr', 'ph-metr', 'phmetr'], 'elektrod'], 3)),
   kr('Odczynniki: Na₂S₂O₃ 0,1000 mol/dm³ i H₂SO₄ (1+4)', '', wz(['na2s2o3', 'tiosiarczan'], ['0.1'], wiersze('qn', 'qs', n=6)), wz(['h2so4', 'siarkow'], ['1+4'], wiersze('qn', 'qs', n=6))),
   kr('Odczynniki: (NH₄)₂MoO₄ 3%, KI cz.d.a., skrobia', '', wz(['nh4', 'molibden'], ['3'], wiersze('qn', 'qs', n=6)), wz(['ki', 'jodek'], [], wiersze('qn', 'qs', n=6)), wz(['skrobi'], [], wiersze('qn', 'qs', n=6))),
   kr('Masy odważek i objętości zgodne z odczytem', 'Masy z dokładnością do 0,1 g.', liczba('m1', 'm1', 0.05), liczba('m2', 'm2', 0.05), liczba('v1', 'v1', 0.05), liczba('v2', 'v2', 0.05)),
   kr('Obliczona zawartość aktywnego tlenu X₁ i X₂ (do 0,1)', 'X = V · 0,1000 · 0,08 / m · 100%.', liczba('x1', '$v1*0.1*0.08/$m1*100', 0.06), liczba('x2', '$v2*0.1*0.08/$m2*100', 0.06), miejsca('x1', 1), miejsca('x2', 1), pokaz=('$v1*0.1*0.08/$m1*100', 1, '%')),
   kr('Średnia X z wyników różniących się najwyżej o 0,2%', '', {'typ': 'rozrzut', 'pola': ['x1', 'x2'], 'max': 0.2}, liczba('xsr', 'sr($x1,$x2)', 0.06), miejsca('xsr', 1)),
   kr('Trzy pomiary pH i średnia (do 0,1)', 'Przepisz z pehametru; średnia z pomiarów różniących się najwyżej o 0,2.', *[liczba(f'p{i}', f'p{i}', 0.05) for i in (1, 2, 3)], liczba('psr', 'sr($p1,$p2,$p3)', 0.06), miejsca('psr', 1)),
   kr('Tabela 4: wartości producenta i normy oraz wyniki przepisane', 'Producent 5,0–15,0%; norma pH < 11,0.', tekst('prod', '5'), liczba('wx', '$xsr', 0.06), tekst('norma', '11'), liczba('wph', '$psr', 0.06)),
   kr('Wniosek spójny z wynikami (tlen 5,0–15,0% i pH < 11,0)', 'Proszek spełnia wymagania tylko wtedy, gdy oba wyniki są w normie.', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min(min($xsr-5,15-$xsr),11-$psr-0.000001)+0.000001', 'tak': ['spełnia', 'zgodn'], 'nie': ['nie spełnia', 'niezgodn', 'nie jest zgodn']}),
  ]},
}
for _k in P['kroki']:
    if _k['id'] == 'rozmontuj': _k['wykluczajace'] = (_k.get('wykluczajace') or []) + ['ph', 'pehametr', 'elektrod']
zapisz('30-proszek-tlen.json', P)
print('ok 30')

# ───────────────────────── 31. Spirytus salicylowy – CHM.04 czerwiec 2024, zadanie 02 (z arkusza CKE)
P = {
 'id': '31-spirytus-salicylowy', 'tytul': 'Kwas salicylowy w spirytusie salicylowym', 'zrodlo': 'CHM.04 – czerwiec 2024, zadanie 02', 'metoda': 'Alkacymetria – NaOH 0,1 mol/dm³, czerwień metylowa + próba jodoformowa', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonego w arkuszu egzaminacyjnym fragmentu monografii szczegółowej Farmakopei Polskiej, dokonaj oceny właściwości preparatu Spirytus salicylowy, potwierdzenia obecności etanolu - badania tożsamości oraz wykonaj oznaczenie zawartości procentowej (m/m) kwasu salicylowego w preparacie.\nPrzeprowadź badanie tożsamości spirytusu salicylowego. Otrzymane wyniki zapisz w tabeli 1.\nZmontuj zestaw do miareczkowania. Napełnij biuretę titrantem.\nZgłoś Przewodniczącemu Zespołu Nadzorującego (ZN) przez podniesienie ręki efekt reakcji tożsamości oraz gotowość do oceny przygotowanego zestawu do miareczkowania i biurety napełnionej titrantem.\nW celu oznaczenia zawartości procentowej (m/m) kwasu salicylowego przeprowadź trzy miareczkowania. Otrzymane wyniki i obliczenia zapisz w tabeli 2.\nSporządź wykaz sprzętu laboratoryjnego użytego do oznaczenia zawartości procentowej (m/m) kwasu salicylowego w preparacie – uzupełnij tabelę 3.\nPodczas wykonywania czynności laboratoryjnych pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko pracy, mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niezużyte odczynniki chemiczne, preparat i wodę destylowaną pozostaw na stanowisku.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będą 4 rezultaty:\n- ocena właściwości i wyniki badania tożsamości preparatu Spirytus salicylowy (Tabela 1.),\n- wyniki oznaczenia zawartości procentowej (m/m) kwasu salicylowego w preparacie (Tabela 2.),\n- wykaz sprzętu laboratoryjnego użytego do oznaczenia (Tabela 3.),\n- uporządkowane stanowisko po zakończeniu pracy\noraz przebieg wykonania badania tożsamości preparatu oraz oznaczania zawartości procentowej kwasu salicylowego w preparacie.'},
  {'tytul': 'Procedura', 'tresc': 'Wybrane fragmenty monografii szczegółowej Farmakopei Polskiej\n1. Opis preparatu\nSpirytus salicylowy jest etanolowo-wodnym roztworem kwasu salicylowego.\n2. Właściwości\nPreparat jest bezbarwną, przezroczystą cieczą o charakterystycznym zapachu etanolu.\n3. Tożsamość - potwierdzenie obecności etanolu\nDo probówki odmierzyć około 0,5 cm³ preparatu, dodać 3 cm³ roztworu wodorotlenku sodu o stężeniu 0,1 mol/dm³, a następnie 4 cm³ roztworu jodu o stężeniu 0,05 mol/dm³. W czasie do 30 minut wytrąca się żółty osad, który potwierdza obecność etanolu w badanym preparacie.\n4. Zawartość\nKwas salicylowy (C₇H₆O₃): od 1,9% (m/m) do 2,1% (m/m)\nDo kolby stożkowej odważyć około 10 g preparatu z dokładnością do 0,001 g, dodać 20 cm³ wody destylowanej oraz 2-3 krople roztworu czerwieni metylowej i wymieszać zawartość. Miareczkować niezwłocznie roztworem wodorotlenku sodu o stężeniu 0,1 mol/dm³ do zmiany zabarwienia na kolor żółty.\nC = 0,0138 · V / m · 100%\n- m – masa odważonego preparatu [g]\n- V – objętość roztworu wodorotlenku sodu zużyta w trakcie miareczkowania [cm³]\nZa wynik końcowy należy przyjąć średnią arytmetyczną z co najmniej dwóch nie różniących się o więcej niż 0,05% wyników oznaczeń.'}],
 'kroki': [
  K('wlasciwosci', 'Oceniono właściwości: bezbarwna, przezroczysta ciecz o charakterystycznym zapachu etanolu.', 'ocen|sprawdz|ogląd|obejrz|opisz|wącham|zapach|wygląd|właściwoś;preparat|zapach|wygląd|barw|przezrocz|ciecz|spirytus|właściwoś', 'Oceń wygląd i zapach preparatu (określenia z monografii).', 'Tabela 1: wygląd i zapach – użyj określeń z opisu preparatu.', 'oceniam wygląd i zapach preparatu', 'zlewka', 'siegnij', [], wykl='probówk|jod|naoh'),
  K('tozsamosc', 'W probówce: 0,5 cm³ preparatu + 3 cm³ NaOH 0,1 mol/dm³ + 4 cm³ jodu 0,05 mol/dm³ – wytrącił się żółty osad (jodoform).', 'probówk|tożsamoś|osad|jodoform|jod;preparat|naoh|wodorotlen|jod|etanol|0.5|spirytus', 'Do probówki odmierz 0,5 cm³ preparatu, dodaj 3 cm³ NaOH 0,1 mol/dm³ i 4 cm³ jodu 0,05 mol/dm³ – obserwuj żółty osad.', 'Próba jodoformowa: etanol z jodem w środowisku zasadowym daje żółty osad CHI₃.', 'do probówki odmierzam 0,5 cm3 preparatu, dodaję NaOH i roztwór jodu', 'probowki', 'pipetowanie', [], True, wykl='kolb|miareczk', stan={'probowki': '#f1d36b'}),
  WAGA_ON(),
  K('odwaz', 'Do kolby stożkowej odważono ok. 10 g preparatu z dokładnością do 0,001 g.', 'odważ|naważ|zważ|ważę|waż;preparat|10|spirytus|próbk|kolb', 'Odważ do kolby stożkowej ok. 10 g preparatu z dokładnością 0,001 g.', 'Masa m jest w mianowniku wzoru.', 'odważam 10 g preparatu do kolby stożkowej', 'waga', 'wazenie', ['waga'], True, wykl='probówk', stan={'kolba': 'bezbarwny'}),
  K('woda', 'Dodano 20 cm³ wody destylowanej i 2–3 krople czerwieni metylowej, wymieszano – roztwór czerwony.', 'dodaj|dodaję|wlej|nalej|odmierz|kropl;wod|czerwien|czerwieni|metyl|wskaźnik', 'Dodaj 20 cm³ wody destylowanej i 2–3 krople czerwieni metylowej, wymieszaj.', 'Czerwień metylowa: czerwona w środowisku kwasowym, żółta po zobojętnieniu kwasu salicylowego.', 'dodaję 20 cm3 wody i 3 krople czerwieni metylowej', 'kolba', 'pipetowanie', ['odwaz'], True, wykl='probówk|jod|naoh', stan={'kolba': 'czerwony'}),
  *zestaw('NaOH 0,1 mol/dm³'),
  K('miareczkuj', 'Niezwłocznie miareczkowano NaOH do zmiany zabarwienia na żółte.', 'miareczk|titruj|titrac', 'Miareczkuj niezwłocznie NaOH 0,1 mol/dm³ do zmiany barwy na żółtą.', 'C₇H₆O₃ + NaOH → C₇H₅O₃Na + H₂O; „niezwłocznie”, bo etanol paruje, a CO₂ z powietrza zafałszowałby wynik.', 'miareczkuję NaOH do żółtej barwy', 'statyw', 'miareczkowanie', ['zglos', 'woda'], True, wykl='zestaw|montuj|powtórz|drug|trzec|kolejn|jeszcze|ponown', stan={'kolba': 'zolty', 'biuretaPoziom': 0.6, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['miareczkuj']),
  K('powtorz', 'Przeprowadzono trzy miareczkowania (trzy odważki).', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|trzec|trzy|trzykrot|równoleg|następn', 'Przeprowadź jeszcze dwa miareczkowania z nowymi odważkami.', 'Wynik to średnia z co najmniej dwóch oznaczeń różniących się najwyżej o 0,05%.', 'powtarzam oznaczenie jeszcze dwa razy', 'kolba', 'pipetowanie', ['odczyt'], True, stan={'kolby': 3}),
  *porzadki(['powtorz', 'tozsamosc', 'wlasciwosci']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['NaOH', '0,1 mol/dm³'], 'wskaznik': ['czerwień', 'metylowa'], 'masaWagi': 'm1', 'odczytBiureta': 'v1', 'kartaPo': 'odczyt', 'wyposazenie': ['probowki']},
 'karta': {
  'tytul': 'Karta – spirytus salicylowy (zadanie 02)',
  'losuj': [{'id': 'c', 'od': 1.82, 'do': 2.18}] + [{'id': f'm{i}', 'od': 9.9, 'do': 10.1, 'miejsca': 3} for i in (1, 2, 3)] + [{'id': f'v{i}', 'wzor': f'c*m{i}/(0.0138*100)', 'szum': 0.03, 'krok': 0.05, 'miejsca': 2} for i in (1, 2, 3)],
  'odczyty': [waga(f'm{i}', f'Waga – odważka {i}', 3) for i in (1, 2, 3)] + [biur(f'v{i}', f'Biureta – miareczkowanie {i}') for i in (1, 2, 3)] + [info('Tożsamość', 'w probówce wytrącił się żółty osad'), info('Wymaganie FP', 'kwas salicylowy 1,9–2,1% (m/m)')],
  'sekcje': [
   {'tytul': 'Tabela 1. Ocena właściwości i wyniki badania tożsamości preparatu Spirytus salicylowy', 'opis': 'Użyj określeń podanych w opisie preparatu i właściwościach.', 'pola': [pole('wyglad', 'Wygląd:', szer='max'), pole('zapach', 'Zapach:', szer='max'), pole('toz', 'Tożsamość (Stwierdzam obecność / Nie stwierdzam obecności) etanolu w badanym preparacie:', szer='dl')]},
   {'tytul': 'Tabela 2. Wyniki oznaczenia zawartości procentowej (m/m) kwasu salicylowego w preparacie', 'opis': 'Masy z dokładnością do 0,001 g; C₁–C₃ do 0,01; średnia do 0,1.', 'pola': [pole('m1', 'm₁ =', 'g', 'kr'), pole('v1', 'V₁ =', 'cm³', 'kr'), pole('m2', 'm₂ =', 'g', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('m3', 'm₃ =', 'g', 'kr'), pole('v3', 'V₃ =', 'cm³', 'kr'), pole('c1', 'C₁ =', '%', 'kr'), pole('c2', 'C₂ =', '%', 'kr'), pole('c3', 'C₃ =', '%', 'kr'), pole('csr', 'C (średnia) =', '% (m/m)', 'kr'), pole('wniosek', 'Badany preparat (spełnia / nie spełnia) wymagania pod względem zawartości kwasu salicylowego:', szer='dl')]},
   tab_sprzet('Tabela 3. Wykaz sprzętu laboratoryjnego użytego do oznaczenia zawartości kwasu salicylowego', '', [('Sprzęt miarowy wraz z pojemnością w cm³', 'sm'), ('Sprzęt pomocniczy', 'sp')], 8)],
  'kryteria': [
   kr('Wygląd: bezbarwna, przezroczysta ciecz', 'Określenia z monografii.', tekst('wyglad', 'bezbarw'), tekst('wyglad', 'przezrocz')),
   kr('Zapach: charakterystyczny zapach etanolu', '', tekst('zapach', 'etanol', 'alkohol')),
   kr('Tożsamość: stwierdzam obecność etanolu', 'Żółty osad jodoformu potwierdza etanol.', {'typ': 'wybor', 'pole': 'toz', 'wzor': '1', 'tak': ['stwierdzam obecno'], 'nie': ['nie stwierdzam']}),
   kr('Masy odważek z dokładnością do 0,001 g', 'Przepisz z wagi.', *[liczba(f'm{i}', f'm{i}', 0.0005) for i in (1, 2, 3)], *[miejsca(f'm{i}', 3) for i in (1, 2, 3)]),
   kr('Objętości NaOH zgodne z odczytem', 'Dolny menisk.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)]),
   kr('C₁, C₂, C₃ obliczone z dokładnością do 0,01', 'C = 0,0138 · V / m · 100%.', *[liczba(f'c{i}', f'0.0138*$v{i}/$m{i}*100', 0.006) for i in (1, 2, 3)], *[miejsca(f'c{i}', 2) for i in (1, 2, 3)], pokaz=('0.0138*$v1/$m1*100', 2, '%')),
   kr('Średnia z wyników różniących się najwyżej o 0,05%, do 0,1', '', {'typ': 'rozrzut', 'pola': ['c1', 'c2', 'c3'], 'max': 0.05}, liczba('csr', 'sr($c1,$c2,$c3)', 0.06), miejsca('csr', 1)),
   kr('Wniosek spójny z wynikiem (1,9–2,1%)', '', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min($csr-1.9,2.1-$csr)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
   kr('Sprzęt miarowy: biureta i cylinder miarowy 25 cm³ (20 cm³ wody)', 'Z pojemnością.', ls(kol('sm', 8), ['biuret'], 1), wz(['cylind'], ['25'], wiersze('sm', n=8))),
   kr('Sprzęt pomocniczy – co najmniej 4 z: waga, kolba stożkowa, statyw, łapa, lejek, wkraplacz, tryskawka, łącznik', '', ls(kol('sp', 8), ['wag', 'kolb', 'statyw', 'łap', 'lejek', 'wkrapla', 'tryskawk', 'łącznik'], 4)),
  ]},
}
zapisz('31-spirytus-salicylowy.json', P)

# ───────────────────────── 32. Cynk – nastawianie miana EDTA na ZnO – CHM.04 czerwiec 2026, zadanie 02 (z zasad oceniania CKE)
P = {
 'id': '32-cynk-miano-edta', 'tytul': 'Cynk w próbce – miano EDTA na ZnO', 'zrodlo': 'CHM.04 – czerwiec 2026, zadanie 02', 'metoda': 'Kompleksometria – nastawianie miana EDTA na tlenek cynku, oznaczanie cynku (czerń eriochromowa T)', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonych w arkuszu egzaminacyjnym procedur, wykonaj nastawianie miana roztworu EDTA na tlenek cynku oraz oznaczenie zawartości cynku w próbce do badań metodą miareczkowania kompleksometrycznego.\nZ magazynu sprzętu laboratoryjnego i odczynników chemicznych pobierz i wyłóż na stanowisko pracy tylko niezbędny do przygotowania roztworu cynku sprzęt laboratoryjny i odczynniki chemiczne.\nZgłoś przewodniczącemu Zespołu Nadzorującego (PZN), przez podniesienie ręki, gotowość do oceny przygotowanego stanowiska pracy do sporządzenia roztworu cynku.\nPrzygotuj roztwór cynku. Następnie dobierz z magazynu sprzęt laboratoryjny oraz odczynniki chemiczne i wykonaj nastawianie miana roztworu EDTA oraz oznaczenie zawartości cynku w próbce do badań.\nOtrzymane wyniki i obliczenia zapisz w tabelach 1 i 2.\nPodczas wykonywania prac analitycznych pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko po zakończeniu pracy. Mieszaniny poreakcyjne przelej do pojemnika na odpady ciekłe. Niewykorzystane odczynniki, próbkę i wodę destylowaną pozostaw na stanowisku.\nW razie potrzeby możesz dobrać na każdym etapie pracy sprzęt i odczynniki z magazynu.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie będą podlegać 4 rezultaty:\n- stanowisko pracy przygotowane do sporządzenia roztworu cynku,\n- dokumentacja z nastawiania miana roztworu EDTA – tabela 1,\n- dokumentacja z oznaczania zawartości cynku – tabela 2,\n- uporządkowane stanowisko po zakończeniu prac analitycznych\noraz przebieg przygotowania roztworu cynku i oznaczenia zawartości cynku w próbce do badań.'},
  {'tytul': 'Procedura', 'tresc': 'Procedura 1. Nastawianie miana roztworu EDTA na tlenek cynku\nPrzygotowanie roztworu cynku\nOdważyć w naczynku wagowym około 0,120 g tlenku cynku. Przenieść ilościowo do kolby miarowej o pojemności 100 cm³, dodać 5 cm³ roztworu kwasu solnego o stężeniu 2 mol/dm³, poczekać do rozpuszczenia osadu i dopełnić wodą destylowaną do kreski. Kolbę zamknąć korkiem i wymieszać zawartość.\nWykonanie nastawiania miana roztworu EDTA\nDo kolby stożkowej odmierzyć pipetą jednomiarową 25 cm³ roztworu cynku. Następnie dodawać kroplami bufor amonowy do momentu, aż rozpuści się przejściowo powstały osad wodorotlenku cynku. Dodać jeszcze 0,5 cm³ nadmiaru buforu amonowego oraz 75 cm³ wody destylowanej i szczyptę czerni eriochromowej T. Roztwór powinien zabarwić się na fioletowo. Tak przygotowany roztwór miareczkować nastawianym roztworem EDTA do zmiany zabarwienia na granatowy (niebieski).\nOznaczenie wykonać co najmniej dwa razy.\nZa wynik miareczkowania należy przyjąć średnią arytmetyczną (VEDTA) z dwóch wyników miareczkowania, nieróżniących się między sobą o więcej niż 0,2 cm³ użytego do miareczkowania roztworu.\nCEDTA = mZnO / (VEDTA · MZnO · 4)\n- mZnO – masa odważki ZnO [g]\n- VEDTA – średnia objętość EDTA [dm³]\n- MZnO – masa molowa ZnO [81,37 g/mol]\n- 4 – współmierność kolby miarowej i pipety\nUwaga. Na etykiecie roztworu EDTA należy zapisać wartość wyznaczonego stężenia molowego. Roztwór wykorzystać jako titrant do oznaczenia zawartości cynku w próbce do badań.\nProcedura 2. Oznaczanie zawartości cynku w próbce do badań\nDo kolby stożkowej odmierzyć pipetą jednomiarową 20 cm³ roztworu z próbki do badań. Następnie dodawać kroplami bufor amonowy do momentu, aż rozpuści się przejściowo powstały osad wodorotlenku cynku. Dodać jeszcze 0,5 cm³ nadmiaru buforu amonowego oraz 75 cm³ wody destylowanej i szczyptę czerni eriochromowej T. Roztwór powinien zabarwić się na fioletowo. Tak przygotowany roztwór miareczkować roztworem EDTA do zmiany zabarwienia na granatowy (niebieski).\nOznaczenie wykonać co najmniej dwa razy.\nmZn = CEDTA · VEDTA · MZn · 10\n- MZn – masa molowa cynku [65,37 g/mol]\n- 10 – współmierność kolby miarowej i pipety'},
  {'tytul': 'Wyciąg z kart charakterystyki', 'tresc': 'Tlenek cynku cz.d.a. – NIEBEZPIECZEŃSTWO. H410 Działa bardzo toksycznie na organizmy wodne. Gogle, odzież ochronna, rękawice.\nKwas solny 2 mol/dm³ – NIEBEZPIECZEŃSTWO. H290, H318 Powoduje poważne uszkodzenia oczu.\nBufor amonowy pH=10 – UWAGA. H315, H319, H335 Może powodować podrażnienie dróg oddechowych.\nCzerń eriochromowa T (mieszanina z NaCl) i EDTA (< 10%) – nie są sklasyfikowane jako niebezpieczne.'}],
 'kroki': [
  K('stanowisko', 'Na stanowisku przygotowano: ZnO, HCl 2 mol/dm³, wodę destylowaną, naczynko wagowe, łyżkę, kolbę miarową 100 cm³ z korkiem, pipetę wielomiarową 5 cm³, gruszkę, zlewkę/tryskawkę, lejek.', 'przygotuj|przygotow|wyłóż|wykład|pobier|ustaw|skompletuj;stanowisk|sprzęt|odczynnik', 'Przygotuj stanowisko do sporządzenia roztworu cynku: ZnO, HCl 2 mol/dm³, woda, naczynko, łyżka, kolba miarowa 100 cm³, pipeta 5 cm³, gruszka, tryskawka, lejek.', 'Rezultat 1 – ocenia się zaraz po podniesieniu ręki.', 'przygotowuję stanowisko do sporządzenia roztworu cynku', 'stol', 'siegnij', []),
  K('zglos1', 'Zgłoszono gotowość do oceny stanowiska.', 'zgłoś|zgłasz|podnieś|podnos|gotowoś;stanowisk', 'Zgłoś gotowość do oceny stanowiska.', 'Stanowisko ocenia się bezpośrednio po podniesieniu ręki.', 'zgłaszam gotowość do oceny stanowiska', 'stol', 'reka', ['stanowisko']),
  WAGA_ON(),
  K('odwaz', 'W naczynku wagowym odważono ok. 0,120 g tlenku cynku (do 0,001 g).', 'odważ|naważ|zważ|ważę|waż;zno|tlenek|tlenku|cynk|0.12|0,120', 'Odważ w naczynku wagowym ok. 0,120 g ZnO z dokładnością do 0,001 g.', 'Przebieg 1.1: odważył w naczynku wagowym zgodnie z zasadami ważenia.', 'odważam 0,120 g tlenku cynku w naczynku wagowym', 'waga', 'wazenie', ['waga', 'zglos1'], True),
  K('roztworz', 'Odważkę przeniesiono do kolby miarowej 100 cm³ i roztworzono w 5 cm³ HCl 2 mol/dm³.', 'przenieś|przenoś|przesyp|roztwórz|roztworz|rozpuść|rozpuszcz|dodaj;kolb|miarow|hcl|kwas', 'Przenieś odważkę do kolby miarowej 100 cm³ i roztwórz w 5 cm³ HCl 2 mol/dm³.', 'ZnO + 2HCl → ZnCl₂ + H₂O.', 'przenoszę odważkę do kolby miarowej i roztwarzam w kwasie solnym', 'miarowa', 'przelewanie', ['odwaz'], True, wykl='kresk|uzupełn'),
  K('kreska', 'Kolbę uzupełniono wodą do kreski, zamknięto korkiem i wymieszano.', 'uzupełn|dopełn|dolew|dolej|zamknij|zamknąć|zamyk;kresk|miarow|wod|kork|kolb', 'Uzupełnij kolbę wodą do kreski, zamknij korkiem i wymieszaj.', 'Przebieg 1.4.', 'uzupełniam kolbę wodą do kreski, zamykam i mieszam', 'miarowa', 'przelewanie', ['roztworz']),
  *zestaw('EDTA'),
  K('miano', 'Nastawiono miano EDTA: 25 cm³ roztworu cynku, bufor amonowy, czerń eriochromowa T, dwa miareczkowania do barwy granatowej.', 'miano|nastaw|mianowan|25 cm|roztwor cynku|roztworu cynku', 'Nastaw miano EDTA: 25 cm³ roztworu cynku, bufor amonowy, czerń ET, miareczkuj do barwy granatowej – dwa razy.', 'Etap nie jest punktowany w przebiegu, ale jego wyniki idą do tabeli 1.', 'nastawiam miano EDTA na roztwór cynku, dwa miareczkowania', 'statyw', 'miareczkowanie', ['kreska', 'zglos'], True, stan={'kolba': 'niebieski', 'biuretaPoziom': 0.5, 'kolbaMiejsce': 'biureta'}),
  K('etykieta', 'Na etykiecie roztworu EDTA zapisano wyznaczone stężenie molowe.', 'zapisz|zapis|opisz|opisuj|wpisz|wpisuj|oznacz|naklej;etykiet|stężen|edta|miano', 'Zapisz na etykiecie roztworu EDTA wyznaczone stężenie molowe.', 'Ten roztwór jest titrantem w oznaczaniu cynku – musi mieć zapisane stężenie.', 'zapisuję na etykiecie EDTA wyznaczone stężenie', 'stol', 'siegnij', ['miano']),
  K('pipeta', 'Do kolby stożkowej odpipetowano pipetą jednomiarową 20 cm³ „próbki do badań” (gruszką).', PIPETA + ';20|próbk|badań', 'Odpipetuj pipetą jednomiarową 20 cm³ „próbki do badań” do kolby stożkowej, używając gruszki.', 'Przebieg 2.1.', 'odpipetowuję 20 cm3 próbki do badań gruszką do kolby stożkowej', 'kolba', 'pipetowanie', ['miano'], True, wykl='25|miano|cynku|bufor', stan={'kolba': 'bezbarwny'}),
  K('bufor', 'Kroplami dodano bufor amonowy pod włączonym dygestorium.', 'bufor|amonow', 'Dodaj kroplami bufor amonowy – pod włączonym dygestorium.', 'Przebieg 2.2 i 2.3.', 'dodaję kroplami bufor amonowy pod włączonym dygestorium', 'kolba', 'pipetowanie', ['pipeta'], True),
  K('woda', 'Dodano wodę destylowaną cylindrem miarowym 100 cm³.', 'dodaj|dodaję|wlej|nalej|odmierz;wod|cylind', 'Dodaj wodę destylowaną cylindrem miarowym 100 cm³.', 'Przebieg 2.4.', 'dodaję wodę destylowaną cylindrem 100 cm3', 'kolba', 'przelewanie', ['bufor'], wykl='kresk|kolbę miarow|kolby miarow'),
  K('czern', 'Dodano łyżką szczyptę czerni eriochromowej T.', 'czerń|czerni|eriochrom|wskaźnik', 'Dodaj łyżką do odczynników szczyptę czerni eriochromowej T.', 'Przebieg 2.5.', 'dodaję łyżką szczyptę czerni eriochromowej T', 'kolba', 'pipetowanie', ['woda'], True, stan={'kolba': 'fioletowy'}),
  K('miareczkuj', 'Miareczkowano EDTA do zmiany barwy na granatową/niebieską.', 'miareczk|titruj|titrac', 'Miareczkuj EDTA do zmiany barwy na granatową/niebieską.', 'Przebieg 2.6.', 'miareczkuję EDTA do granatowej barwy', 'statyw', 'miareczkowanie', ['czern'], True, wykl='zestaw|montuj|powtórz|drug|kolejn|jeszcze|ponown|miano|nastaw', stan={'kolba': 'niebieski', 'biuretaPoziom': 0.35, 'kolbaMiejsce': 'biureta'}),
  W('odczyt', 'odczytuję objętość z biurety', wymaga=['miareczkuj']),
  K('powtorz', 'Wykonano drugie miareczkowanie próbki do badań.', 'powtórz|powtarz|ponown|jeszcze|kolejn|drug|dwa razy|równoleg|następn', 'Wykonaj drugie miareczkowanie próbki do badań.', 'Do wyniku potrzebne są co najmniej dwa miareczkowania.', 'powtarzam oznaczenie drugi raz', 'kolba', 'pipetowanie', ['odczyt'], True, stan={'kolby': 2}),
  *porzadki(['powtorz']),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', 'nastawiane'], 'wskaznik': ['czerń', 'eriochromowa T'], 'masaWagi': 'mzno', 'odczytBiureta': 'w1', 'kartaPo': 'odczyt', 'wyposazenie': ['miarowa']},
 'karta': {
  'tytul': 'Karta – cynk, miano EDTA (zadanie 02)',
  'losuj': [{'id': 'cedta', 'od': 0.0185, 'do': 0.0215}, {'id': 'mzno', 'od': 0.114, 'do': 0.126, 'miejsca': 3}, {'id': 'mzn', 'od': 170, 'do': 222}] +
           [{'id': f'w{i}', 'wzor': 'mzno/(cedta*81.37*4)*1000', 'szum': 0.04, 'krok': 0.1, 'miejsca': 1} for i in (1, 2)] +
           [{'id': f'u{i}', 'wzor': 'mzn/1000/(cedta*65.37*10)*1000', 'szum': 0.04, 'krok': 0.1, 'miejsca': 1} for i in (1, 2)],
  'odczyty': [waga('mzno', 'Waga – odważka ZnO', 3), biur('w1', 'Biureta – miano 1'), biur('w2', 'Biureta – miano 2'), biur('u1', 'Biureta – próbka 1'), biur('u2', 'Biureta – próbka 2')],
  'sekcje': [
   {'tytul': 'Tabela 1. Dokumentacja z nastawiania miana roztworu EDTA', 'opis': 'cm³ do 0,1; dm³ do 0,0001; CEDTA do 0,0001 mol/dm³.', 'pola': [pole('mz', 'Masa odważki ZnO mZnO =', 'g', 'kr'), pole('w1', 'V₁ =', 'cm³', 'kr'), pole('w2', 'V₂ =', 'cm³', 'kr'), pole('wd1', 'V₁ =', 'dm³', 'kr'), pole('wd2', 'V₂ =', 'dm³', 'kr'), pole('wsr', 'VEDTA (średnia) =', 'dm³', 'kr'), pole('mmzno', 'MZnO =', 'g/mol', 'kr'), pole('wsp1', 'Współmierność kolby miarowej i pipety =', None, 'kr'), pole('c', 'CEDTA =', 'mol/dm³', 'kr')]},
   {'tytul': 'Tabela 2. Dokumentacja z oznaczania zawartości cynku', 'pola': [pole('c2', 'Stężenie molowe roztworu EDTA CEDTA =', 'mol/dm³', 'kr'), pole('u1', 'V₁ =', 'cm³', 'kr'), pole('u2', 'V₂ =', 'cm³', 'kr'), pole('ud1', 'V₁ =', 'dm³', 'kr'), pole('ud2', 'V₂ =', 'dm³', 'kr'), pole('usr', 'VEDTA (średnia) =', 'dm³', 'kr'), pole('mmzn', 'MZn =', 'g/mol', 'kr'), pole('wsp2', 'Współmierność kolby miarowej i pipety =', None, 'kr'), pole('mg', 'Zawartość cynku mZn =', 'g', 'kr'), pole('mmg', 'Zawartość cynku mZn =', 'mg', 'kr')]}],
  'kryteria': [
   kr('Masa odważki ZnO z dokładnością do 0,001 g (ok. 0,120 g)', 'Rezultat 2.1–2.2.', liczba('mz', 'mzno', 0.0005), miejsca('mz', 3)),
   kr('Miano: V₁, V₂ w cm³ (do 0,1) i w dm³ (do 0,0001)', 'Rezultat 2.3–2.5.', liczba('w1', 'w1', 0.05), liczba('w2', 'w2', 0.05), liczba('wd1', '$w1/1000', 0.00006), liczba('wd2', '$w2/1000', 0.00006), miejsca('w1', 1), miejsca('wd1', 4)),
   kr('VEDTA – średnia z wyników różniących się najwyżej o 0,2 cm³', 'Rezultat 2.6.', {'typ': 'rozrzut', 'pola': ['w1', 'w2'], 'max': 0.2}, liczba('wsr', 'sr($wd1,$wd2)', 0.00006)),
   kr('MZnO = 81,37 g/mol i współmierność 4', 'Rezultat 2.7–2.8.', liczba('mmzno', '81.37', 0.005), liczba('wsp1', '4', 0.01)),
   kr('CEDTA = mZnO / (VEDTA · MZnO · 4), do 0,0001', 'Rezultat 2.9–2.10.', liczba('c', '$mz/($wsr*81.37*4)', 0.00011), miejsca('c', 4), pokaz=('$mz/($wsr*81.37*4)', 4, ' mol/dm³')),
   kr('Tabela 2: stężenie EDTA przepisane z tabeli 1', 'To samo CEDTA, które wyznaczyłaś.', liczba('c2', '$c', 0.00006)),
   kr('Oznaczanie: V₁, V₂ w cm³ i dm³', 'Rezultat 3.1–3.3.', liczba('u1', 'u1', 0.05), liczba('u2', 'u2', 0.05), liczba('ud1', '$u1/1000', 0.00006), liczba('ud2', '$u2/1000', 0.00006), miejsca('u1', 1), miejsca('ud1', 4)),
   kr('VEDTA – średnia (różnica ≤ 0,2 cm³)', 'Rezultat 3.4.', {'typ': 'rozrzut', 'pola': ['u1', 'u2'], 'max': 0.2}, liczba('usr', 'sr($ud1,$ud2)', 0.00006)),
   kr('MZn = 65,37 g/mol i współmierność 10', 'Rezultat 3.5–3.6.', liczba('mmzn', '65.37', 0.005), liczba('wsp2', '10', 0.01)),
   kr('mZn = CEDTA · VEDTA · MZn · 10: w g (do 0,001) i w mg (do całości)', 'Rezultat 3.7–3.8.', liczba('mg', '$c*$usr*65.37*10', 0.0011), miejsca('mg', 3), liczba('mmg', '$mg*1000', 1.1), miejsca('mmg', 0), pokaz=('$c*$usr*65.37*10*1000', 0, ' mg')),
  ]},
}
zapisz('32-cynk-miano-edta.json', P)
print('ok 31-32')

# ───────────────────────── 33. Twardość ogólna wody (wersenianowa) – CHM.04 styczeń 2025, zadanie 02 (z arkusza CKE)
P = {
 'id': '33-twardosc-wersenian', 'tytul': 'Twardość ogólna wody – metoda wersenianowa', 'zrodlo': 'CHM.04 – styczeń 2025, zadanie 02', 'metoda': 'Kompleksometria – EDTA 0,01 mol/dm³, czerń eriochromowa T, bufor pH 10', 'czasMinut': 180,
 'protokol': [
  {'tytul': 'Zadanie egzaminacyjne', 'tresc': 'Korzystając z zamieszczonej w arkuszu egzaminacyjnym procedury, wykonaj oznaczenie twardości ogólnej próbki wody metodą wersenianową.\nW Tabeli 1. sporządź wykaz sprzętu laboratoryjnego i odczynników chemicznych niezbędnych do wykonania oznaczenia.\nZmontuj zestaw do miareczkowania, napełnij biuretę titrantem.\nZgłoś Przewodniczącemu Zespołu Nadzorującego (ZN) przez podniesienie ręki, gotowość do oceny przygotowanego zestawu do miareczkowania.\nWykonaj oznaczenie, a otrzymane wyniki i obliczenia zapisz w Tabeli 2.\nDokonaj oceny badanej próbki wody na podstawie uzyskanych wyników i podanej normy – uzupełnij Tabelę 3.\nPodczas wykonywania oznaczenia pamiętaj o zasadach organizacji pracy, przepisach bhp i ppoż. Uporządkuj stanowisko pracy po zakończeniu zadania.\nCzas przeznaczony na wykonanie zadania wynosi 180 minut.\nOcenie podlegać będą 4 rezultaty:\n- wykaz sprzętu laboratoryjnego i odczynników chemicznych niezbędnych do wykonania oznaczenia - Tabela 1.,\n- zmontowany zestaw do miareczkowania i biureta napełniona titrantem,\n- dokumentacja z przeprowadzonych badań analitycznych - Tabela 2.,\n- ocena badanej próbki wody na podstawie uzyskanych wyników i normy - Tabela 3.,\noraz przebieg wykonania oznaczenia.'},
  {'tytul': 'Procedura', 'tresc': 'I. Zasada metody\nMetoda wersenianowa oznaczania twardości wody jest metodą kompleksometryczną, polegającą na miareczkowaniu jonów wapnia i magnezu mianowanym roztworem soli EDTA (soli disodowej kwasu etylenodiaminotetraoctowego) wobec czerni eriochromowej T jako wskaźnika.\nII. Wykonanie oznaczenia\nDo kolby stożkowej odmierzyć pipetą 50 cm³ próbki wody, dodać 4 cm³ roztworu buforowego o pH=10 i szczyptę czerni eriochromowej T. Miareczkować niezwłocznie mianowanym roztworem EDTA o stężeniu 0,01 mol/dm³ do trwałej zmiany zabarwienia z fioletowego na niebieski.\nWykonać trzy oznaczenia.\nIII. Obliczenia\nObjętość zużytego titranta (Vt) obliczyć jako średnią arytmetyczną z trzech wyników miareczkowania, między którymi różnica nie przekracza 0,2 cm³. Wynik należy podać z dokładnością do 0,1 cm³.\nX = Ct · Vt / Vp [mol/dm³]\n- Ct – stężenie molowe titranta (roztworu EDTA) [mol/dm³]\n- Vt – objętość zużytego titranta [cm³]\n- Vp – objętość próbki wody [cm³]\nTOG = X · M · 1000 [mg CaCO₃/dm³]\n- M – masa molowa CaCO₃ (100 g/mol)\nIV. Norma\nTwardość ogólna wody wymagana według normy wynosi 60–500 mg CaCO₃/dm³.\nUporządkowanie stanowiska pracy\nPo zakończeniu prac należy uporządkować stanowisko. Rozmontować i uporządkować zestaw do miareczkowania. Mieszaniny poreakcyjne przelać do pojemnika na odpady ciekłe. Niezużyte odczynniki chemiczne, próbkę i wodę destylowaną pozostawić na stanowisku.'}],
 'kroki': [
  pip_w('pipeta', 50, wykl='bufor|czerń|edta'),
  dod_w('bufor', 'Dodano 4 cm³ roztworu buforowego o pH=10.', 'bufor|amonow|ph 10|ph=10', 'Dodaj 4 cm³ roztworu buforowego o pH = 10.', 'Kompleksy Ca²⁺ i Mg²⁺ z EDTA są trwałe w pH ok. 10.', 'dodaję 4 cm3 buforu o pH 10', ['pipeta'], anim='przelewanie'),
  dod_w('czern', 'Dodano szczyptę czerni eriochromowej T – roztwór fioletowy.', 'czerń|czerni|eriochrom|wskaźnik', 'Dodaj szczyptę czerni eriochromowej T.', 'Wskaźnik z jonami Ca²⁺ i Mg²⁺ jest fioletowy, wolny – niebieski.', 'dodaję szczyptę czerni eriochromowej T', ['bufor'], kolor='fioletowy'),
  *zestaw('EDTA 0,01 mol/dm³'),
  miar_w('miareczkuj', 'niebieski', 'Niezwłocznie miareczkowano EDTA do trwałej zmiany barwy z fioletowej na niebieską.', 'Miareczkuj niezwłocznie EDTA do trwałej zmiany barwy z fioletowej na niebieską.', 'EDTA wiąże Ca²⁺ i Mg²⁺; gdy zabraknie wolnych jonów, wskaźnik staje się niebieski.', 'miareczkuję EDTA do niebieskiej barwy', ['zglos', 'czern']),
  odczyt_w('odczyt', 'EDTA', ['miareczkuj']),
  powt_w(['odczyt'], 'Wykonano trzy oznaczenia.'),
  *porzadki(['powtorz'], waga=False),
 ],
 'bledy': BLEDY,
 'scena': {'titrant': ['EDTA', '0,01 mol/dm³'], 'wskaznik': ['czerń', 'eriochromowa T'], 'odczytBiureta': 'v1', 'kartaPo': 'odczyt'},
 'karta': {
  'tytul': 'Karta – twardość ogólna wody (zadanie 02)',
  'losuj': [{'id': 'tog', 'od': 120, 'do': 540}] + [{'id': f'v{i}', 'wzor': 'tog/(100*1000)*50/0.01', 'szum': 0.04, 'krok': 0.1, 'miejsca': 1} for i in (1, 2, 3)],
  'odczyty': [biur('v1', 'Biureta – oznaczenie 1'), biur('v2', 'Biureta – oznaczenie 2'), biur('v3', 'Biureta – oznaczenie 3'), info('Norma', 'twardość ogólna 60–500 mg CaCO₃/dm³')],
  'sekcje': [
   tab_sprzet('Tabela 1. Wykaz sprzętu laboratoryjnego i odczynników chemicznych niezbędnych do wykonania oznaczenia', 'Sprzęt miarowy z pojemnością; odczynniki: wzór/nazwa, jeżeli dotyczy – stężenie, pH, zagrożenia.', [('Sprzęt miarowy (pojemność)', 'km'), ('Sprzęt pomocniczy', 'kp'), ('Odczynniki chemiczne', 'ko')], 6),
   {'tytul': 'Tabela 2. Dokumentacja z przeprowadzonych badań analitycznych', 'opis': 'Objętości z dokładnością do 0,1 cm³.', 'pola': [pole('v1', 'V₁ =', 'cm³', 'kr'), pole('v2', 'V₂ =', 'cm³', 'kr'), pole('v3', 'V₃ =', 'cm³', 'kr'), pole('vt', 'Vt (średnia) =', 'cm³', 'kr')]},
   {'tytul': 'Tabela 3. Ocena badanej próbki wody na podstawie uzyskanych wyników i normy', 'opis': 'Wynik twardości ogólnej podaj z dokładnością do 10 mg CaCO₃/dm³.', 'pola': [pole('x', 'Sumaryczna zawartość jonów wapnia i magnezu w próbce wody wynosi', 'mol/dm³', 'sr'), pole('tog', 'Twardość ogólna próbki wody wynosi', 'mg CaCO₃/dm³', 'kr'), pole('wniosek', 'Próbka wody (spełnia wymagania / nie spełnia wymagań) określone w normie:', szer='max')]}],
  'kryteria': [
   kr('Sprzęt miarowy: pipeta 50 cm³ i biureta', 'Z pojemnością.', wz(['pipet'], ['50'], wiersze('km', n=6)), ls(kol('km', 6), ['biuret'], 1)),
   kr('Sprzęt pomocniczy – co najmniej 4 z: kolba stożkowa, statyw, łapa, lejek, łyżeczka, zlewka, tryskawka, gruszka', '', ls(kol('kp', 6), ['kolb', 'statyw', 'łap', 'lejek', 'łyżecz', 'zlewk', 'tryskawk', ['gruszk', 'pompk']], 4)),
   kr('Odczynniki: EDTA 0,01 mol/dm³, bufor pH 10, czerń eriochromowa T', '', wz(['edta', 'wersenian'], ['0.01'], wiersze('ko', n=6)), wz(['bufor'], ['10'], wiersze('ko', n=6)), wz(['czerń', 'eriochrom'], [], wiersze('ko', n=6))),
   kr('Trzy objętości titranta zgodne z odczytem, do 0,1 cm³', 'Dolny menisk.', *[liczba(f'v{i}', f'v{i}', 0.05) for i in (1, 2, 3)], *[miejsca(f'v{i}', 1) for i in (1, 2, 3)]),
   kr('Średnia Vt z wyników różniących się najwyżej o 0,2 cm³, do 0,1', '', {'typ': 'rozrzut', 'pola': ['v1', 'v2', 'v3'], 'max': 0.2}, liczba('vt', 'sr($v1,$v2,$v3)', 0.06), miejsca('vt', 1)),
   kr('Zawartość jonów Ca i Mg: X = Ct · Vt / Vp', 'X = 0,01 · Vt / 50.', liczba('x', '0.01*$vt/50', 0.000011), pokaz=('0.01*$vt/50', 5, ' mol/dm³')),
   kr('Twardość ogólna TOG = X · 100 · 1000, do 10 mg', '', liczba('tog', '$x*100*1000', 6), pokaz=('$x*100*1000', 0, ' mg CaCO₃/dm³')),
   kr('Porównanie z normą (60–500 mg CaCO₃/dm³)', '', {'typ': 'wybor', 'pole': 'wniosek', 'wzor': 'min($tog-60,500-$tog)+0.000001', 'tak': ['spełnia'], 'nie': ['nie spełnia']}),
  ]},
}
zapisz('33-twardosc-wersenian.json', P)
print('ok 33')

# Oryginalne arkusze CKE (strony jako obrazy w public/zasoby/arkusze/<id>/s-N.jpg) – cały arkusz z wszystkimi tabelami.
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    katalog = os.path.join(os.path.dirname(__file__), '..', 'public', 'zasoby', 'arkusze', plik[:-5])
    if os.path.isdir(katalog):
        d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
        d['arkuszStron'] = len([f for f in os.listdir(katalog) if f.endswith('.jpg')])
        zapisz(plik, d)
print('ok arkusze')

# ═════════════════════════ Rozwiązanie krok po kroku na liczbach gracza (arkusz wzorcowy)
# {$pole|miejsca} – wartość z arkusza wzorcowego (policzona z odczytów gracza), {pomiar|miejsca} – odczyt z przyrządu.
R = {
 '01-mydlo-naoh': [
  '1. Objętość z cm³ na dm³ – dzielisz przez 1000: próbka 1: {$v1|2} cm³ = {$vd1|5} dm³ (tak samo próbki 2 i 3: {$vd2|5} i {$vd3|5} dm³).',
  '2. Liczba moli HCl w zużytym titrancie (stężenie 0,01 mol/dm³):',
  '~1 dm³ — 0,01 mol HCl | {$vd1|5} dm³ — n',
  'n = {$vd1|5} · 0,01 = {$vd1*0.01|7} mol HCl. Z równania NaOH + HCl → NaCl + H₂O: n NaOH = n HCl.',
  '3. Masa NaOH (M = 40 g/mol):',
  '~1 mol — 40 g | {$vd1*0.01|7} mol — a',
  'a = {$vd1*0.01|7} · 40 = {$vd1*0.01*40|6} g NaOH',
  '4. Zawartość procentowa w próbce mydła o masie {$m1|2} g:',
  '~{$m1|2} g — 100% | {$vd1*0.01*40|6} g — X₁',
  'X₁ = {$vd1*0.01*40|6} · 100 / {$m1|2} = {$x1|2}%. Tak samo: X₂ = {$x2|2}%, X₃ = {$x3|2}%.',
  '5. Średnia: ({$x1|2} + {$x2|2} + {$x3|2}) / 3 = {$xsr|2}%.',
  '6. Odczyn: papierek pokazał pH ok. {$ph|0} – powyżej 7, więc odczyn zasadowy.'],
 '02-ibuprofen': [
  '1. Ibuprofen reaguje z NaOH 1 : 1. Liczba mmoli NaOH (0,1 mol/dm³ = 0,1 mmol/cm³) w próbce 1: {$v1|2} cm³ · 0,1 = {$v1*0.1|3} mmol.',
  '2. Masa ibuprofenu w próbce (M = 206,28 mg/mmol):',
  '~1 mmol — 206,28 mg | {$v1*0.1|3} mmol — a',
  'a = {$v1*0.1*206.28|1} mg w próbce o masie {$m1|3} g.',
  '3. Przeliczenie na całą tabletkę o masie {$mt|3} g:',
  '~{$m1|3} g próbki — {$v1*0.1*206.28|1} mg | {$mt|3} g tabletki — X₁',
  'X₁ = {$x1|1} mg. Tak samo próbka 2: X₂ = {$x2|1} mg.',
  '4. Średnia: ({$x1|1} + {$x2|1}) / 2 = {$xsr|1} mg w tabletce.',
  '5. Błąd bezwzględny: |400 − {$xsr|1}| = {$db|1} mg; błąd względny: {$db|1} / 400 · 100% = {$dw|2}%.'],
 '03-wodoroweglan': [
  '1. NaHCO₃ + HCl → NaCl + H₂O + CO₂ – reagują 1 : 1. Stężenie HCl 1 mol/dm³, czyli 1 mmol/cm³.',
  '2. Próbka 1: {$v1|2} cm³ HCl = {$v1|2} mmol HCl = {$v1|2} mmol NaHCO₃.',
  '3. Masa NaHCO₃ (M = 84 g/mol = 0,084 g/mmol):',
  '~1 mmol — 0,084 g | {$v1|2} mmol — a',
  'a = {$v1*0.084|4} g NaHCO₃ w odważce {$m1|2} g.',
  '~{$m1|2} g — 100% | {$v1*0.084|4} g — X₁',
  'X₁ = {$x1|2}%. Tak samo: X₂ = {$x2|2}%, X₃ = {$x3|2}%.',
  '4. Średnia: {$xsr|2}%. Wymaganie 99,00–101,00% – substancja {$wniosek}.',
  '5. pH roztworu: {$ph|1} – odczyn słabo zasadowy.'],
 '04-tlenek-cynku': [
  '1. Objętości EDTA w dm³: {$v1|1} cm³ = {$vd1|4} dm³, {$v2|1} cm³ = {$vd2|4} dm³; średnia {$vsr|5} dm³.',
  '2. Moli EDTA = moli Zn (reakcja 1 : 1), stężenie EDTA 0,05 mol/dm³:',
  '~1 dm³ — 0,05 mol | {$vsr|5} dm³ — n',
  'n = {$vsr*0.05|7} mol – tyle ZnO jest w 25 cm³ roztworu.',
  '3. Cała próbka była w 100 cm³, czyli 4 razy więcej (W = 4): {$vsr*0.05*4|7} mol ZnO.',
  '4. Masa ZnO (M = 81,37 g/mol):',
  '~1 mol — 81,37 g | {$vsr*0.05*4|7} mol — m ZnO',
  'm ZnO = {$mzno|4} g',
  '5. Zawartość procentowa w paście o masie {$m|2} g:',
  '~{$m|2} g — 100% | {$mzno|4} g — X',
  'X = {$proc|2}%. Etykieta: 25% ± 0,5% – zawartość {$ocena}.'],
 '05-nacl-mohr': [
  '1. NaCl + AgNO₃ → AgCl↓ + NaNO₃ – reagują 1 : 1. Do kolby 100 cm³ dałaś 25 cm³ marynaty, a do miareczkowania bierzesz 10 cm³ – to 2,5 cm³ (≈ 2,5 g) marynaty.',
  '2. Moli AgNO₃ (0,1 mol/dm³ = 0,1 mmol/cm³) w próbce 1: {$v1|2} · 0,1 = {$v1*0.1|3} mmol = tyle samo mmol NaCl.',
  '3. Masa NaCl (0,05845 g/mmol): {$v1*0.1|3} · 0,05845 = {$v1*0.1*0.05845|5} g.',
  '~2,5 cm³ (≈ 2,5 g) marynaty — 100% | {$v1*0.1*0.05845|5} g — X₁',
  'X₁ = {$x1|2}%. Tak samo: X₂ = {$x2|2}%, X₃ = {$x3|2}%.',
  '4. W gramach na 1 kg: 1% = 10 g/kg, więc {$x1|2}% = {$g1|1} g/kg (i {$g2|1}, {$g3|1} g/kg).',
  '5. Średnia: {$xsr|2}% = {$gsr|1} g/kg. Etykieta 10 g/kg (±1) – wynik {$wniosek}.'],
 '06-tlen-winkler': [
  '1. Średnia objętość tiosiarczanu: ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³.',
  '2. 1 cm³ Na₂S₂O₃ 0,025 mol/dm³ odpowiada 0,2 mg O₂. Próbka 100 cm³:',
  '~1 cm³ titranta — 0,2 mg O₂ | {$vsr|2} cm³ — a',
  'a = {$vsr*0.2|3} mg O₂ w 100 cm³.',
  '~100 cm³ — {$vsr*0.2|3} mg | 1000 cm³ — X',
  'X = {$x|1} mg O₂/dm³',
  '3. Nasycenie tlenem: w {$t|0} °C rozpuszczalność tlenu (tabela A) to {$xt|2} mg/dm³.',
  '~{$xt|2} mg/dm³ — 100% | {$x|1} mg/dm³ — Xn',
  'Xn = {$xn|1}%.',
  '4. Klasy z tabeli B: dla tlenu klasa {$kt|0}, dla pH klasa {$kph|0}. Woda ma klasę gorszego wyniku: {$ocena|0}.'],
 '07-ocet': [
  '1. Z krzywej miareczkowania: punkt końcowy (największy skok pH) przy V = {$vpk|2} cm³ NaOH.',
  '2. CH₃COOH + NaOH → CH₃COONa + H₂O – reagują 1 : 1. Liczba mmoli NaOH = mmoli kwasu: {$vpk|2} cm³ · 0,250 mmol/cm³ = {$vpk*0.25|4} mmol.',
  '3. Masa kwasu w miareczkowanej porcji (60,05 mg/mmol):',
  '~1 mmol — 60,05 mg | {$vpk*0.25|4} mmol — a',
  'a = {$vpk*0.25*60.05|1} mg. Współmierność kolby i pipety 5, czyli w całej próbce: {$vpk*0.25*60.05*5|1} mg.',
  '4. Wzór z procedury: X = V · C · M · 5 / 100 = {$vpk|2} · 0,250 · 60,05 · 5 / 100 = {$xpot|2}%.',
  '5. Wobec wskaźnika: średnia objętość ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³ → X = {$vsr|2} · 0,250 · 60,05 · 5 / 100 = {$xwsk|2}%. Deklaracja: {$dekl|0}%.'],
 '08-fosfor': [
  '1. Pierwszy punkt końcowy (oranż): {$v1|2} cm³ NaOH 0,1 mol/dm³ – 1 cm³ odpowiada 0,007098 g P₂O₅ (wolny kwas).',
  '~1 cm³ — 0,007098 g | {$v1|2} cm³ — a',
  'a = {$v1*0.007098|5} g; z całej próbki (× 5 – miareczkowano 1/5): {$v1*0.007098*5|4} g.',
  '~{$m|3} g nawozu — 100% | {$v1*0.007098*5|4} g — X₁',
  'X₁ = {$x1|1}%.',
  '2. Drugi punkt (fenoloftaleina): {$v2|2} cm³, 1 cm³ odpowiada 0,017745 g → X₂ = {$v2|2} · 0,017745 · 5 / {$m|3} · 100 = {$x2|1}%.'],
 '09-refraktometria': [
  '1. Średnia z trzech odczytów soku: ({$n1|4} + {$n2|4} + {$n3|4}) / 3 = {$nsr|4}.',
  '2. Poprawka na temperaturę {$t|0} °C: 0,0002 · ({$t|0} − 20) = {$popr|4}; nD20 = {$nsr|4} + {$popr|4} = {$n20|4}.',
  '3. Proporcja między wodą (0%) a wzorcem (10%):',
  '~({$nwz|4} − {$nw|4}) = {$nwz-$nw|4} — 10% | ({$n20|4} − {$nw|4}) = {$n20-$nw|4} — X',
  'X = 10 · {$n20-$nw|4} / {$nwz-$nw|4} = {$xc|1}%.',
  '4. Wymaganie: co najmniej 11,2% – sok {$wniosek}.'],
 '10-polarymetria': [
  '1. Średni kąt: ({$a1|2} + {$a2|2} + {$a3|2}) / 3 = {$asr|2}°.',
  '2. Roztwór 1 g/100 cm³ w rurce 2 dm skręca o 66,5 · 2 / 100 = 1,33°:',
  '~1,33° — 1 g/100 cm³ | {$asr|2}° — c',
  'c = {$c|1} g/100 cm³ w roztworze mierzonym.',
  '3. Syrop rozcieńczono 4 razy (25 → 100 cm³): {$c|1} · 4 = {$cs|1} g/100 cm³.',
  '4. Etykieta: 60 ± 2 g/100 cm³ – wynik {$wniosek}.'],
 '12-refraktometria-bialko': [
  '1. Różnice Δn = nD wzorca − nD wody ({$nw|4}): {$d1|4}, {$d2|4}, {$d3|4}, {$d4|4}.',
  '2. Na 1 g/100 cm³: wzorzec 2 g → {$d1|4} / 2 = {$k1|6} (i {$k2|6}, {$k3|6}, {$k4|6}); a = średnia = {$a|6}.',
  '3. Próbka: średnie nD = {$xsr|4}, Δn = {$xsr-$nw|4}.',
  '~{$a|6} — 1 g/100 cm³ | {$xsr-$nw|4} — c',
  'c = {$c|1} g/100 cm³. Deklaracja 6,0 ± 0,3 – wynik {$wniosek}.'],
 '13-refraktometria-identyfikacja': [
  '1. Średnia: {$xsr|4}. Poprawka 0,0004 · ({$t|0} − 20) = {$popr|4}; nD20 = {$n20|4}.',
  '2. Najbliższa wartość w tabeli: {$ciecz} (nD20 = {ntab|4}).',
  '3. Różnica: |{$n20|4} − {ntab|4}| = {$roznica|4}. Granica czystości 0,0005 – ciecz {$wniosek}.'],
 '14-polarymetria-glukoza': [
  '1. Średni kąt: {$asr|2}°. Glukoza 1 g/100 cm³ w rurce 2 dm: 52,7 · 2 / 100 = 1,054°.',
  '~1,054° — 1 g/100 cm³ | {$asr|2}° — c',
  'c = {$c|2} g/100 cm³.',
  '2. Odchylenie: ({$c|2} − 5,00) / 5,00 · 100% = {$odch|1}%. Dopuszczalne ±5% – płyn {$wniosek}.'],
 '15-polarymetria-identyfikacja': [
  '1. Średni kąt: {$asr|2}°.',
  '2. [α] dotyczy rurki 1 dm i 100 g/100 cm³; masz 2 dm i 10 g/100 cm³:',
  '~2 dm, 10 g/100 cm³ — {$asr|2}° | 1 dm, 100 g/100 cm³ — [α]',
  '[α] = {$asr|2} · (1/2) · (100/10) = {$sk|1}.',
  '3. Najbliższa wartość w tabeli: {$cukier}.'],
 '16-spektrofotometria-kmno4': [
  '1. Największa absorbancja w widmie jest przy 525 nm – to λmax.',
  '2. Krzywa: wzorzec 4 mg/dm³ → {$A1|3} / 4 = {$k1|3} (i {$k2|3}, {$k3|3}, {$k4|3}, {$k5|3}); a = {$a|3}.',
  '~{$a|3} — 1 mg/dm³ | {$Ax|3} — c',
  'c w kolbie = {$ck|1} mg/dm³.',
  '3. Rozcieńczenie 20 → 50 cm³ (2,5 raza): {$ck|1} · 2,5 = {$cp|1} mg/dm³. Deklaracja 40 ± 2 – wynik {$wniosek}.'],
 '17-spektrofotometria-bialko': [
  '1. Krzywa: wzorzec 2 mg → {$A1|3} / 2 = {$k1|3} (i {$k2|3}, {$k3|3}, {$k4|3}, {$k5|3}); a = {$a|3}.',
  '~{$a|3} — 1 mg | {$Ax|3} — m',
  'm = {$mp|2} mg białka w 1 cm³ rozcieńczenia.',
  '2. Surowicę rozcieńczono 10 razy: {$mp|2} · 10 = {$cs|1} mg/cm³ = {$cs|1} g/dm³.',
  '3. Norma 60–80 g/dm³ – wynik {$wniosek}.'],
}

R.update({
 '25-woda-utleniona': [
  '1. Średnia z wyników zgodnych (różnica ≤ 0,2 cm³): ({$v1|2} + {$v2|2} + {$v3|2}) / 3 = {$vsr|2} cm³.',
  '2. Reakcja: 2MnO₄⁻ + 5H₂O₂ + 6H⁺ → 2Mn²⁺ + 5O₂ + 8H₂O. 1 cm³ KMnO₄ 0,02 mol/dm³ = 0,02 mmol MnO₄⁻, co odpowiada 0,05 mmol H₂O₂ = 0,0017 g. Stąd we wzorze C · 0,085 = 0,02 · 0,085 = 0,0017 g na 1 cm³.',
  '~1 cm³ KMnO₄ — 0,0017 g H₂O₂ | {$vsr|2} cm³ — a',
  'a = {$vsr*0.0017|5} g H₂O₂ w 10 cm³ roztworu (Vp).',
  '3. Współmierność W = 10 (10 cm³ z kolby 100 cm³): w całej odważce {$vsr*0.0017*10|4} g H₂O₂.',
  '4. Wzór z procedury: CW = 0,02 · {$vsr|2} · 0,085 · 10 · 100% / 10 = {$cw|1}%.',
  '5. Norma 2,5–3,5% – preparat {$wniosek}.'],
 '26-calcium': [
  '1. Średnia objętość EDTA: ({$v1|2} + {$v2|2} + {$v3|2}) / 3 = {$vsr|2} cm³.',
  '2. Ca²⁺ + H₂Y²⁻ → CaY²⁻ + 2H⁺ – 1 : 1. EDTA: {$vsr|2} cm³ · 0,02 mmol/cm³ = {$vsr*0.02|4} mmol Ca w 20 cm³.',
  '~1 mmol Ca — 40 mg | {$vsr*0.02|4} mmol — a',
  'a = {$vsr*0.02*40|2} mg w 20 cm³; współmierność 10 (200 : 20): m = {$vsr*0.02*40|2} · 10 = {$m|0} mg wapnia w tabletce.',
  '~{$mt|0} mg tabletki — 100% | {$m|0} mg — x',
  'x = {$proc|1}%.',
  '3. Producent: 300 mg; wynik {$m|0} mg – {$wniosek}.'],
 '27-cuso4-widmo': [
  '1. Masa CuSO₄·5H₂O: n = c · V = 0,1 mol/dm³ · 0,05 dm³ = 0,005 mol.',
  '~1 mol — 249,68 g | 0,005 mol — m',
  'm = 0,005 · 249,68 = 1,2484 ≈ {$mobl|2} g.',
  '2. Absorbancje: 790 nm – {$A1|3}, 800 nm – {$A2|3}, 810 nm – {$A3|3}, 820 nm – {$A4|3}, 830 nm – {$A5|3}.',
  '3. λmax to długość fali o największej absorbancji (szczyt wykresu): {lm|0} nm.'],
 '28-sol-fizjologiczna': [
  '1. Średnia objętość AgNO₃: ({$v1|2} + {$v2|2} + {$v3|2}) / 3 = {$vsr|2} cm³.',
  '2. Ag⁺ + Cl⁻ → AgCl↓ – 1 : 1. AgNO₃: {$vsr|2} · 0,01 = {$vsr*0.01|5} mmol Cl⁻ w 25 cm³.',
  '~1 mmol Cl⁻ — 35,45 mg | {$vsr*0.01|5} mmol — a',
  'a = {$vsr*0.01*35.45|3} mg; współmierność W = 4 (100 : 25): mCl⁻ = {$mcl|1} mg w 5 cm³ soli.',
  '3. Przeliczenie na NaCl (58,45 g/mol na 35,45 g/mol Cl):',
  '~35,45 mg Cl — 58,45 mg NaCl | {$mcl|1} mg — mNaCl',
  'mNaCl = {$mcl*58.45/35.45|1} mg. 5 cm³ soli = 5 g = 5000 mg (gęstość 1 g/cm³):',
  '~5000 mg — 100% | {$mcl*58.45/35.45|1} mg — Cp',
  'Cp = {$cpn|1}% – deklaracja 0,9%: preparat {$ocena}.'],
 '30-proszek-tlen': [
  '1. Reakcje: aktywny tlen utlenia I⁻ do I₂, a jod odmiareczkowujesz: I₂ + 2S₂O₃²⁻ → 2I⁻ + S₄O₆²⁻.',
  '3. Odważka 1: X₁ = V₁ · C · 0,08 / m₁ · 100% = {$v1|2} · 0,1000 · 0,08 / {$m1|1} · 100% = {$x1|1}%.',
  '4. Odważka 2: X₂ = {$v2|2} · 0,1000 · 0,08 / {$m2|1} · 100% = {$x2|1}%.',
  '5. Średnia: ({$x1|1} + {$x2|1}) / 2 = {$xsr|1}%.',
  '6. pH: ({$p1|1} + {$p2|1} + {$p3|1}) / 3 = {$psr|1}.',
  '7. Ocena: tlen {$xsr|1}% (producent 5,0–15,0%) i pH {$psr|1} (norma < 11,0) – {$wniosek}.'],
 '31-spirytus-salicylowy': [
  '1. Kwas salicylowy reaguje z NaOH 1 : 1 (C₇H₆O₃ + NaOH → C₇H₅O₃Na + H₂O); 1 cm³ NaOH 0,1 mol/dm³ odpowiada 0,0138 g kwasu (0,1 mmol · 138 mg/mmol).',
  '~1 cm³ NaOH — 0,0138 g kwasu | {$v1|2} cm³ — a',
  'a = {$v1*0.0138|4} g w odważce {$m1|3} g.',
  '~{$m1|3} g — 100% | {$v1*0.0138|4} g — C₁',
  'C₁ = {$c1|2}%. Tak samo: C₂ = {$c2|2}%, C₃ = {$c3|2}%.',
  '2. Średnia (wyniki różniące się ≤ 0,05%): {$csr|1}% – wymaganie 1,9–2,1%: preparat {$wniosek}.'],
 '32-cynk-miano-edta': [
  '1. Miano: VEDTA = ({$wd1|4} + {$wd2|4}) / 2 = {$wsr|5} dm³. W 25 cm³ jest 1/4 odważki ZnO.',
  'CEDTA = mZnO / (VEDTA · MZnO · 4) = {$mz|3} / ({$wsr|5} · 81,37 · 4) = {$c|4} mol/dm³.',
  '2. Oznaczanie: VEDTA = ({$ud1|4} + {$ud2|4}) / 2 = {$usr|5} dm³. Zn²⁺ + H₂Y²⁻ → ZnY²⁻ + 2H⁺ (1 : 1).',
  '~1 mol Zn — 65,37 g | {$c|4} · {$usr|5} mol — x',
  'x = {$c*$usr*65.37|5} g w 20 cm³; współmierność 10: mZn = {$mg|3} g = {$mmg|0} mg.'],
 '33-twardosc-wersenian': [
  '1. Średnia objętość titranta: ({$v1|1} + {$v2|1} + {$v3|1}) / 3 = {$vt|1} cm³.',
  '2. EDTA wiąże Ca²⁺ i Mg²⁺ 1 : 1. Proporcja w mol/dm³:',
  '~50 cm³ próbki · X = {$vt|1} cm³ · 0,01 mol/dm³ | X = 0,01 · {$vt|1} / 50',
  'X = {$x|5} mol/dm³',
  '3. TOG = X · 100 g/mol · 1000 = {$x|5} · 100 · 1000 = {$tog|0} mg CaCO₃/dm³ (zaokrąglasz do 10 mg).',
  '4. Norma 60–500 mg CaCO₃/dm³ – próbka {$wniosek}.'],
 '18-woda-twardosc': [
  '1. Średnia objętość EDTA: ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³.',
  '2. EDTA reaguje z Ca²⁺ i Mg²⁺ w stosunku 1 : 1 (Ca²⁺ + H₂Y²⁻ → CaY²⁻ + 2H⁺). Moli EDTA = {$vsr|2} cm³ · 0,02 mmol/cm³ = {$vsr*0.02|4} mmol w 100 cm³ wody.',
  '~100 cm³ wody — {$vsr*0.02|4} mmol | 1000 cm³ — T',
  'T = {$tm|2} mmol/dm³',
  '3. W mg CaCO₃ (1 mmol CaCO₃ = 100,09 mg): {$tm|2} · 100,09 = {$tc|0} mg CaCO₃/dm³.',
  '4. W stopniach niemieckich (1 mmol/dm³ = 5,6 °n): {$tm|2} · 5,6 = {$tn|1} °n.',
  '5. Wymaganie 60–500 mg CaCO₃/dm³ – woda {$wniosek}.'],
 '19-woda-wapn-magnez': [
  '1. Wapń – z V₂ (EDTA wiąże tylko Ca²⁺, bo Mg wytrącony): {$v2|2} cm³ · 0,02 = {$v2*0.02|4} mmol Ca w 50 cm³.',
  '~1 mmol Ca — 40,08 mg | {$v2*0.02|4} mmol — a',
  'a = {$v2*0.02*40.08|2} mg w 50 cm³, czyli w 1000 cm³: · 20 = {$ca|1} mg/dm³.',
  '2. Magnez – z różnicy: V₁ − V₂ = {$v1|2} − {$v2|2} = {$v1-$v2|2} cm³ → {$(v1-v2)*0.02|4} mmol Mg.'.replace('{$(v1-v2)*0.02|4}', '{($v1-$v2)*0.02|4}'),
  '~1 mmol Mg — 24,31 mg | {($v1-$v2)*0.02|4} mmol — b',
  'b = {($v1-$v2)*0.02*24.31|2} mg w 50 cm³ → · 20 = {$mg|1} mg/dm³.',
  '3. Magnez ≤ 125 mg/dm³ – woda {$wniosek}.'],
 '20-woda-zasadowosc': [
  '1. Fenoloftaleina została bezbarwna – Vp = 0, więc zasadowość P = 0.',
  '2. Średnia objętość HCl (do oranżu): ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³.',
  '3. HCO₃⁻ + H⁺ → H₂O + CO₂ – 1 : 1. HCl: {$vsr|2} · 0,1 = {$vsr*0.1|3} mmol w 100 cm³ wody.',
  '~100 cm³ — {$vsr*0.1|3} mmol | 1000 cm³ — Zm',
  'Zm = {$zm|2} mmol/dm³',
  '4. Twardość węglanowa: 1 mmol/dm³ zasadowości odpowiada 50,04 mg CaCO₃: {$zm|2} · 50,04 = {$tw|0} mg CaCO₃/dm³.'],
 '21-woda-kwasowosc': [
  '1. Oranż metylowy żółty – kwasowość mineralna Km = 0.',
  '2. Średnia objętość NaOH: ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³.',
  '3. NaOH: {$vsr|2} · 0,05 = {$vsr*0.05|4} mmol w 100 cm³ wody.',
  '~100 cm³ — {$vsr*0.05|4} mmol | 1000 cm³ — Ko',
  'Ko = {$ko|2} mmol/dm³'],
 '22-woda-ph-przewodnosc': [
  '1. Średnie pH: ({$p1|2} + {$p2|2} + {$p3|2}) / 3 = {$psr|2}.',
  '2. Wymaganie pH 6,5–9,5 – pH {$oph}.',
  '3. Przewodność {$k|0} µS/cm (w {$t|1} °C), wymaganie ≤ 2500 µS/cm – przewodność {$ok}.'],
 '23-woda-chlorki': [
  '1. Średnia objętość AgNO₃: ({$v1|2} + {$v2|2}) / 2 = {$vsr|2} cm³; odejmujesz próbę ślepą: {$vsr|2} − {$v0|2} = {$vsr-$v0|2} cm³.',
  '2. Ag⁺ + Cl⁻ → AgCl↓ – 1 : 1. AgNO₃: {$vsr-$v0|2} · 0,05 = {($vsr-$v0)*0.05|4} mmol Cl⁻ w 100 cm³.',
  '~1 mmol Cl⁻ — 35,45 mg | {($vsr-$v0)*0.05|4} mmol — a',
  'a = {($vsr-$v0)*0.05*35.45|2} mg w 100 cm³ → w 1000 cm³: · 10 = {$cl|1} mg/dm³.',
  '3. Wymaganie ≤ 250 mg/dm³ – woda {$wniosek}.'],
 '24-woda-utlenialnosc': [
  '1. Odejmujesz próbę ślepą: V₁ − V₀ = {$v1|2} − {$v0|2} = {$v1-$v0|2} cm³ KMnO₄.',
  '~1 cm³ KMnO₄ — 0,08 mg O₂ | {$v1-$v0|2} cm³ — a',
  'a = {($v1-$v0)*0.08|3} mg O₂ w 100 cm³ → w 1000 cm³: · 10 = {$ut|1} mg O₂/dm³.',
  '2. Wymaganie ≤ 5 mg O₂/dm³ – woda {$wniosek}.'],
})
R['29-marynata-bledy'] = R['05-nacl-mohr'] + ['6. Błąd bezwzględny: Δx = |{$gsr|1} − {$etyk|0}| = {$db|1} g/1 kg.', '7. Błąd względny: Δxwzgl. = {$db|1} / {$gsr|1} · 100% = {$dw|1}%.']
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    if d['id'] in R and d.get('karta'):
        d['karta']['rozwiazanie'] = R[d['id']]
        zapisz(plik, d)
print('ok rozwiązania')

# Odczyty pokazywane w laboratorium w chwili pomiaru (pH-metr, termometr, spektrofotometr…)
POKAZ = {
 '01-mydlo-naoh': {'papierek': ['ph']},
 '03-wodoroweglan': {'ph': ['ph']},
 '05-nacl-mohr': {'zobojetnij1': ['krople']},
 '06-tlen-winkler': {'ph': ['ph'], 'temperatura': ['t']},
 '07-ocet': {'potencjo': ['vpk']},
 '08-fosfor': {'papierek': ['ph']},
 '09-refraktometria': {'odczyt': ['t']},
 '11-spektrofotometria': {'pomiar_wz': ['A1', 'A2', 'A3', 'A4', 'A5'], 'odczyt': ['Ax']},
 '13-refraktometria-identyfikacja': {'odczyt': ['t']},
 '16-spektrofotometria-kmno4': {'widmo': ['W1', 'W2', 'W3', 'W4', 'W5', 'W6'], 'pomiar_wz': ['A1', 'A2', 'A3', 'A4', 'A5'], 'odczyt': ['Ax']},
 '17-spektrofotometria-bialko': {'pomiar_wz': ['A1', 'A2', 'A3', 'A4', 'A5'], 'odczyt': ['Ax']},
 '22-woda-ph-przewodnosc': {'ph': ['p1', 'p2', 'p3'], 'przewodnosc': ['k', 't']},
 '23-woda-chlorki': {'papierek': ['ph'], 'slepa': ['v0']},
 '24-woda-utlenialnosc': {'slepa': ['v0']},
 '27-cuso4-widmo': {'pomiary': ['A1', 'A2', 'A3', 'A4', 'A5']},
 '29-marynata-bledy': {'zobojetnij1': ['krople']},
 '30-proszek-tlen': {'ph': ['p1', 'p2', 'p3'], 'powtorz': ['m2']},
 '31-spirytus-salicylowy': {'powtorz': ['m2', 'm3']},
}
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    for k in d['kroki']:
        if k['id'] in POKAZ.get(d['id'], {}): k['pokaz'] = POKAZ[d['id']][k['id']]
    zapisz(plik, d)
print('ok pokaz')

# Wyposażenie stanowiska jak w realu i kroki wykonywane przy nim (laborant podchodzi do właściwego sprzętu).
WYP = {
 '03-wodoroweglan': (['miarowa', 'probowki'], {'miarowa': 'miarowa', 'probowka': 'probowki'}, None),
 '04-tlenek-cynku': (['plyta', 'saczenie', 'miarowa'], {'ogrzej': 'plyta', 'sacz': 'saczenie', 'przemyj': 'saczenie', 'kreska': 'miarowa'}, 'zlewka'),
 '29-marynata-bledy': (['saczenie', 'miarowa'], {'saczenie_zestaw': 'saczenie', 'przesacz': 'saczenie', 'rozmontuj_sacz': 'saczenie', 'pipeta25': 'miarowa', 'kreska': 'miarowa'}, None),
 '05-nacl-mohr': (['saczenie', 'miarowa'], {'saczenie_zestaw': 'saczenie', 'przesacz': 'saczenie', 'rozmontuj_sacz': 'saczenie', 'pipeta25': 'miarowa', 'kreska': 'miarowa'}, None),
 '06-tlen-winkler': (['butelka', 'termometr'], {'utrwal': 'butelka', 'zamknij1': 'butelka', 'kwas': 'butelka', 'temperatura': 'termometr'}, None),
 '07-ocet': (['miarowa', 'mieszadlo'], {'rozciencz': 'miarowa'}, None),
 '08-fosfor': (['saczenie', 'miarowa'], {'sacz': 'saczenie', 'miarowa': 'miarowa'}, None),
 '10-polarymetria': (['miarowa'], {'rozciencz': 'miarowa'}, None),
 '11-spektrofotometria': (['miarowa'], {'wzorce': 'miarowa', 'probka': 'miarowa', 'kreska': 'miarowa'}, None),
 '12-refraktometria-bialko': (['miarowa'], {'wzorce': 'miarowa'}, None),
 '15-polarymetria-identyfikacja': (['miarowa'], {}, None),
 '16-spektrofotometria-kmno4': (['miarowa'], {'wzorce': 'miarowa', 'probka': 'miarowa'}, None),
 '17-spektrofotometria-bialko': (['probowki'], {'wzorce': 'probowki', 'probka': 'probowki', 'biuret': 'probowki'}, None),
 '22-woda-ph-przewodnosc': (['konduktometr', 'termometr'], {'przewodnosc': 'konduktometr'}, None),
 '24-woda-utlenialnosc': (['plyta'], {'gotuj': 'plyta'}, 'kolba'),
}
for plik in sorted(os.listdir(KAT)):
    if not plik.endswith('.json'): continue
    d = json.load(open(os.path.join(KAT, plik), encoding='utf-8'))
    if d['id'] not in WYP: continue
    lista, kroki, naczynie = WYP[d['id']]
    d.setdefault('scena', {})['wyposazenie'] = lista
    if naczynie: d['scena']['plytaNaczynie'] = naczynie
    ids = {k['id'] for k in d['kroki']}
    for kid in kroki: assert kid in ids, (d['id'], kid)
    for k in d['kroki']:
        if k['id'] in kroki: k['sprzet'] = kroki[k['id']]
        # próbka Winklera jest w butelce tlenowej, nie w kolbie
        if k.get('sprzet') == 'butelka':
            if 'kolba' in (k.get('stanSceny') or {}): k['stanSceny'] = {'butelka': k['stanSceny'].pop('kolba'), **k['stanSceny']}
            if k.get('animacja') == 'mieszanie': k['animacja'] = 'siegnij'
    zapisz(plik, d)
print('ok wyposażenie')

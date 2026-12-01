// Scena 3D: sala, stanowisko, laborant i egzaminator. „Reżyser” odtwarza po kolei animacje przyjętych kroków.
import { ContactShadows, Environment, Html, OrbitControls, useProgress } from '@react-three/drei';
import { EffectComposer, N8AO, ToneMapping, Vignette } from '@react-three/postprocessing';
import { ToneMappingMode } from 'postprocessing';
import { Canvas, useFrame, useLoader, useThree } from '@react-three/fiber';
import { Suspense, useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { RGBELoader } from 'three/examples/jsm/loaders/RGBELoader.js';
import type { ElementBhp, Krok } from '../silnik/typy';
import { CZAS, nowaAnim, type Anim } from './animacje';
import { STAL, SZKLO } from './materialy';
import { Component, type ReactNode } from 'react';
import { DIAG, TRYB_AWARYJNY, sprawdzWebgl, ustawTrybAwaryjny, zapiszBlad } from '../diagnostyka';
import { Opcjonalnie } from './Opcjonalnie';
import { Pomieszczenie } from './Pomieszczenie';
import { Postac, nowePostacApi, nowySter } from './Postac';
import { Butelka, Cylinder, Kolba, PojemnikOdpady, Statyw, Tryskawka, Waga, Zlew, Zlewka } from './Sprzet';
import { BIURETA, BIURETA_GORA, BLAT, NAZWY_PRZYRZADOW, NAZWY_SPRZETU, NAZWY_WYPOSAZENIA, POZYCJE, Z_LABORANTA, gladko } from './uklad';
import { ButelkaTlenowa, KolbyMiarowe, Konduktometr, Mieszadlo, PlytaGrzewcza, Probowki, Termometr, ZestawDoSaczenia } from './Wyposazenie';
import { ABBE, Kuwety, PhMetr, Polarymetr, RefraktometrAbbego, RurkaPolarymetryczna, Spektrofotometr } from './Przyrzady';

type StanSceny = Record<string, string | number | boolean>;

interface Props {
  /** Wykonane kroki, w kolejności wykonania. */
  kroki: Krok[];
  bhp: ElementBhp[];
  pokazEtykiety: boolean;
  /** Czy kartka z protokołem zasłania połowę sceny. */
  kartkaOtwarta: boolean;
  /** Laborant wypełnia kartę wyników – zbliżenie na pisanie. */
  pisanie: boolean;
  widok: 'przod' | 'tyl';
  /** Masa pierwszej próbki pokazywana na wadze [g]. */
  masa: number;
  /** Zgłasza, że trwa odczyt z biurety (pokaż powiększenie). */
  onZblizenie?: (aktywne: boolean) => void;
  /** Napisy na butelkach dla bieżącego poziomu. */
  napisy?: { titrant?: string[]; wskaznik?: string[] };
  /** Przyrząd zamiast statywu z biuretą. */
  przyrzad?: 'refraktometr' | 'polarymetr' | 'spektrofotometr';
  /** pH-metr z elektrodą przy zlewce. */
  phmetr?: boolean;
  /** Laborant patrzy w okular przyrządu (pokaż widok w okularze). */
  onOkular?: (aktywne: boolean) => void;
  /** Id kroku, którego animacja właśnie się zaczęła. */
  onKrok?: (krokId: string) => void;
  /** Zadanie bez miareczkowania – na stanowisku nie ma statywu z biuretą. */
  bezStatywu?: boolean;
  wyposazenie?: string[];
  plytaNaczynie?: 'zlewka' | 'kolba';
}

const scal = (kroki: Krok[]): StanSceny => Object.assign({}, ...kroki.map((k) => k.stanSceny ?? {}));

const EGZ = { x: 2.75, z: -1.95, obrot: -0.55 };
const KOLBA_STOL = new THREE.Vector3(...POZYCJE.kolba);
const KOLBA_WAGA = new THREE.Vector3(POZYCJE.waga[0], BLAT + 0.086, POZYCJE.waga[2] - 0.03);
const KOLBA_BIURETA = new THREE.Vector3(POZYCJE.statyw[0], BLAT + 0.023, POZYCJE.statyw[2]);
const MYDLO = new THREE.Vector3(POZYCJE.waga[0] - 0.3, BLAT, 0.12);

/**
 * Dopasowuje kadr do wolnej części sceny: na wąskim ekranie poszerza pole widzenia,
 * a gdy otwarta jest kartka z protokołem – przesuwa obraz w wolną połowę.
 */
function KameraDopasowanie({ kartkaOtwarta }: { kartkaOtwarta: boolean }) {
  const { camera, size } = useThree();
  const biezace = useRef({ x: 0, y: 0, tanPol: Math.tan(THREE.MathUtils.degToRad(42) / 2) });
  useFrame((_, dt) => {
    const kamera = camera as THREE.PerspectiveCamera;
    const { width: w, height: h } = size;
    if (!w || !h) return;
    const telefon = window.innerWidth <= 800;
    const wolneW = kartkaOtwarta && !telefon ? w / 2 : w;
    const wolneH = kartkaOtwarta && telefon ? h * 0.28 : h;
    const poziomeFov = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(42) / 2) * 2.0);
    const potrzebne = 2 * Math.atan(Math.tan(poziomeFov / 2) / (wolneW / wolneH));
    const ograniczone = THREE.MathUtils.clamp(potrzebne, THREE.MathUtils.degToRad(22), THREE.MathUtils.degToRad(80));
    const celTan = Math.tan(ograniczone / 2) * (h / wolneH);
    const celX = kartkaOtwarta && !telefon ? -w / 4 : 0;
    const celY = kartkaOtwarta && telefon ? -h * 0.36 : 0;
    const b = biezace.current;
    const k = Math.min(1, dt * 8);
    b.x += (celX - b.x) * k;
    b.y += (celY - b.y) * k;
    b.tanPol += (celTan - b.tanPol) * k;
    kamera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(b.tanPol));
    if (Math.abs(b.x) < 0.5 && Math.abs(b.y) < 0.5) kamera.clearViewOffset();
    else kamera.setViewOffset(w, h, b.x, b.y, w, h);
    kamera.updateProjectionMatrix();
  });
  return null;
}

/**
 * Światło i odbicia z prawdziwego wnętrza (HDRI z Poly Haven, CC0).
 * Plik .hdr ma rozszerzenie .wasm, bo hosting strony nie serwuje plików .hdr.
 */
function Otoczenie() {
  const tekstura = useLoader(RGBELoader, 'zasoby/sala.wasm');
  tekstura.mapping = THREE.EquirectangularReflectionMapping;
  return <Environment map={tekstura} environmentIntensity={1.15} />;
}

/**
 * Reżyser kamery: zbliżenia na biuretę, wagę i kartę, widok z przodu albo zza pleców laboranta.
 * Gdy gracz sam obróci kamerę, reżyser odpuszcza do następnej zmiany ujęcia.
 */
function KameraRezyser({ anim, widok, pisanie }: { anim: React.MutableRefObject<Anim>; widok: 'przod' | 'tyl'; pisanie: boolean }) {
  const camera = useThree((s) => s.camera);
  const controls = useThree((s) => s.controls) as unknown as { target: THREE.Vector3; update: () => void; addEventListener: (t: string, f: () => void) => void; removeEventListener: (t: string, f: () => void) => void } | null;
  const st = useRef({ klucz: '', auto: true });
  const v = useMemo(() => ({ p: new THREE.Vector3(), t: new THREE.Vector3() }), []);
  useEffect(() => {
    if (!controls) return;
    const f = () => {
      st.current.auto = false;
    };
    controls.addEventListener('start', f);
    return () => controls.removeEventListener('start', f);
  }, [controls]);
  useFrame((_, dt) => {
    if (!controls) return;
    const a = anim.current;
    const tyl = widok === 'tyl';
    let klucz = 'baza';
    if (tyl) {
      v.p.set(-0.1, 2.15, -3.0);
      v.t.set(-0.1, 1.0, 0.2);
    } else {
      v.p.set(-0.1, 1.72, 3.1);
      v.t.set(-0.1, 1.24, -0.25);
    }
    const zbliz = (x: number, yCel: number, yKam: number, odl: number) => {
      v.t.set(x, yCel, 0.03);
      if (tyl) v.p.set(x + 0.42, yKam + 0.35, -1.35);
      else v.p.set(x - 0.1, yKam, odl);
    };
    if (a.aktywna) {
      if (a.sprzet === 'statyw' && (a.typ === 'miareczkowanie' || a.typ === 'kranik')) {
        klucz = 'biureta';
        zbliz(POZYCJE.statyw[0], 1.22, 1.42, 1.35);
      } else if (a.sprzet === 'statyw' && a.typ === 'odczyt') {
        klucz = 'odczyt';
        zbliz(POZYCJE.statyw[0], 1.5, 1.55, 1.0);
      } else if (a.sprzet === 'przyrzad' || a.sprzet === 'rurka') {
        klucz = 'przyrzad' + a.typ;
        const x = POZYCJE[a.sprzet][0];
        if (tyl) zbliz(x, BLAT + 0.25, 1.4, 1.1);
        else {
          // z ukosa, z przodu i z boku – widać pryzmat, ręce i twarz przy okularze
          v.t.set(x, BLAT + (a.typ === 'okular' || a.typ === 'pokretlo' ? 0.36 : 0.24), -0.15);
          v.p.set(x + 0.75, BLAT + 0.62, 0.75);
        }
      } else if (a.typ === 'wazenie') {
        klucz = 'waga';
        zbliz(POZYCJE.waga[0], 1.05, 1.4, 1.35);
      } else if (a.typ === 'pipetowanie' || a.typ === 'mieszanie') {
        klucz = 'kolba';
        zbliz(POZYCJE.kolba[0], 1.1, 1.42, 1.35);
      }
    } else if (pisanie) {
      klucz = 'pisanie';
      zbliz(POZYCJE.stol[0], 0.98, 1.5, 1.2);
    }
    klucz += widok;
    if (klucz !== st.current.klucz) {
      st.current.klucz = klucz;
      st.current.auto = true;
    }
    if (st.current.auto) {
      const k = 1 - Math.exp(-dt * 3.2);
      camera.position.lerp(v.p, k);
      controls.target.lerp(v.t, k);
      controls.update();
    }
  });
  return null;
}

function Etykieta({ id, tekst, gora = false }: { id: string; tekst?: string; gora?: boolean }) {
  const [x, , z] = POZYCJE[id];
  return (
    <Html position={gora ? [x, BLAT + 0.36, z] : [x, BLAT - 0.12, z + 0.45]} center distanceFactor={2.3} zIndexRange={[10, 0]}>
      <span className="etykieta-3d">{tekst ?? NAZWY_SPRZETU[id]}</span>
    </Html>
  );
}

function Scena({ kroki, bhp, pokazEtykiety, pisanie, widok, masa, onZblizenie, napisy, przyrzad, phmetr, onOkular, onKrok, wyposazenie = [], plytaNaczynie, bezStatywu = false }: Omit<Props, 'kartkaOtwarta'>) {
  const ma = (w: string) => wyposazenie.includes(w);
  const krokRef = useRef('');
  const okularRef = useRef(false);
  const titrant = napisy?.titrant ?? ['HCl', '0,01 mol/dm³'];
  const wskaznik = napisy?.wskaznik ?? ['oranż', 'metylowy 0,1%'];
  const zblizenie = useRef(false);
  const nRef = useRef(kroki.length);
  const [n, setN] = useState(kroki.length);
  const [wToku, setWToku] = useState(false);
  const [polowa, setPolowa] = useState(false);
  const [ocena, setOcena] = useState(false);
  const akt = useRef<{ krok: Krok; faza: 'idz' | 'rob'; polowa: boolean; ocena: boolean } | null>(null);
  const anim = useRef(nowaAnim());
  const przechyl = useRef(0);

  const sterL = useRef(nowySter(POZYCJE.kolba[0], Z_LABORANTA));
  const apiL = useRef(nowePostacApi());
  const sterE = useRef(nowySter(EGZ.x, EGZ.z, EGZ.obrot));
  const apiE = useRef(nowePostacApi());

  const kolba = useRef<THREE.Group>(null);
  const rekwizyt = useRef<THREE.Group>(null);
  const rekwizytObrot = useRef<THREE.Group>(null);
  const struga = useRef<THREE.Mesh>(null);
  const kropla = useRef<THREE.Mesh>(null);
  const chowane = useRef<Record<string, THREE.Group | null>>({});
  const v = useMemo(() => ({ P: new THREE.Vector3(), L: new THREE.Vector3(), cel: new THREE.Vector3(), k: new THREE.Vector3() }), []);

  // „Od nowa” – cofnięcie stanu bez animacji
  useEffect(() => {
    if (kroki.length < nRef.current) {
      nRef.current = kroki.length;
      akt.current = null;
      anim.current.aktywna = false;
      setN(kroki.length);
      setWToku(false);
      setPolowa(false);
      setOcena(false);
    }
  }, [kroki.length]);

  const stanPrzed = useMemo(() => scal(kroki.slice(0, n)), [kroki, n]);
  const stanPo = useMemo(() => (wToku && n < kroki.length ? scal(kroki.slice(0, n + 1)) : stanPrzed), [kroki, n, wToku, stanPrzed]);
  const stan = polowa ? stanPo : stanPrzed;

  useFrame(({ clock }, dtSurowe) => {
    const dt = Math.min(dtSurowe, 0.05);
    const t = clock.elapsedTime;
    const a = anim.current;
    const sL = sterL.current;
    const sE = sterE.current;
    const { P, L, cel, k: kPoz } = v;

    if (!akt.current && nRef.current < kroki.length) akt.current = { krok: kroki[nRef.current], faza: 'idz', polowa: false, ocena: false };
    const ak = akt.current;

    sL.lewa = null;
    sL.prawa = null;
    sL.pochyl = 0;
    sL.glowa = 0;
    a.rekwizyt = null;
    przechyl.current = 0;
    sL.z = Z_LABORANTA;
    sE.x = EGZ.x;
    sE.z = EGZ.z;
    sE.obrotY = EGZ.obrot;
    sE.pochyl = 0;
    sE.glowa = 0;
    let kroplaOd: [number, number, number] | null = null;
    let kroplaDo = 0;
    let strugaDo: number | null = null;

    // --- reżyser: kolejka kroków ---
    let typ = '';
    let sprzet = 'stol';
    if (ak) {
      typ = ak.krok.animacja ?? 'siegnij';
      sprzet = ak.krok.sprzet ?? 'stol';
      // przy biurecie laborant staje lekko z boku, żeby rurka nie zasłaniała twarzy
      if (typ !== 'reka') sL.x = (POZYCJE[sprzet] ?? POZYCJE.stol)[0] - (sprzet === 'statyw' ? 0.2 : 0);
      if (ak.faza === 'idz') {
        if (!apiL.current.idzie && Math.abs(apiL.current.poz.x - sL.x) < 0.03) {
          ak.faza = 'rob';
          Object.assign(a, { aktywna: true, typ, p: 0, sprzet, krokId: ak.krok.id });
          setWToku(true);
        }
      } else {
        const zaleglosci = kroki.length - nRef.current;
        // haczyki testowe: __tempo przyspiesza animacje, __stop zatrzymuje postęp na danej wartości
        const dbg = window as unknown as { __tempo?: number; __stop?: number | null };
        a.p += (dt / (CZAS[typ] ?? 2)) * (zaleglosci > 2 ? 2.2 : 1) * (dbg.__tempo ?? 1);
        if (dbg.__stop != null) a.p = Math.min(a.p, dbg.__stop);
        if (a.p >= 0.5 && !ak.polowa) {
          ak.polowa = true;
          setPolowa(true);
        }
        if (a.p >= 1) {
          a.aktywna = false;
          akt.current = null;
          nRef.current++;
          setN(nRef.current);
          setWToku(false);
          setPolowa(false);
          setOcena(false);
        }
      }
    }

    // --- sprawozdanie: laborant pisze przy stole ---
    if (!ak && pisanie) {
      const [px, , pz] = POZYCJE.stol;
      sL.x = px;
      if (!apiL.current.idzie) {
        sL.pochyl = 0.12;
        sL.glowa = 0.38;
        a.rekwizyt = 'dlugopis';
        sL.prawa = P.set(px - 0.06 + Math.sin(t * 9) * 0.012 + Math.sin(t * 0.7) * 0.04, BLAT + 0.07, pz + 0.04);
        sL.lewa = L.set(px + 0.12, BLAT + 0.04, pz + 0.06);
      }
    }
    if (a.aktywna && a.krokId !== krokRef.current) {
      krokRef.current = a.krokId;
      onKrok?.(a.krokId);
    }
    const czyOkular = a.aktywna && typ === 'okular';
    if (czyOkular !== okularRef.current) {
      okularRef.current = czyOkular;
      onOkular?.(czyOkular);
    }
    const czyOdczyt = a.aktywna && typ === 'odczyt' && sprzet === 'statyw';
    if (czyOdczyt !== zblizenie.current) {
      zblizenie.current = czyOdczyt;
      onZblizenie?.(czyOdczyt);
    }

    // --- pozy dla bieżącej animacji ---
    const kPos = kolba.current?.position ?? KOLBA_STOL;
    if (a.aktywna) {
      const p = a.p;
      const [sx, , sz] = POZYCJE[sprzet] ?? POZYCJE.stol;
      const wTrakcie = p > 0.08 && p < 0.92;
      switch (typ) {
        case 'montaz':
          sL.pochyl = 0.06;
          sL.prawa = P.set(sx - 0.04, BLAT + 0.62 + Math.sin(t * 7) * 0.03, sz);
          sL.lewa = L.set(sx + 0.14, BLAT + 0.5, sz - 0.05);
          break;
        case 'przelewanie': {
          if (sprzet === 'statyw') cel.set(sx, BIURETA_GORA + 0.06, sz);
          else if (sprzet === 'kolba') cel.set(kPos.x, kPos.y + 0.24, kPos.z);
          else if (sprzet === 'odpady') cel.set(sx, BLAT + 0.33, sz);
          else if (sprzet === 'rurka') cel.set(sx, BLAT + (przyrzad === 'polarymetr' ? 0.25 : 0.1), sz);
          else cel.set(sx, BLAT + 0.14, sz);
          a.rekwizyt = sprzet === 'statyw' ? 'butelka' : sprzet === 'odpady' ? 'kolbaPelna' : sprzet === 'rurka' ? 'kolbaPelna' : 'cylinder';
          const w = gladko(0, 0.22, p) * (1 - gladko(0.84, 1, p));
          przechyl.current = gladko(0.24, 0.4, p) * (1 - gladko(0.72, 0.86, p));
          sL.prawa = P.set(cel.x - 0.14, THREE.MathUtils.lerp(BLAT + 0.22, cel.y + 0.04, w), cel.z);
          if (sprzet === 'statyw') sL.lewa = L.set(sx + 0.03, BLAT + 0.62, sz);
          else if (sprzet !== 'odpady') {
            sL.lewa = L.set(cel.x + 0.06, BLAT + 0.12, cel.z);
            sL.pochyl = 0.08;
            sL.glowa = 0.25;
          }
          if (przechyl.current > 0.85) strugaDo = sprzet === 'statyw' || sprzet === 'rurka' ? cel.y - 0.04 : cel.y - 0.14;
          break;
        }
        case 'wazenie': {
          sL.pochyl = 0.12;
          sL.glowa = 0.3;
          a.rekwizyt = 'lyzeczka';
          const u = THREE.MathUtils.clamp((p - 0.18) / 0.72, 0, 1) * 2;
          const s = 0.5 - 0.5 * Math.cos(u * Math.PI * 2);
          P.set(MYDLO.x + 0.02, BLAT + 0.12, MYDLO.z).lerp(cel.set(KOLBA_WAGA.x - 0.03, KOLBA_WAGA.y + 0.36, KOLBA_WAGA.z), s);
          P.y += Math.sin(s * Math.PI) * 0.08;
          sL.prawa = P;
          if (wTrakcie) sL.lewa = L.set(KOLBA_WAGA.x + 0.07, KOLBA_WAGA.y + 0.12, KOLBA_WAGA.z);
          break;
        }
        case 'pipetowanie':
          if (sprzet === 'przyrzad') {
            // kropla próbki na pryzmat refraktometru (bagietką / pipetką), bez dotykania szkła
            sL.z = Z_LABORANTA + 0.1;
            sL.pochyl = 0.3;
            sL.glowa = 0.35;
            a.rekwizyt = 'pipeta';
            cel.set(sx + ABBE.pryzmat.x, BLAT + ABBE.pryzmat.y, sz + ABBE.pryzmat.z);
            sL.prawa = P.set(cel.x - 0.01, cel.y + 0.2, cel.z);
            sL.lewa = L.set(cel.x + 0.03, cel.y + 0.1, cel.z - 0.02);
            if (p > 0.3 && p < 0.6) {
              kroplaOd = [cel.x, cel.y + 0.07, cel.z];
              kroplaDo = cel.y + 0.004;
            }
            break;
          }
          sL.pochyl = 0.11;
          sL.glowa = 0.3;
          a.rekwizyt = 'pipeta';
          // przy kolbie celujemy w jej szyjkę; przy innych stanowiskach – w naczynie stojące na blacie
          if (sprzet === 'kolba') cel.copy(kPos);
          else cel.set(sx, BLAT, sz);
          sL.prawa = P.set(cel.x - 0.01, cel.y + 0.4, cel.z);
          sL.lewa = L.set(cel.x + 0.04, cel.y + 0.17, cel.z);
          if (p > 0.25 && p < 0.8) {
            kroplaOd = [cel.x, cel.y + 0.27, cel.z];
            kroplaDo = cel.y + 0.07;
          }
          break;
        case 'mieszanie':
          sL.pochyl = 0.1;
          sL.glowa = 0.28;
          if (wTrakcie) sL.prawa = P.set(kPos.x - 0.02, kPos.y + 0.18, kPos.z);
          break;
        case 'miareczkowanie':
          sL.pochyl = 0.11;
          sL.glowa = 0.26;
          sL.lewa = L.set(sx + 0.05, BLAT + BIURETA.dol + 0.045, sz);
          sL.prawa = P.set(kPos.x - 0.03, kPos.y + 0.18, kPos.z);
          if (wTrakcie) {
            kroplaOd = [sx, BLAT + BIURETA.dol, sz];
            kroplaDo = BLAT + 0.1;
          }
          break;
        case 'kranik':
          sL.pochyl = 0.11;
          sL.glowa = 0.2;
          sL.lewa = L.set(sx + 0.05, BLAT + BIURETA.dol + 0.045, sz);
          if (p > 0.3 && p < 0.75) {
            kroplaOd = [sx, BLAT + BIURETA.dol, sz];
            kroplaDo = BLAT + 0.03;
          }
          break;
        case 'odczyt':
          if (sprzet === 'zlewka') {
            a.rekwizyt = 'papierek';
            sL.pochyl = 0.1;
            sL.glowa = 0.3;
            const zanurz = Math.sin(Math.PI * gladko(0.1, 0.55, p));
            sL.prawa = P.set(sx - 0.01 + gladko(0.6, 0.85, p) * 0.1, BLAT + 0.26 - zanurz * 0.1, sz);
          } else {
            sL.pochyl = 0.05;
            sL.glowa = -0.05;
            sL.prawa = P.set(sx - 0.07, BLAT + BIURETA.dol + 0.07 + BIURETA.dlugosc * 0.7, sz + 0.02);
          }
          break;
        case 'reka': {
          const lx = apiL.current.poz.x;
          if (p < 0.55) sL.prawa = P.set(lx - 0.24, 1.98, Z_LABORANTA + 0.08);
          if (p < 0.84) {
            sE.x = lx + 0.85;
            sE.z = Z_LABORANTA + 0.05;
            sE.obrotY = -1.2;
            if (!apiE.current.idzie && p > 0.4) {
              sE.pochyl = 0.16;
              sE.glowa = p > 0.58 && p < 0.76 ? 0.2 + Math.sin(t * 8) * 0.14 : 0.15;
              if (p > 0.6 && !ak!.ocena) {
                ak!.ocena = true;
                setOcena(true);
              }
            }
          }
          break;
        }
        case 'mycie':
          sL.pochyl = 0.12;
          sL.glowa = 0.3;
          if (sprzet === 'przyrzad') {
            // przecieranie pryzmatu miękką bibułą – małe ruchy, przy otwartym pryzmacie
            sL.z = Z_LABORANTA + 0.1;
            sL.pochyl = 0.3;
            a.rekwizyt = 'bibula';
            sL.prawa = P.set(sx + ABBE.pryzmat.x + Math.sin(t * 7) * 0.02, BLAT + ABBE.pryzmat.y + 0.03, sz + ABBE.pryzmat.z + Math.cos(t * 9) * 0.01);
            sL.lewa = L.set(sx - 0.06, BLAT + 0.2, sz + 0.06);
          } else if (sprzet === 'zlew') {
            a.rekwizyt = 'kolbaPusta';
            sL.prawa = P.set(sx - 0.05, BLAT + 0.2 + Math.sin(t * 6) * 0.015, sz - 0.03);
            sL.lewa = L.set(sx + 0.06 + Math.sin(t * 10) * 0.025, BLAT + 0.17, sz - 0.03);
          } else {
            a.rekwizyt = 'sciereczka';
            sL.prawa = P.set(sx + Math.sin(t * 5) * 0.28, BLAT + 0.06, sz + Math.cos(t * 10) * 0.05);
          }
          break;
        case 'okular': {
          // laborant podchodzi do blatu i pochyla się do okularu; prawa ręka na pokrętle, lewa na kompensatorze / tarczy
          sL.z = Z_LABORANTA + 0.12;
          sL.pochyl = 0.5;
          sL.glowa = 0.35;
          if (przyrzad === 'refraktometr') {
            sL.prawa = P.set(sx + ABBE.pokretlo.x + 0.02, BLAT + ABBE.pokretlo.y + Math.sin(t * 2) * 0.006, sz + ABBE.pokretlo.z);
            sL.lewa = L.set(sx + ABBE.kompensator.x - 0.02, BLAT + ABBE.kompensator.y, sz + ABBE.kompensator.z);
          } else {
            sL.prawa = P.set(sx + 0.07, BLAT + 0.12 + Math.sin(t * 2) * 0.006, sz - 0.16);
            sL.lewa = L.set(sx - 0.05, BLAT + 0.15, sz - 0.12);
          }
          break;
        }
        case 'pokretlo':
          sL.z = Z_LABORANTA + 0.12;
          sL.pochyl = 0.5;
          sL.glowa = 0.3;
          sL.prawa = P.set(sx + ABBE.pokretlo.x + 0.02, BLAT + ABBE.pokretlo.y + Math.sin(t * 3) * 0.008, sz + ABBE.pokretlo.z);
          if (przyrzad === 'refraktometr') sL.lewa = L.set(sx + ABBE.kompensator.x - 0.02, BLAT + ABBE.kompensator.y, sz + ABBE.kompensator.z);
          break;
        case 'przycisk':
          if (sprzet === 'przyrzad') {
            sL.pochyl = 0.13;
            if (wTrakcie) sL.prawa = P.set(sx + (przyrzad === 'polarymetr' ? 0.0 : 0.08), BLAT + (przyrzad === 'polarymetr' ? 0.1 : 0.07), sz - (przyrzad === 'polarymetr' ? -0.2 : 0.17));
            break;
          }
          sL.pochyl = 0.13;
          if (wTrakcie) sL.prawa = P.set(sx - 0.1, BLAT + 0.07, sz + 0.1);
          break;
        case 'siegnij_gora':
          if (wTrakcie) sL.prawa = P.set(sx - 0.01, BIURETA_GORA + 0.07, sz);
          break;
        default:
          sL.pochyl = 0.1;
          if (sprzet === 'przyrzad' && przyrzad && przyrzad !== 'refraktometr') {
            // wkładanie rurki / kuwety do komory przyrządu
            a.rekwizyt = przyrzad === 'polarymetr' ? 'rurka' : 'kuweta';
            if (wTrakcie) sL.prawa = P.set(sx + (przyrzad === 'polarymetr' ? 0.0 : 0.1), BLAT + 0.22, sz + 0.0);
          } else if (wTrakcie) sL.prawa = P.set(sx - 0.03, BLAT + 0.14, sz);
      }
    }

    // --- kolba: gdzie stoi i jak się porusza ---
    if (kolba.current) {
      const cK = stan.kolbaMiejsce === 'biureta' ? KOLBA_BIURETA : KOLBA_STOL;
      kPoz.copy(cK);
      if (a.aktywna && typ === 'wazenie' && a.p > 0.06 && a.p < 0.9) kPoz.copy(KOLBA_WAGA);
      if (a.aktywna && typ === 'miareczkowanie') kPoz.copy(KOLBA_BIURETA);
      if (a.aktywna && sprzet === 'plyta' && plytaNaczynie === 'kolba') kPoz.set(POZYCJE.plyta[0], BLAT + 0.064, POZYCJE.plyta[2] + 0.02);
      const kr = 1 - Math.exp(-dt * 7);
      const pos = kolba.current.position;
      pos.x += (kPoz.x - pos.x) * kr;
      pos.z += (kPoz.z - pos.z) * kr;
      const dyst = Math.hypot(kPoz.x - pos.x, kPoz.z - pos.z);
      pos.y = kPoz.y + Math.min(0.14, dyst * 0.6);
      const wir = a.aktywna && (typ === 'miareczkowanie' || typ === 'mieszanie') && a.p > 0.08 && a.p < 0.92;
      if (wir) {
        pos.x += Math.cos(t * 11) * 0.011;
        pos.z += Math.sin(t * 11) * 0.011;
        if (typ === 'mieszanie') pos.y += 0.03;
      }
      kolba.current.visible = !a.rekwizyt?.startsWith('kolba');
    }

    // --- rekwizyt w prawej dłoni, struga i krople ---
    if (rekwizyt.current && rekwizytObrot.current) {
      const d = apiL.current.dlonP;
      rekwizyt.current.position.set(d.x + 0.02, d.y - 0.03, d.z + 0.05);
      rekwizytObrot.current.rotation.z = -przechyl.current * 1.85;
      for (const dziecko of rekwizytObrot.current.children) dziecko.visible = dziecko.name === a.rekwizyt;
    }
    for (const [nazwa, g] of Object.entries(chowane.current)) if (g) g.visible = a.rekwizyt !== nazwa;
    if (struga.current) {
      struga.current.visible = strugaDo !== null;
      if (strugaDo !== null) {
        const gora = apiL.current.dlonP.y - 0.04;
        const h = Math.max(0.01, gora - strugaDo);
        struga.current.scale.y = h;
        struga.current.position.set(v.cel.x - 0.005, strugaDo + h / 2, v.cel.z + 0.05 * 0);
      }
    }
    if (kropla.current) {
      kropla.current.visible = kroplaOd !== null;
      if (kroplaOd) {
        const f = (t * 2.6) % 1;
        kropla.current.position.set(kroplaOd[0], kroplaOd[1] - f * f * (kroplaOd[1] - kroplaDo), kroplaOd[2]);
      }
    }
  });

  const [zx, , zz] = POZYCJE.statyw;
  const liczbaKolb = Number(stan.kolby ?? 1);

  return (
    <>
      <Pomieszczenie />

      <group position={POZYCJE.zlew}>
        <Zlew anim={anim} />
      </group>
      <group position={POZYCJE.waga}>
        <Waga wlaczona={stan.waga === 'wlaczona'} anim={anim} masa={masa} />
      </group>
      {/* szkiełko z próbką mydła */}
      <group position={MYDLO}>
        <mesh position={[0, 0.006, 0]} material={SZKLO}>
          <cylinderGeometry args={[0.06, 0.045, 0.012, 28]} />
        </mesh>
        <mesh position={[0, 0.022, 0]} rotation={[0, 0.4, 0]} castShadow>
          <boxGeometry args={[0.07, 0.022, 0.045]} />
          <meshStandardMaterial color="#efe6c8" roughness={0.65} />
        </mesh>
      </group>

      <group ref={kolba} position={KOLBA_STOL}>
        <Kolba plynOd={stanPrzed.kolba as string | undefined} plynDo={stanPo.kolba as string | undefined} anim={anim} />
      </group>
      {Array.from({ length: Math.max(0, liczbaKolb - 1) }, (_, i) => (
        <group key={i} position={[KOLBA_STOL.x - 0.09 + i * 0.19, BLAT, KOLBA_STOL.z + 0.02]}>
          <Kolba plynOd="pomaranczowy" plynDo="pomaranczowy" />
        </group>
      ))}
      <group ref={(g) => (chowane.current.cylinder = g)} position={[-0.68, BLAT, 0.24]}>
        <Cylinder />
      </group>
      <group position={[-0.16, BLAT, 0.27]}>
        <Butelka napis={wskaznik} braz wys={0.075} r={0.022} zakretka="#111" />
      </group>
      <group ref={(g) => (chowane.current.butelka = g)} position={[0.0, BLAT, 0.24]}>
        <Butelka napis={titrant} />
      </group>

      {przyrzad === 'refraktometr' && (
        <group position={POZYCJE.przyrzad}>
          <RefraktometrAbbego anim={anim} />
        </group>
      )}
      {przyrzad === 'polarymetr' && (
        <>
          <group position={POZYCJE.przyrzad}>
            <Polarymetr anim={anim} wlaczony={Boolean(stan.lampa)} />
          </group>
          <group position={POZYCJE.rurka}>
            <RurkaPolarymetryczna pelna={Boolean(stan.rurka)} />
          </group>
        </>
      )}
      {przyrzad === 'spektrofotometr' && (
        <>
          <group position={POZYCJE.przyrzad}>
            <Spektrofotometr anim={anim} wlaczony={Boolean(stan.spektro)} />
          </group>
          <group position={POZYCJE.rurka}>
            <Kuwety barwa={stan.kuweta ? '#e0483e' : undefined} />
          </group>
        </>
      )}
      {phmetr && (
        <group position={[POZYCJE.zlewka[0] - 0.08, BLAT, POZYCJE.zlewka[2] - 0.02]}>
          <PhMetr anim={anim} zanurzona={false} />
        </group>
      )}
      {!przyrzad && !bezStatywu && (
      <group position={POZYCJE.statyw}>
        <Statyw
          zestaw={Boolean(stan.zestaw)}
          lejek={Boolean(stan.lejek)}
          poziomOd={Number(stanPrzed.biuretaPoziom ?? 0)}
          poziomDo={Number(stanPo.biuretaPoziom ?? 0)}
          anim={anim}
        />
      </group>
      )}
      <group position={[0.66, BLAT, 0.24]}>
        <Tryskawka />
      </group>
      <group position={POZYCJE.zlewka}>
        {ma('mieszadlo') && <Mieszadlo anim={anim} />}
        <group position={[0, ma('mieszadlo') ? 0.044 : 0, 0]}>
          <Zlewka plyn={stan.zlewka as string | undefined} papierek={stan.papierek as string | undefined} />
          {ma('termometr') && (
            <group position={[0.02, 0.004, 0]}>
              <Termometr />
            </group>
          )}
        </group>
      </group>
      {ma('plyta') && (
        <group position={POZYCJE.plyta}>
          <PlytaGrzewcza anim={anim} zlewkaPlyn={plytaNaczynie === 'zlewka' ? 'roztwor' : undefined} />
        </group>
      )}
      {ma('butelka') && (
        <group position={POZYCJE.butelka}>
          <ButelkaTlenowa barwa={stan.butelka === 'brunatny' ? '#9c5a2c' : stan.butelka === 'zolty' ? '#efe2a0' : undefined} />
        </group>
      )}
      {ma('miarowa') && (
        <group position={POZYCJE.miarowa}>
          <KolbyMiarowe />
        </group>
      )}
      {ma('saczenie') && (
        <group position={POZYCJE.saczenie}>
          <ZestawDoSaczenia />
        </group>
      )}
      {ma('probowki') && (
        <group position={POZYCJE.probowki}>
          <Probowki barwa={stan.probowki as string | undefined} />
        </group>
      )}
      {ma('konduktometr') && (
        <group position={POZYCJE.konduktometr}>
          <Konduktometr />
        </group>
      )}
      {/* pudełko z papierkami wskaźnikowymi */}
      <group position={[1.2, BLAT + 0.012, 0.26]} rotation={[0, -0.3, 0]}>
        <mesh castShadow>
          <boxGeometry args={[0.09, 0.024, 0.05]} />
          <meshStandardMaterial color="#fff3bf" roughness={0.7} />
        </mesh>
        {['#e03131', '#f08c00', '#f1d36b', '#2f9e44', '#1971c2', '#5f3dc4'].map((c, i) => (
          <mesh key={c} position={[-0.033 + i * 0.013, 0.0125, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[0.011, 0.04]} />
            <meshBasicMaterial color={c} />
          </mesh>
        ))}
      </group>
      <group position={POZYCJE.odpady}>
        <PojemnikOdpady />
      </group>

      {/* rekwizyty trzymane w prawej dłoni */}
      <group ref={rekwizyt}>
        <group ref={rekwizytObrot}>
          <group name="butelka" position={[0, -0.09, 0]} visible={false}>
            <Butelka napis={titrant} />
          </group>
          <group name="cylinder" position={[0, -0.11, 0]} visible={false}>
            <Cylinder />
          </group>
          <group name="kolbaPelna" position={[0, -0.12, 0]} visible={false}>
            <Kolba plynOd="pomaranczowy" plynDo="pomaranczowy" />
          </group>
          <group name="kolbaPusta" position={[0, -0.12, 0]} visible={false}>
            <Kolba />
          </group>
          <group name="pipeta" visible={false}>
            <mesh position={[0, -0.07, 0]} material={SZKLO}>
              <cylinderGeometry args={[0.004, 0.0015, 0.13, 8]} />
            </mesh>
            <mesh position={[0, 0.01, 0]}>
              <sphereGeometry args={[0.013, 10, 8]} />
              <meshStandardMaterial color="#a61e4d" roughness={0.5} />
            </mesh>
          </group>
          <group name="lyzeczka" visible={false}>
            <mesh position={[0, -0.06, 0]} material={STAL}>
              <boxGeometry args={[0.008, 0.14, 0.003]} />
            </mesh>
            <mesh position={[0, -0.13, 0.004]}>
              <boxGeometry args={[0.014, 0.012, 0.01]} />
              <meshStandardMaterial color="#efe6c8" />
            </mesh>
          </group>
          <group name="papierek" visible={false}>
            <mesh position={[0, -0.06, 0]}>
              <planeGeometry args={[0.009, 0.08]} />
              <meshStandardMaterial color="#f1d36b" side={THREE.DoubleSide} />
            </mesh>
          </group>
          <group name="dlugopis" visible={false}>
            <mesh position={[0, -0.05, 0.01]} rotation={[0.5, 0, 0.3]}>
              <cylinderGeometry args={[0.004, 0.004, 0.13, 8]} />
              <meshStandardMaterial color="#1f4fa3" roughness={0.4} />
            </mesh>
          </group>
          <group name="bibula" visible={false}>
            <mesh position={[0, -0.02, 0]}>
              <boxGeometry args={[0.05, 0.004, 0.04]} />
              <meshStandardMaterial color="#f8f8f4" roughness={0.95} />
            </mesh>
          </group>
          <group name="rurka" visible={false}>
            <mesh position={[0, -0.03, 0]} rotation={[Math.PI / 2, 0, 0]} material={SZKLO}>
              <cylinderGeometry args={[0.009, 0.009, 0.2, 12]} />
            </mesh>
          </group>
          <group name="kuweta" visible={false}>
            <mesh position={[0, -0.04, 0]} material={SZKLO}>
              <boxGeometry args={[0.012, 0.045, 0.012]} />
            </mesh>
          </group>
          <group name="sciereczka" visible={false}>
            <mesh position={[0, -0.05, 0]}>
              <boxGeometry args={[0.14, 0.012, 0.1]} />
              <meshStandardMaterial color="#74c0fc" roughness={0.95} />
            </mesh>
          </group>
        </group>
      </group>
      <mesh ref={struga} visible={false}>
        <cylinderGeometry args={[0.004, 0.003, 1, 8]} />
        <meshStandardMaterial color="#cfe9f7" transparent opacity={0.75} roughness={0.05} />
      </mesh>
      <mesh ref={kropla} visible={false}>
        <sphereGeometry args={[0.005, 8, 8]} />
        <meshStandardMaterial color="#d8eef9" roughness={0.05} />
      </mesh>

      {/* arkusz egzaminacyjny na stole */}
      <mesh position={[POZYCJE.stol[0], BLAT + 0.002, POZYCJE.stol[2] + 0.06]} rotation={[-Math.PI / 2, 0, 0.06]} receiveShadow>
        <planeGeometry args={[0.21, 0.297]} />
        <meshStandardMaterial color="#fbfbf7" roughness={0.9} />
      </mesh>
      <KameraRezyser anim={anim} widok={widok} pisanie={pisanie} />

      {ocena && (
        <Html position={[zx, BLAT + 1.05, zz]} center distanceFactor={3.2} zIndexRange={[12, 0]}>
          <span className="ocena-3d">✓ Zestaw oceniony</span>
        </Html>
      )}
      {pokazEtykiety && Object.keys(NAZWY_SPRZETU).filter((id) => !((przyrzad || bezStatywu) && id === 'statyw')).map((id) => <Etykieta key={id} id={id} />)}
      {pokazEtykiety && przyrzad && <Etykieta id="przyrzad" tekst={NAZWY_PRZYRZADOW[przyrzad]} />}
      {pokazEtykiety && wyposazenie.filter((w) => NAZWY_WYPOSAZENIA[w]).map((w) => <Etykieta key={w} id={w} tekst={NAZWY_WYPOSAZENIA[w]} gora />)}

      <Opcjonalnie>
        <Postac ster={sterL} api={apiL} rola="laborant" fartuch={bhp.includes('fartuch')} rekawice={bhp.includes('rekawice')} okulary={bhp.includes('okulary')} />
      </Opcjonalnie>
      <Opcjonalnie>
        <Postac ster={sterE} api={apiE} rola="egzaminator" predkosc={1.9} />
      </Opcjonalnie>
    </>
  );
}

/** Telefony i tablety: bez efektów AO, mniejsze cienie i rozdzielczość – inaczej iOS potrafi wyłączyć grafikę. */
const SLABY =
  TRYB_AWARYJNY || (typeof window !== 'undefined' && window.matchMedia('(max-width: 800px), (pointer: coarse)').matches);

/** Liczy narysowane klatki i rozmiar sceny – do panelu diagnostyki. */
function Licznik() {
  const { size, gl } = useThree();
  useFrame(() => {
    DIAG.klatki++;
    DIAG.rozmiarSceny = `${Math.round(size.width)}×${Math.round(size.height)} px`;
    DIAG.bufor = `${gl.domElement.width}×${gl.domElement.height}`;
  });
  return null;
}

/** Łapie błąd przy tworzeniu sceny 3D, żeby pokazać go zamiast pustego pola. */
class GranicaSceny extends Component<{ children: ReactNode }, { blad: string | null }> {
  state = { blad: null as string | null };
  static getDerivedStateFromError(e: unknown) {
    return { blad: String(e) };
  }
  componentDidCatch(e: unknown) {
    zapiszBlad(`scena 3D: ${String(e)}`);
  }
  render() {
    return this.state.blad ? <PanelDiagnostyki wymus /> : this.props.children;
  }
}

/** Panel diagnostyki: pokazuje się sam, gdy po 6 s nie ma żadnej narysowanej klatki (albo z #diag w adresie). */
function PanelDiagnostyki({ wymus = false }: { wymus?: boolean }) {
  const [, odswiez] = useState(0);
  const [pokaz, setPokaz] = useState(wymus || location.hash === '#diag');
  useEffect(() => {
    const t = window.setInterval(() => {
      odswiez((n) => n + 1);
      if (Date.now() - DIAG.start > 6000 && DIAG.klatki === 0) setPokaz(true);
      if (DIAG.utrataKontekstu && (DIAG.odtworzenia ?? 0) >= 5) setPokaz(true);
    }, 1000);
    return () => window.clearInterval(t);
  }, []);
  if (!pokaz) return null;
  const wiersze: [string, string][] = [
    ['WebGL', DIAG.webgl],
    ['Karta graficzna', DIAG.renderer],
    ['Rozmiar sceny', DIAG.rozmiarSceny],
    ['Bufor rysowania', DIAG.bufor],
    ['Narysowane klatki', String(DIAG.klatki)],
    ['Utrata grafiki', `${DIAG.utrataKontekstu ? 'TAK' : 'nie'} (automatyczne odtworzenia: ${DIAG.odtworzenia ?? 0})`],
    ['Tryb', TRYB_AWARYJNY ? 'awaryjny' : SLABY ? 'lekki (telefon)' : 'pełny'],
    ['Przeglądarka', navigator.userAgent],
  ];
  return (
    <div className="diagnostyka" role="alert">
      <strong>Laboratorium 3D się nie wyświetla – diagnostyka</strong>
      <span>Zrób zrzut ekranu tego okienka i wyślij go w czacie.</span>
      <table>
        <tbody>
          {wiersze.map(([k, v]) => (
            <tr key={k}>
              <th>{k}</th>
              <td>{v}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {DIAG.bledy.length > 0 && (
        <ul>
          {DIAG.bledy.map((b) => (
            <li key={b}>{b}</li>
          ))}
        </ul>
      )}
      <div className="diagnostyka-przyciski">
        {TRYB_AWARYJNY ? (
          <button onClick={() => ustawTrybAwaryjny(false)}>Wyłącz tryb awaryjny</button>
        ) : (
          <button onClick={() => ustawTrybAwaryjny(true)}>Spróbuj trybu awaryjnego</button>
        )}
        <button className="drugorzedny" onClick={() => setPokaz(false)}>
          Zamknij
        </button>
      </div>
    </div>
  );
}

/** Pasek ładowania modeli i tekstur oraz komunikat, gdy przeglądarka wyłączy grafikę 3D. */
function Nakladka({ utracony }: { utracony: boolean }) {
  const { active, progress } = useProgress();
  if (utracony)
    return (
      <div className="nakladka-sceny" role="alert">
        <strong>Przeglądarka wyłączyła grafikę 3D</strong>
        <span>Zwykle to brak pamięci w telefonie. Zamknij inne karty i odśwież stronę – postęp jest zapisany.</span>
        <button onClick={() => window.location.reload()}>Odśwież</button>
      </div>
    );
  // mały napis w rogu, nie zasłania sali; znika po 20 s, nawet jeśli któryś plik się nie wczyta
  const [minelo, setMinelo] = useState(false);
  useEffect(() => {
    const t = window.setTimeout(() => setMinelo(true), 20000);
    return () => window.clearTimeout(t);
  }, []);
  if (!active || minelo) return null;
  return (
    <div className="ladowanie-rog" role="status">
      Doczytuję modele… {Math.round(progress)}%
      <span className="pasek-ladowania">
        <span style={{ width: `${progress}%` }} />
      </span>
    </div>
  );
}

export function Laboratorium({ kartkaOtwarta, ...reszta }: Props) {
  const [utracony, setUtracony] = useState(false);
  const [webgl] = useState(sprawdzWebgl);
  // Po utracie grafiki (komputer uśpiony, aplikacja długo w tle, brak pamięci karty) tworzymy scenę od nowa.
  // Zmiana `pokolenie` w kluczu Canvas = nowy kontekst WebGL. Stan gry jest poza sceną, więc nic nie ginie.
  const [pokolenie, setPokolenie] = useState(0);
  useEffect(() => {
    if (!utracony) return;
    if (pokolenie >= 5) return; // po 5 próbach zostawiamy komunikat z przyciskiem „Odśwież”
    const t = window.setTimeout(() => {
      DIAG.utrataKontekstu = false;
      DIAG.odtworzenia = (DIAG.odtworzenia ?? 0) + 1;
      setUtracony(false);
      setPokolenie((n) => n + 1);
    }, 800);
    return () => window.clearTimeout(t);
  }, [utracony, pokolenie]);
  // Gdy karta wraca na pierwszy plan po długim czasie, a grafika zdążyła zniknąć – też odtwarzamy.
  useEffect(() => {
    const f = () => {
      if (document.visibilityState === 'visible' && DIAG.utrataKontekstu) setUtracony(true);
    };
    document.addEventListener('visibilitychange', f);
    return () => document.removeEventListener('visibilitychange', f);
  }, []);
  if (!webgl) return <PanelDiagnostyki wymus />;
  return (
    <>
    <GranicaSceny key={pokolenie}>
    <Canvas
      shadows={!SLABY}
      flat
      camera={{ position: [-0.1, 1.72, 3.1], fov: 42 }}
      dpr={SLABY ? [1, 1.25] : [1, 1.75]}
      gl={{ antialias: SLABY, powerPreference: 'high-performance' }}
      onCreated={({ gl }) => {
        gl.domElement.addEventListener('webglcontextlost', (e) => {
          e.preventDefault();
          DIAG.utrataKontekstu = true;
          setUtracony(true);
        });
        if (SLABY) {
          gl.toneMapping = THREE.AgXToneMapping;
          gl.toneMappingExposure = 1.05;
        }
      }}
    >
      <color attach="background" args={['#dfe3e4']} />
      <hemisphereLight args={['#fffdf8', '#c9c4ba', 0.9]} />
      <directionalLight
        position={[2.6, 5, 3.6]}
        intensity={1.25}
        castShadow
        shadow-mapSize={SLABY ? [512, 512] : [2048, 2048]}
        shadow-camera-left={-4}
        shadow-camera-right={4}
        shadow-camera-top={4}
        shadow-camera-bottom={-3}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />
      <directionalLight position={[-1.5, 2.6, -3.2]} intensity={0.45} color="#eaf4ff" />
      {/* odbicia na szkle i metalu – otoczenie budowane w locie, bez zewnętrznych plików */}
      {/* każdy ciężki plik ładuje się osobno – jeśli któryś nie dojdzie, reszta sali i tak się rysuje */}
      {!TRYB_AWARYJNY && (
        <Opcjonalnie>
          <Otoczenie />
        </Opcjonalnie>
      )}
      <KameraDopasowanie kartkaOtwarta={kartkaOtwarta} />
      <Scena {...reszta} />
      {/* fotorealizm: cieniowanie zakamarków (AO), filmowe mapowanie tonów, lekka winieta */}
      {!SLABY && (
      <EffectComposer multisampling={4} enableNormalPass={false}>
        <N8AO aoRadius={0.45} intensity={2.2} distanceFalloff={0.6} quality="medium" halfRes />
        <ToneMapping mode={ToneMappingMode.AGX} />
        <Vignette offset={0.3} darkness={0.35} />
      </EffectComposer>
      )}
      <ContactShadows position={[0, 0.002, -0.4]} opacity={0.3} scale={9} blur={2.4} far={1.2} />
      <OrbitControls
        target={[-0.1, 1.24, -0.25]}
        enablePan={false}
        minDistance={1.4}
        maxDistance={5.5}
        minPolarAngle={0.45}
        maxPolarAngle={1.5}
        makeDefault
      />
    <Licznik />
    </Canvas>
    </GranicaSceny>
    <Nakladka utracony={utracony && pokolenie >= 5} />
    <PanelDiagnostyki />
    </>
  );
}

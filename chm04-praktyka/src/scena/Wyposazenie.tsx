// Wyposażenie stanowiska potrzebne w danym zadaniu: płyta grzewcza, kolby miarowe, zestaw do sączenia,
// probówki, termometr, konduktometr, mieszadło magnetyczne, butelka tlenowa. Proporcje jak w realnym sprzęcie.
import { useFrame } from '@react-three/fiber';
import { useMemo, useRef, type MutableRefObject } from 'react';
import * as THREE from 'three';
import type { Anim } from './animacje';
import { CHROM, PLASTIK_BIALY, PLASTIK_CIEMNY, SZKLO, plyn } from './materialy';
import { Zlewka } from './Sprzet';

type AnimRef = MutableRefObject<Anim>;

const toczenie = (p: [number, number][], seg = 28) => new THREE.LatheGeometry(p.map(([r, y]) => new THREE.Vector2(r, y)), seg);

// kolba miarowa 100 cm³: kulista bańka i długa szyjka z kreską
const GEO_MIAROWA = toczenie([[0, 0.002], [0.03, 0.004], [0.042, 0.03], [0.04, 0.055], [0.024, 0.075], [0.009, 0.088], [0.009, 0.2], [0.011, 0.205]]);
const GEO_MIAROWA_PLYN = toczenie([[0, 0.006], [0.028, 0.008], [0.038, 0.03], [0.036, 0.053], [0.022, 0.072], [0.008, 0.084], [0.008, 0.16], [0, 0.16]]);
const GEO_BUTELKA = toczenie([[0, 0.002], [0.035, 0.004], [0.037, 0.1], [0.028, 0.125], [0.012, 0.135], [0.012, 0.155]]);
const GEO_BUTELKA_PLYN = toczenie([[0, 0.006], [0.033, 0.008], [0.034, 0.1], [0.026, 0.122], [0.01, 0.132], [0, 0.132]]);
const PLYN_WODA = plyn('#dbeef6');
const STAL_PLYTY = new THREE.MeshStandardMaterial({ color: '#c9ced1', metalness: 0.6, roughness: 0.35 });

/** Płyta grzewcza z pokrętłem; podczas ogrzewania kontrolka świeci, a na płycie stoi ogrzewane naczynie. */
export function PlytaGrzewcza({ anim, zlewkaPlyn }: { anim: AnimRef; zlewkaPlyn?: string }) {
  const lampka = useRef<THREE.MeshBasicMaterial>(null);
  const zlewka = useRef<THREE.Group>(null);
  useFrame(() => {
    const grzeje = anim.current.aktywna && anim.current.sprzet === 'plyta';
    lampka.current?.color.set(grzeje ? '#ff3b1f' : '#5a2a22');
    if (zlewka.current) zlewka.current.visible = Boolean(zlewkaPlyn) && grzeje;
  });
  return (
    <group>
      <mesh position={[0, 0.03, 0]} material={PLASTIK_BIALY} castShadow receiveShadow>
        <boxGeometry args={[0.2, 0.06, 0.26]} />
      </mesh>
      <mesh position={[0, 0.0615, 0.02]} material={STAL_PLYTY}>
        <boxGeometry args={[0.17, 0.004, 0.17]} />
      </mesh>
      {/* pokrętło i kontrolka od strony laboranta (−z) */}
      <mesh position={[0.05, 0.03, -0.131]} rotation={[Math.PI / 2, 0, 0]} material={PLASTIK_CIEMNY}>
        <cylinderGeometry args={[0.016, 0.016, 0.014, 16]} />
      </mesh>
      <mesh position={[-0.05, 0.035, -0.1305]}>
        <circleGeometry args={[0.006, 12]} />
        <meshBasicMaterial ref={lampka} color="#5a2a22" toneMapped={false} side={THREE.DoubleSide} />
      </mesh>
      <group ref={zlewka} position={[0, 0.064, 0.02]} visible={false}>
        <Zlewka plyn={zlewkaPlyn} />
      </group>
    </group>
  );
}

/** Kolby miarowe 100 cm³ z korkami (dwie z roztworem, jedna pusta). */
export function KolbyMiarowe({ pelne = 2 }: { pelne?: number }) {
  return (
    <group>
      {[-0.1, 0, 0.1].map((x, i) => (
        <group key={x} position={[x, 0, (i % 2) * 0.03]}>
          <mesh geometry={GEO_MIAROWA} material={SZKLO} castShadow />
          {i < pelne && <mesh geometry={GEO_MIAROWA_PLYN} material={PLYN_WODA} />}
          {/* kreska na szyjce */}
          <mesh position={[0, 0.16, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <torusGeometry args={[0.0093, 0.0007, 4, 20]} />
            <meshBasicMaterial color="#ffffff" />
          </mesh>
          <mesh position={[0, 0.213, 0]} material={PLASTIK_BIALY}>
            <cylinderGeometry args={[0.012, 0.01, 0.018, 12]} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

/** Zestaw do sączenia: statyw z kółkiem, lejek szklany z sączkiem karbowanym, pod nim kolba. */
export function ZestawDoSaczenia() {
  return (
    <group>
      <mesh position={[0, 0.006, 0]} material={PLASTIK_CIEMNY}>
        <boxGeometry args={[0.14, 0.012, 0.14]} />
      </mesh>
      <mesh position={[0.05, 0.2, -0.04]} material={CHROM}>
        <cylinderGeometry args={[0.005, 0.005, 0.4, 10]} />
      </mesh>
      {/* kółko statywu */}
      <mesh position={[0, 0.27, 0]} rotation={[Math.PI / 2, 0, 0]} material={CHROM}>
        <torusGeometry args={[0.035, 0.003, 6, 24]} />
      </mesh>
      <mesh position={[0.025, 0.27, -0.02]} rotation={[0, 0.7, Math.PI / 2]} material={CHROM}>
        <cylinderGeometry args={[0.003, 0.003, 0.06, 6]} />
      </mesh>
      {/* lejek: stożek + nóżka */}
      <mesh position={[0, 0.3, 0]} rotation={[Math.PI, 0, 0]} material={SZKLO}>
        <coneGeometry args={[0.045, 0.06, 24, 1, true]} />
      </mesh>
      <mesh position={[0, 0.235, 0]} material={SZKLO}>
        <cylinderGeometry args={[0.005, 0.004, 0.08, 10]} />
      </mesh>
      {/* sączek karbowany */}
      <mesh position={[0, 0.305, 0]} rotation={[Math.PI, 0, 0]}>
        <coneGeometry args={[0.04, 0.052, 12, 1, true]} />
        <meshStandardMaterial color="#f7f5ee" roughness={0.95} side={THREE.DoubleSide} flatShading />
      </mesh>
      {/* kolba miarowa pod lejkiem */}
      <group position={[0, 0.012, 0]}>
        <mesh geometry={GEO_MIAROWA} material={SZKLO} castShadow />
        <mesh geometry={GEO_MIAROWA_PLYN} material={PLYN_WODA} scale={[1, 0.6, 1]} />
      </group>
    </group>
  );
}

/** Statyw z probówkami. */
export function Probowki({ barwa }: { barwa?: string }) {
  const mat = useMemo(() => plyn(barwa ?? '#e6e1f2'), [barwa]);
  return (
    <group>
      <mesh position={[0, 0.05, 0]} material={PLASTIK_BIALY} castShadow>
        <boxGeometry args={[0.2, 0.012, 0.06]} />
      </mesh>
      <mesh position={[0, 0.006, 0]} material={PLASTIK_BIALY}>
        <boxGeometry args={[0.2, 0.012, 0.06]} />
      </mesh>
      {[-0.095, 0.095].map((x) => (
        <mesh key={x} position={[x, 0.03, 0]} material={PLASTIK_BIALY}>
          <boxGeometry args={[0.01, 0.06, 0.06]} />
        </mesh>
      ))}
      {[-0.075, -0.045, -0.015, 0.015, 0.045, 0.075].map((x, i) => (
        <group key={x} position={[x, 0.012, 0]}>
          <mesh position={[0, 0.06, 0]} material={SZKLO}>
            <cylinderGeometry args={[0.008, 0.008, 0.12, 12]} />
          </mesh>
          <mesh position={[0, 0.025 + i * 0.004, 0]} material={mat}>
            <cylinderGeometry args={[0.0068, 0.0068, 0.04 + i * 0.008, 10]} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

/** Termometr laboratoryjny w zlewce z badaną wodą. */
export function Termometr() {
  return (
    <group rotation={[0, 0, 0.18]}>
      <mesh position={[0, 0.13, 0]} material={SZKLO}>
        <cylinderGeometry args={[0.004, 0.004, 0.24, 8]} />
      </mesh>
      <mesh position={[0, 0.1, 0]}>
        <cylinderGeometry args={[0.0014, 0.0014, 0.16, 6]} />
        <meshStandardMaterial color="#c92a2a" />
      </mesh>
      <mesh position={[0, 0.015, 0]}>
        <sphereGeometry args={[0.005, 8, 8]} />
        <meshStandardMaterial color="#c92a2a" />
      </mesh>
    </group>
  );
}

/** Konduktometr: miernik z wyświetlaczem i elektroda konduktometryczna na statywie. */
export function Konduktometr() {
  return (
    <group>
      <mesh position={[0, 0.035, 0]} material={PLASTIK_BIALY} castShadow>
        <boxGeometry args={[0.12, 0.07, 0.15]} />
      </mesh>
      <mesh position={[0, 0.058, -0.0755]} rotation={[0, Math.PI, 0]}>
        <planeGeometry args={[0.08, 0.03]} />
        <meshStandardMaterial color="#123a2e" emissive="#1f9e6b" emissiveIntensity={0.6} />
      </mesh>
      <mesh position={[0, 0.072, 0.02]} material={PLASTIK_CIEMNY}>
        <boxGeometry args={[0.1, 0.004, 0.08]} />
      </mesh>
      {/* elektroda konduktometryczna na uchwycie */}
      <mesh position={[-0.1, 0.16, 0]} material={CHROM}>
        <cylinderGeometry args={[0.004, 0.004, 0.32, 8]} />
      </mesh>
      <mesh position={[-0.1, 0.006, 0]} material={PLASTIK_CIEMNY}>
        <boxGeometry args={[0.06, 0.012, 0.06]} />
      </mesh>
      <mesh position={[-0.14, 0.2, 0]} material={PLASTIK_CIEMNY}>
        <cylinderGeometry args={[0.009, 0.009, 0.13, 12]} />
      </mesh>
    </group>
  );
}

/** Mieszadło magnetyczne – płytka pod zlewką z dipolem. */
export function Mieszadlo({ anim }: { anim: AnimRef }) {
  const dipol = useRef<THREE.Mesh>(null);
  useFrame((_, dt) => {
    if (dipol.current && anim.current.aktywna && anim.current.sprzet === 'statyw') dipol.current.rotation.y += dt * 14;
  });
  return (
    <group>
      <mesh position={[0, 0.022, 0]} material={PLASTIK_BIALY} castShadow>
        <boxGeometry args={[0.16, 0.044, 0.16]} />
      </mesh>
      <mesh position={[0.05, 0.022, -0.0805]} rotation={[Math.PI / 2, 0, 0]} material={PLASTIK_CIEMNY}>
        <cylinderGeometry args={[0.012, 0.012, 0.01, 14]} />
      </mesh>
      <mesh ref={dipol} position={[0, 0.052, 0]} rotation={[0, 0, Math.PI / 2]} material={PLASTIK_BIALY}>
        <capsuleGeometry args={[0.004, 0.022, 4, 8]} />
      </mesh>
    </group>
  );
}

/** Butelka tlenowa (Winklera) ze szlifowanym korkiem – próbka wody bez pęcherzyków powietrza. */
export function ButelkaTlenowa({ barwa }: { barwa?: string }) {
  const mat = useMemo(() => plyn(barwa ?? '#dbeef6'), [barwa]);
  return (
    <group>
      <mesh geometry={GEO_BUTELKA} material={SZKLO} castShadow />
      <mesh geometry={GEO_BUTELKA_PLYN} material={mat} />
      <mesh position={[0, 0.16, 0]} material={SZKLO}>
        <cylinderGeometry args={[0.014, 0.011, 0.025, 12]} />
      </mesh>
    </group>
  );
}

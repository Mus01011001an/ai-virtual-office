// Kaca cermin satu arah ruang meeting (one-way mirror): dari luar (koridor, overview) kaca gelap berkilap yang OPAK —
// isi ruangan tidak terlihat dan TIDAK memantulkan HDRI/gedung (envMapIntensity 0; dulu pantulan HDRI tampak seperti
// gedung lain, aneh). Kilap hanya dari lampu sekitar. Dari dalam ruangan kaca bening. Satu material bersama (ikut digabung StaticBatch);
// sifatnya diganti tiap frame sesuai posisi kamera — tanpa kompilasi ulang shader (fitur material tetap sama).
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { room } from '../world/layout';

export const MIRROR_GLASS = new THREE.MeshStandardMaterial({
  name: 'MirrorGlass', color: '#10141b', metalness: 0.55, roughness: 0.16, transparent: true, opacity: 1, depthWrite: false, envMapIntensity: 0,
});
const OUT = { color: new THREE.Color('#10141b'), metal: 0.55, rough: 0.16, opacity: 1, env: 0 };
const IN = { color: new THREE.Color('#c7e0f4'), metal: 0, rough: 0.05, opacity: 0.14, env: 0 };

/** Pasang sekali di scene: menukar tampilan kaca saat kamera masuk / keluar ruang meeting. */
export function MirrorGlassController() {
  const r = room('meeting');
  let last: boolean | null = null;
  useFrame(({ camera }) => {
    const p = camera.position;
    const inside = p.y < 3.1 && p.x > r.minX && p.x < r.maxX && p.z > r.minZ && p.z < r.maxZ;
    if (inside === last) return;
    last = inside;
    const s = inside ? IN : OUT;
    MIRROR_GLASS.color.copy(s.color);
    MIRROR_GLASS.metalness = s.metal;
    MIRROR_GLASS.roughness = s.rough;
    MIRROR_GLASS.opacity = s.opacity;
    MIRROR_GLASS.envMapIntensity = s.env;
  });
  return null;
}

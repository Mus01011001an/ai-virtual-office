// Kaca cermin satu arah ruang meeting (one-way mirror): dari luar (koridor, overview) tampak seperti cermin gelap
// yang memantulkan lingkungan; dari dalam ruangan tembus pandang. Satu material bersama (ikut digabung StaticBatch);
// sifatnya diganti tiap frame sesuai posisi kamera — tanpa kompilasi ulang shader (fitur material tetap sama).
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { room } from '../world/layout';

export const MIRROR_GLASS = new THREE.MeshStandardMaterial({
  name: 'MirrorGlass', color: '#9fb0c2', metalness: 1, roughness: 0.04, transparent: true, opacity: 0.95, depthWrite: false,
});
const OUT = { color: new THREE.Color('#9fb0c2'), metal: 1, rough: 0.04, opacity: 0.95, env: 1.3 };
const IN = { color: new THREE.Color('#c7e0f4'), metal: 0, rough: 0.05, opacity: 0.14, env: 1 };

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

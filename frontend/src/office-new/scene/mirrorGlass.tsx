// Kaca cermin satu arah ruang meeting (one-way mirror).
// Dari luar (koridor, overview): kaca hitam mengilap — kilau dari lampu sekitar + guratan glare diagonal halus di tiap
// panel — OPAK PENUH dan menulis depth, sehingga isi ruangan (termasuk benda transparan/aditif seperti pendar
// whiteboard) tidak pernah tembus, juga dari sudut miring. Tanpa pantulan HDRI (dulu tampak seperti gedung lain).
// Dari dalam ruangan: kaca bening. Satu material bersama (ikut digabung StaticBatch); ditukar saat kamera masuk/keluar.
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { room } from '../world/layout';

/** Guratan glare diagonal lembut (seperti pantulan cahaya di kaca gelap), dipakai sebagai emissiveMap redup. */
function glareTexture() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#000';
  g.fillRect(0, 0, 256, 512);
  g.translate(128, 256);
  g.rotate(-0.42);
  for (const [x, w, a] of [[-70, 46, 0.55], [-10, 14, 0.35], [40, 70, 0.22]] as const) {
    const grad = g.createLinearGradient(x - w, 0, x + w, 0);
    grad.addColorStop(0, 'rgba(255,255,255,0)');
    grad.addColorStop(0.5, `rgba(255,255,255,${a})`);
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grad;
    g.fillRect(x - w, -400, w * 2, 800);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export const MIRROR_GLASS = new THREE.MeshStandardMaterial({
  name: 'MirrorGlass', color: '#07090c', metalness: 0.2, roughness: 0.14, envMapIntensity: 0,
  emissive: new THREE.Color('#8ea3c4'), emissiveMap: glareTexture(), emissiveIntensity: 0.1,
  transparent: false, opacity: 1, depthWrite: true,
});

/** Pasang sekali di scene: menukar tampilan kaca saat kamera masuk / keluar ruang meeting. */
export function MirrorGlassController() {
  const r = room('meeting');
  let last: boolean | null = null;
  useFrame(({ camera }) => {
    const p = camera.position;
    const inside = p.y < 3.1 && p.x > r.minX && p.x < r.maxX && p.z > r.minZ && p.z < r.maxZ;
    if (inside === last) return;
    last = inside;
    const m = MIRROR_GLASS;
    if (inside) {
      // bening dari dalam
      m.color.set('#c7e0f4'); m.metalness = 0; m.roughness = 0.05; m.emissiveIntensity = 0;
      m.transparent = true; m.opacity = 0.14; m.depthWrite = false;
    } else {
      // hitam mengilap + glare, opak penuh (menutup isi ruangan dari sudut mana pun)
      m.color.set('#07090c'); m.metalness = 0.2; m.roughness = 0.14; m.emissiveIntensity = 0.1;
      m.transparent = false; m.opacity = 1; m.depthWrite = true;
    }
    m.needsUpdate = true; // opak ↔ transparan: program shader berganti (keduanya di-cache setelah sekali)
  });
  return null;
}

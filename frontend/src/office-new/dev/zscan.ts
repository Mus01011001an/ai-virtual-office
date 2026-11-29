// Pemindai kedip (z-fighting) — alat uji tetap (2026-11-30). Dua permukaan sebidang yang bertumpuk berkedip saat kamera
// bergerak karena GPU bergantian memilih mana yang di depan. Cara deteksi: gambar scene beberapa kali dengan near/far
// kamera sedikit digeser (presisi kedalaman berubah); piksel yang warnanya berubah antar-gambar = bertumpuk/berkedip.
// Hasil: lapisan PINK di atas layar menandai area yang berkedip + daftar permukaan yang bertabrakan (raycast).
//
// Pakai (dev lokal, atau server mana pun dengan ?zscan di URL), di console browser:
//   await __zscan.scan()            // pindai tampilan kamera sekarang → { hot, blocks }, area pink tampil
//   __zscan.ident(10)               // 10 area terpanas: titik dunia, permukaan pertama, permukaan sebidang, jarak
//   await __zscan.sweep()           // pindai semua preset kamera ruangan + sudut plafon tiap ruangan → ringkasan
//   __zscan.clear()                 // hapus lapisan pink
import * as THREE from 'three';
import type { RootState } from '@react-three/fiber';
import { useOffice, type CameraPreset } from '../store/useOffice';
import { player } from '../world/runtime';
import { ROOMS } from '../world/layout';

type R3F = RootState;
const r3f = () => (window as unknown as { __r3f?: R3F }).__r3f;

let overlay: HTMLCanvasElement | null = null;
let blocks: [number, number, number][] = [];

function render(r: R3F) {
  r.gl.setRenderTarget(null);
  r.gl.render(r.scene, r.camera);
  const ctx = r.gl.getContext();
  const W = r.gl.domElement.width, H = r.gl.domElement.height;
  const px = new Uint8Array(W * H * 4);
  ctx.readPixels(0, 0, W, H, ctx.RGBA, ctx.UNSIGNED_BYTE, px);
  return px;
}

function paint(heat: Uint8Array, W: number, H: number) {
  const host = r3f()!.gl.domElement;
  if (!overlay) {
    overlay = document.createElement('canvas');
    Object.assign(overlay.style, { position: 'fixed', pointerEvents: 'none', zIndex: '60', mixBlendMode: 'normal' });
    document.body.appendChild(overlay);
  }
  const rect = host.getBoundingClientRect();
  Object.assign(overlay.style, { left: `${rect.left}px`, top: `${rect.top}px`, width: `${rect.width}px`, height: `${rect.height}px` });
  overlay.width = W; overlay.height = H;
  const g = overlay.getContext('2d')!;
  const img = g.createImageData(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const h = heat[(H - 1 - y) * W + x]; // readPixels: baris dari bawah
    if (h <= 25) continue;
    const o = (y * W + x) * 4;
    img.data[o] = 255; img.data[o + 1] = 40; img.data[o + 2] = 200; img.data[o + 3] = 230; // pink
  }
  g.putImageData(img, 0, 0);
}

/** Pindai tampilan kamera sekarang. Orang (skinned mesh) disembunyikan selama pindai (animasi bukan kedip). */
async function scan() {
  const r = r3f();
  if (!r) throw new Error('scene belum siap');
  const people: THREE.Object3D[] = [];
  r.scene.traverse((o) => { if ((o as THREE.SkinnedMesh).isSkinnedMesh && o.visible) { o.visible = false; people.push(o); } });
  const cam = r.camera as THREE.PerspectiveCamera;
  const near0 = cam.near, far0 = cam.far;
  const shots: Uint8Array[] = [];
  for (const [n, f] of [[1, 1], [1.0007, 1], [1.0013, 1.002], [0.9993, 0.998], [1.002, 1.004], [0.998, 1.001]]) {
    cam.near = near0 * n; cam.far = far0 * f; cam.updateProjectionMatrix();
    shots.push(render(r));
  }
  cam.near = near0; cam.far = far0; cam.updateProjectionMatrix();
  people.forEach((o) => { o.visible = true; });
  const W = r.gl.domElement.width, H = r.gl.domElement.height;
  const heat = new Uint8Array(W * H);
  let hot = 0;
  for (let i = 0; i < W * H; i++) {
    let lo = 765, hi = 0;
    for (const s of shots) { const v = s[i * 4] + s[i * 4 + 1] + s[i * 4 + 2]; if (v < lo) lo = v; if (v > hi) hi = v; }
    heat[i] = Math.min(255, (hi - lo) / 2);
    if (heat[i] > 25) hot++;
  }
  const B = 12;
  blocks = [];
  for (let by = 0; by < H / B; by++) for (let bx = 0; bx < W / B; bx++) {
    let n = 0;
    for (let y = by * B; y < Math.min(H, by * B + B); y++) for (let x = bx * B; x < Math.min(W, bx * B + B); x++) if (heat[y * W + x] > 25) n++;
    if (n > 6) blocks.push([n, bx * B + B / 2, by * B + B / 2]);
  }
  blocks.sort((a, b) => b[0] - a[0]);
  paint(heat, W, H);
  return { hot, blocks: blocks.length };
}

/** Permukaan di area terpanas: titik dunia, permukaan terdepan, yang sebidang (< 2 cm) dan berikutnya. */
function ident(limit = 10) {
  const r = r3f()!;
  const W = r.gl.domElement.width, H = r.gl.domElement.height;
  const nm = (h: THREE.Intersection) => {
    const m = (h.object as THREE.Mesh).material as THREE.MeshStandardMaterial;
    return `${h.object.name || h.object.parent?.name || '?'}:${m.name || m.type.replace('Material', '')}${m.color ? `#${m.color.getHexString()}` : ''}`;
  };
  const ray = new THREE.Raycaster();
  return blocks.slice(0, limit).map(([n, x, y]) => {
    ray.setFromCamera(new THREE.Vector2((x / W) * 2 - 1, (y / H) * 2 - 1), r.camera);
    const hits = ray.intersectObjects(r.scene.children, true).filter((h) => {
      const m = (h.object as THREE.Mesh).material as THREE.Material;
      return h.object.visible !== false && m && !Array.isArray(m) && m.colorWrite !== false;
    });
    const close = hits.filter((h, i) => i > 0 && h.distance - hits[0].distance < 0.02);
    return {
      n, at: hits[0]?.point.toArray().map((v) => +v.toFixed(2)),
      first: hits[0] ? nm(hits[0]) : null,
      coplanar: close.map(nm).join(' | ') || '-',
      next: hits[1] ? `${nm(hits[1])} @+${(hits[1].distance - hits[0].distance).toFixed(3)}` : '-',
    };
  });
}

function clear() { overlay?.remove(); overlay = null; }

/** Majukan scene beberapa frame (kamera tiba di tujuan) tanpa menunggu layar — juga saat tab tersembunyi. */
function settle(frames = 90) {
  const r = r3f()!;
  const t0 = r.clock.elapsedTime;
  for (let i = 1; i <= frames; i++) r.advance(t0 + i / 30);
}

/**
 * Pindai semuanya: tiap preset kamera Overview, lalu Walk-in di keempat sudut tiap ruangan sambil menatap sudut
 * plafon (tempat kedip paling sering: pertemuan dinding, plafon, list). Mengembalikan area terpanas per tampilan.
 */
async function sweep({ corners = true, presets = true, top = 4 } = {}) {
  const st = useOffice.getState();
  const prev = { mode: st.mode, preset: st.preset, zoom: st.zoom, x: player.x, z: player.z, yaw: player.yaw, pitch: player.pitch };
  const out: Record<string, { hot: number; blocks: number; top: ReturnType<typeof ident> }> = {};
  if (presets) {
    st.setMode('overview');
    for (const p of ['overview', 'meeting', 'manager', 'pantry', 'security', 'workspace', 'lounge', 'reception', 'restroom', 'corridor'] as CameraPreset[]) {
      useOffice.getState().goPreset(p);
      settle(120);
      const z = await scan();
      out[`preset:${p}`] = { ...z, top: ident(top) };
    }
  }
  if (corners) {
    useOffice.getState().setMode('life');
    useOffice.getState().setZoom(0);
    settle(30);
    for (const room of ROOMS) {
      const cs: [number, number][] = [[room.minX, room.minZ], [room.maxX, room.minZ], [room.minX, room.maxZ], [room.maxX, room.maxZ]];
      for (const [cx, cz] of cs) {
        const x = cx + Math.sign((room.minX + room.maxX) / 2 - cx) * Math.min(1.4, (room.maxX - room.minX) / 3);
        const z = cz + Math.sign((room.minZ + room.maxZ) / 2 - cz) * Math.min(1.4, (room.maxZ - room.minZ) / 3);
        Object.assign(player, { x, z, seat: null, yaw: Math.atan2(cx - x, cz - z), facing: Math.atan2(cx - x, cz - z), pitch: 0.45 });
        settle(40);
        const res = await scan();
        out[`corner:${room.id}@${cx},${cz}`] = { ...res, top: ident(top) };
      }
    }
  }
  // kembali ke keadaan semula
  Object.assign(player, { x: prev.x, z: prev.z, yaw: prev.yaw, facing: prev.yaw, pitch: prev.pitch });
  useOffice.getState().setMode(prev.mode);
  if (prev.mode === 'overview') useOffice.getState().goPreset(prev.preset);
  useOffice.getState().setZoom(prev.zoom);
  settle(30);
  clear();
  const bad = Object.entries(out).filter(([, v]) => v.blocks > 0).map(([k, v]) => ({ view: k, hot: v.hot, blocks: v.blocks, top: v.top }));
  return { views: Object.keys(out).length, flickering: bad.length, bad };
}

export function installZScan() {
  (window as unknown as { __zscan: unknown }).__zscan = { scan, ident, clear, sweep };
}

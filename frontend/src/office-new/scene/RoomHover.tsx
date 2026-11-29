// Mode overview: ruangan di bawah kursor disorot (lantai berwarna tipis + garis tepi di atas dinding) dan diberi
// label namanya. Klik ruangan yang punya preset kamera → kamera ke ruangan itu.
import { useEffect, useMemo, useRef, useState } from 'react';
import { useThree } from '@react-three/fiber';
import { Html } from '@react-three/drei';
import * as THREE from 'three';
import { useOffice, type CameraPreset } from '../store/useOffice';
import { ROOMS, WALL_H, roomAt, type Room } from '../world/layout';
import { labelPortal } from './labels';

/** Ruangan → preset kamera (TopBar). Semua ruangan di ROOMS wajib ada di sini (tanpa entri = tidak bisa diklik). */
export const ROOM_PRESET: Record<string, CameraPreset> = {
  cubicles: 'workspace', meeting: 'meeting', manager: 'manager', studio: 'studio', server: 'server', game: 'game', security: 'security',
  kitchen: 'kitchen', reception: 'reception', lounge: 'lounge', 'wc-women': 'restroom', 'wc-men': 'restroom', corridor: 'corridor',
};

if (import.meta.env.DEV) for (const r of ROOMS) if (!ROOM_PRESET[r.id]) console.warn(`RoomHover: ruangan '${r.id}' belum punya preset kamera (tidak bisa diklik)`);

const FILL = new THREE.MeshBasicMaterial({ color: '#8fb0ff', transparent: true, opacity: 0.1, depthWrite: false });
const EDGE = new THREE.LineBasicMaterial({ color: '#9db8ff', transparent: true, opacity: 0.9, depthTest: false });

function outline(r: Room, y: number) {
  const pts = [[r.minX, r.minZ], [r.maxX, r.minZ], [r.maxX, r.maxZ], [r.minX, r.maxZ], [r.minX, r.minZ]].map(([x, z]) => new THREE.Vector3(x, y, z));
  const l = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), EDGE);
  l.renderOrder = 6;
  return l;
}

export function RoomHover() {
  const { gl, camera } = useThree();
  const goPreset = useOffice((s) => s.goPreset);
  const [hover, setHover] = useState<Room | null>(null);
  const cur = useRef<Room | null>(null);

  useEffect(() => {
    const el = gl.domElement;
    const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), hit = new THREE.Vector3();
    const floor = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
    const at = (e: PointerEvent) => {
      const b = el.getBoundingClientRect();
      ndc.set(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1);
      ray.setFromCamera(ndc, camera);
      return ray.ray.intersectPlane(floor, hit) ? roomAt(hit.x, hit.z) ?? null : null;
    };
    const move = (e: PointerEvent) => { const r = at(e); if (r !== cur.current) { cur.current = r; setHover(r); } };
    const leave = () => { cur.current = null; setHover(null); };
    let down = { x: 0, y: 0 };
    const press = (e: PointerEvent) => { down = { x: e.clientX, y: e.clientY }; };
    // klik (bukan geser kamera) di ruangan ber-preset → kamera ke sana; klik pada agen (memilih agen) tidak ikut pindah
    const click = (e: MouseEvent) => {
      if (Math.hypot(e.clientX - down.x, e.clientY - down.y) > 5) return;
      const r = at(e as PointerEvent);
      const p = r && ROOM_PRESET[r.id];
      if (!p) return;
      const before = useOffice.getState().selectedId;
      setTimeout(() => { if (useOffice.getState().selectedId === before) goPreset(p); }, 0);
    };
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerleave', leave);
    el.addEventListener('pointerdown', press);
    el.addEventListener('click', click);
    return () => {
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerleave', leave);
      el.removeEventListener('pointerdown', press);
      el.removeEventListener('click', click);
    };
  }, [gl, camera, goPreset]);

  const geo = useMemo(() => hover && { top: outline(hover, WALL_H + 0.03), low: outline(hover, 0.04) }, [hover]);
  useEffect(() => () => { geo?.top.geometry.dispose(); geo?.low.geometry.dispose(); }, [geo]);
  if (!hover || !geo) return null;
  const w = hover.maxX - hover.minX, d = hover.maxZ - hover.minZ;
  const cx = (hover.minX + hover.maxX) / 2, cz = (hover.minZ + hover.maxZ) / 2;
  return (
    <group>
      <mesh position={[cx, 0.03, cz]} rotation-x={-Math.PI / 2} material={FILL} renderOrder={5}>
        <planeGeometry args={[w, d]} />
      </mesh>
      <primitive object={geo.top} />
      <primitive object={geo.low} />
      <Html portal={labelPortal} position={[cx, WALL_H + 0.4, cz]} center zIndexRange={[30, 0]} style={{ pointerEvents: 'none' }}>
        <div className="whitespace-nowrap rounded-lg bg-[rgb(14_17_26/0.82)] px-2.5 py-1 text-[12px] font-semibold text-white shadow">
          {hover.name}{ROOM_PRESET[hover.id] && <span className="ml-1.5 font-normal text-white/60">Click to view</span>}
        </div>
      </Html>
    </group>
  );
}


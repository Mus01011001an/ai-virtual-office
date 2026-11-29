// Lantai ruang meeting yang benar-benar memantulkan ruangan (2026-11-30): neon biru, meja putih, kursi, lampu sorot
// & whiteboard terlihat terbalik di lantai poles — sedikit buram & memudar seperti ubin mengilap sungguhan (foto
// referensi pemilik). Dulu "kilap" hanya titik-titik lampu berbentuk oval (specular point light), tidak tampak nyata.
// Pantulan = scene digambar sekali lagi dari kamera cermin (resolusi rendah + blur) → hanya dipasang saat kamera ada
// di dalam ruang meeting dan grafis Medium/High; di luar ruangan / Low tidak ada biaya tambahan.
import { useMemo, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { MeshReflectorMaterial } from '@react-three/drei';
import * as THREE from 'three';
import { room } from '../world/layout';
import { GFX, Q } from './quality';

const R = room('meeting');
const W = R.maxX - R.minX, D = R.maxZ - R.minZ;

/** Ubin gelap 1,25 m dengan nat tipis (petak ubin terlihat di pantulan, seperti foto). */
function tileTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d')!;
  g.fillStyle = '#ffffff';
  g.fillRect(0, 0, 256, 256);
  g.fillStyle = '#7d8089';
  g.fillRect(0, 0, 256, 3);
  g.fillRect(0, 0, 3, 256);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(W / 1.25, D / 1.25);
  t.anisotropy = 8;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function MeetingFloor() {
  const [inside, setInside] = useState(false);
  const last = useRef(false);
  const map = useMemo(tileTexture, []);
  useFrame(({ camera }) => {
    const p = camera.position;
    const now = p.y < 3.1 && p.x > R.minX && p.x < R.maxX && p.z > R.minZ && p.z < R.maxZ;
    if (now !== last.current) { last.current = now; setInside(now); }
  });
  if (!inside || !Q.pbr) return null;
  const res = GFX === 'high' ? 1024 : 512;
  return (
    <mesh position={[(R.minX + R.maxX) / 2, 0.004, (R.minZ + R.maxZ) / 2]} rotation-x={-Math.PI / 2}>
      <planeGeometry args={[W, D]} />
      <MeshReflectorMaterial
        map={map}
        color="#16171b"
        roughness={0.92}
        metalness={0.1}
        resolution={res}
        blur={[180, 40]}
        mixBlur={0.55}
        mixStrength={10}
        mixContrast={1.05}
        mirror={1}
        depthScale={1.1}
        minDepthThreshold={0.35}
        maxDepthThreshold={1.4}
        depthToBlurRatioBias={0.3}
      />
    </mesh>
  );
}

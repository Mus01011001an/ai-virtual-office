// Smart whiteboard ruang meeting (dinding timur, ujung meja): layar tipis berbingkai hitam dengan pendar LED biru di
// belakangnya; isinya gambar Excalidraw yang disimpan. Klik (overview) atau E (walk-in) membuka editor.
// Di luar StaticBatch (isi berubah). TV catatan dihapus 2026-11-29 (whiteboard menggantikan posisinya).
import { useEffect, useState } from 'react';
import type { ThreeEvent } from '@react-three/fiber';
import * as THREE from 'three';
import { RoundedBox } from '@react-three/drei';
import { useOffice } from '../store/useOffice';
import { useMeetingBoard } from '../store/meetingBoard';
import { MEETING_BOARD } from '../world/layout';
import { useCanvasTexture, FONT, MONO } from './canvasTexture';

const pointer = (on: boolean) => () => { document.body.style.cursor = on ? 'pointer' : ''; };
const openEditor = (e: ThreeEvent<MouseEvent>) => { e.stopPropagation(); useOffice.getState().openModal('meetingBoard'); };

const BEZEL = new THREE.MeshStandardMaterial({ color: '#0c0d10', metalness: 0.4, roughness: 0.35 });

/** Pendar biru lembut di dinding sekeliling layar (aditif, tanpa lampu tambahan). */
function useHalo() {
  return useCanvasTexture(256, 128, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    const g = ctx.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w / 2);
    g.addColorStop(0, 'rgba(70,130,255,0.9)');
    g.addColorStop(0.55, 'rgba(50,100,255,0.35)');
    g.addColorStop(1, 'rgba(40,80,255,0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  }, []);
}

/** Layar kosong: kanvas putih + ajakan menulis. */
function useEmpty() {
  return useCanvasTexture(1280, 640, (ctx, w, h) => {
    ctx.fillStyle = '#fbfcfe';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#e6eaf2';
    ctx.lineWidth = 1;
    for (let x = 40; x < w; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke(); }
    for (let y = 40; y < h; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }
    ctx.textAlign = 'center';
    ctx.fillStyle = '#3b6cff';
    ctx.font = `700 26px ${MONO}`;
    ctx.fillText('SMART WHITEBOARD', w / 2, h / 2 - 20);
    ctx.fillStyle = '#8b93a7';
    ctx.font = `500 30px ${FONT}`;
    ctx.fillText('Click or press E to draw', w / 2, h / 2 + 28);
  }, []);
}

export function MeetingBoards() {
  const source = useOffice((s) => s.source);
  const load = useMeetingBoard((s) => s.load);
  const preview = useMeetingBoard((s) => s.whiteboard.preview);
  useEffect(() => { void load(); }, [load, source]);
  const empty = useEmpty();
  const halo = useHalo();
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    if (!preview) { setTex(null); return; }
    let alive = true;
    new THREE.TextureLoader().load(preview, (t) => {
      if (!alive) { t.dispose(); return; }
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      setTex((old) => { old?.dispose(); return t; });
    });
    return () => { alive = false; };
  }, [preview]);
  const b = MEETING_BOARD;
  // dinding timur (x = −2,5), layar menghadap −x
  return (
    <group position={[b.x, b.y, b.z]} rotation-y={-Math.PI / 2}>
      <mesh position={[0, 0, -0.01]} scale={[b.w * 1.45, b.h * 1.7, 1]}>
        <planeGeometry />
        <meshBasicMaterial map={halo} transparent opacity={0.55} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
      </mesh>
      <RoundedBox args={[b.w + 0.16, b.h + 0.16, 0.05]} radius={0.07} smoothness={4} position={[0, 0, 0.015]} material={BEZEL} />
      <mesh position={[0, 0, 0.0415]} onClick={openEditor} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <planeGeometry args={[b.w, b.h]} />
        <meshBasicMaterial map={tex ?? empty} toneMapped={false} />
      </mesh>
      {/* lampu status kecil di bingkai bawah */}
      <mesh position={[b.w / 2 - 0.08, -b.h / 2 - 0.045, 0.042]}>
        <circleGeometry args={[0.008, 12]} />
        <meshBasicMaterial color="#4f8bff" toneMapped={false} />
      </mesh>
    </group>
  );
}

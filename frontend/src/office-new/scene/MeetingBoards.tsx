// Ruang meeting: whiteboard dinding utara (isi = gambar Excalidraw yang disimpan) dan TV dinding timur (agenda &
// catatan + status proyek). Klik (overview) atau E (walk-in) membuka editornya. Di luar StaticBatch (isi berubah).
import { useEffect, useMemo, useState } from 'react';
import type { ThreeEvent } from '@react-three/fiber';
import * as THREE from 'three';
import { useOffice, selectProject } from '../store/useOffice';
import { useMeetingBoard } from '../store/meetingBoard';
import { useSummon } from '../store/summon';
import { AGENT_IDS } from '../core/types';
import { MEETING_BOARD, MEETING_TV } from '../world/layout';
import { useCanvasTexture, fitText, FONT, MONO } from './canvasTexture';

const pointer = (on: boolean) => () => { document.body.style.cursor = on ? 'pointer' : ''; };
const open = (m: 'meetingBoard' | 'meetingNotes') => (e: ThreeEvent<MouseEvent>) => { e.stopPropagation(); useOffice.getState().openModal(m); };

const FRAME = new THREE.MeshStandardMaterial({ color: '#c9ccd1', metalness: 0.7, roughness: 0.35 });
const BEZEL = new THREE.MeshStandardMaterial({ color: '#101114', metalness: 0.3, roughness: 0.4 });

/** Papan kosong: permukaan putih + ajakan menulis tipis. */
function useEmptyBoard() {
  return useCanvasTexture(1024, 455, (ctx, w, h) => {
    ctx.fillStyle = '#f8f9fb';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#b3b9c6';
    ctx.font = `600 34px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.fillText('Whiteboard — click or press E to draw', w / 2, h / 2 + 12);
  }, []);
}

function Board() {
  const preview = useMeetingBoard((s) => s.whiteboard.preview);
  const empty = useEmptyBoard();
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    if (!preview) { setTex(null); return; }
    let alive = true;
    new THREE.TextureLoader().load(preview, (t) => {
      if (!alive) { t.dispose(); return; }
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 4;
      setTex((old) => { old?.dispose(); return t; });
    });
    return () => { alive = false; };
  }, [preview]);
  const b = MEETING_BOARD;
  return (
    <group position={[b.x, b.y, b.z]}>
      <mesh position={[0, 0, 0.02]} material={FRAME}><boxGeometry args={[b.w + 0.08, b.h + 0.08, 0.04]} /></mesh>
      <mesh position={[0, 0, 0.041]} onClick={open('meetingBoard')} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <planeGeometry args={[b.w, b.h]} />
        <meshBasicMaterial map={tex ?? empty} toneMapped={false} />
      </mesh>
      {/* baki spidol */}
      <mesh position={[0, -b.h / 2 - 0.06, 0.06]} material={FRAME}><boxGeometry args={[b.w * 0.6, 0.03, 0.08]} /></mesh>
    </group>
  );
}

function Tv() {
  const project = useOffice(selectProject);
  const notes = useMeetingBoard((s) => s.notes.text);
  const here = useSummon((s) => Object.keys(s.spots).length);
  const scheduled = useOffice((s) => AGENT_IDS.filter((id) => s.agents[id].place === 'meeting' && s.agents[id].arrived).length);
  const lines = useMemo(() => notes.split('\n').map((l) => l.trimEnd()).filter((l, i, a) => l || (i > 0 && a[i - 1])), [notes]);
  const tex = useCanvasTexture(1024, 576, (ctx, w, h) => {
    const g = ctx.createLinearGradient(0, 0, w, h);
    g.addColorStop(0, '#0b1222');
    g.addColorStop(1, '#16213d');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#7c9cff';
    ctx.font = `700 26px ${MONO}`;
    const people = here + scheduled;
    ctx.fillText(people ? `● MEETING · ${people} in the room` : 'MEETING ROOM', 44, 58);
    ctx.fillStyle = '#e9edf5';
    ctx.font = `800 44px ${FONT}`;
    ctx.fillText(fitText(ctx, project ? project.title : 'Agenda & notes', w - 88), 44, 124);
    ctx.font = `500 30px ${FONT}`;
    if (!lines.length) {
      ctx.fillStyle = '#7f8aa3';
      ctx.fillText('No notes yet — click or press E to write the agenda.', 44, 200);
      return;
    }
    let y = 192;
    for (const raw of lines) {
      const bullet = /^\s*[-*•]\s+/.test(raw);
      const text = raw.replace(/^\s*[-*•]\s+/, '');
      ctx.fillStyle = bullet ? '#c9d1e3' : '#e9edf5';
      ctx.font = `${bullet ? 500 : 700} 30px ${FONT}`;
      if (bullet) { ctx.fillStyle = '#7c9cff'; ctx.fillText('•', 44, y); ctx.fillStyle = '#c9d1e3'; }
      ctx.fillText(fitText(ctx, text, w - 120), bullet ? 72 : 44, y);
      y += 42;
      if (y > h - 24) break;
    }
  }, [project?.title, lines.join('\n'), here, scheduled]);
  const t = MEETING_TV;
  // TV di dinding timur (x = −2,5), layar menghadap −x
  return (
    <group position={[t.x, t.y, t.z]} rotation-y={-Math.PI / 2}>
      <mesh position={[0, 0, -0.03]} material={BEZEL}><boxGeometry args={[t.w + 0.08, t.h + 0.08, 0.05]} /></mesh>
      <mesh position={[0, 0, 0.0]} onClick={open('meetingNotes')} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <planeGeometry args={[t.w, t.h]} />
        <meshBasicMaterial map={tex} toneMapped={false} />
      </mesh>
    </group>
  );
}

export function MeetingBoards() {
  const source = useOffice((s) => s.source);
  const load = useMeetingBoard((s) => s.load);
  useEffect(() => { void load(); }, [load, source]);
  return (
    <>
      <Board />
      <Tv />
    </>
  );
}

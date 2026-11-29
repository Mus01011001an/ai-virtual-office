// The office building, made of Synty POLYGON Office pieces placed on the floor plan in world/layout.ts.
import { Suspense, useEffect, useMemo, useRef } from 'react';
import { useFrame, type ThreeEvent } from '@react-three/fiber';
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { useOffice, selectProject } from '../store/useOffice';
import { AGENT_IDS } from '../core/types';
import { PROFILES } from '../core/agents';
import {
  FLOOR, ROOMS, WALL_RUNS, PIECE, piecePlacement, DESKS, STAFF_DESKS, MEETING_TABLE, MEETING_SEATS,
  WHITEBOARD, SOFA, LOUNGE_TABLE, KITCHEN_ISLAND, RECEPTION, RECEPTIONIST, LOBBY_SOFA, PLANTS,
  FLOOR_DECOR, WIDE, DOOR_OPEN, LARGE_DOOR_HALF, DESK_ROT, SOC_DESKS, roomAt, type WallStyle,
  BILLIARD, COMMUNAL, WALL_H, MANAGER_DX, PANTRY_XFORM, type WallRun, type PieceKind,
} from '../world/layout';
import { Bookcase, StaffDesk, Workstation } from './Furniture';
import { Fitout } from './Fitout';
import { StaticBatch } from './StaticBatch';
import { Q } from './quality';
import { SecurityLive } from './Security';
import { BEACONS, TV_Z, VIDEO_WALL } from './socScreens';
import { Prop, type Palette } from './assets';
import { asset } from './assetMode';
import { fitDecorToKit } from './fallback/fitDecor';
import { kitModel } from './fallback/kitModels';
import { sfx } from './sfx';
import { MIRROR_GLASS } from './mirrorGlass';
import { useCanvasTexture, roundRect, fitText, FONT, MONO } from './canvasTexture';
import { agentBodies, player, shotCamera, walkers } from '../world/runtime';

const pointer = (on: boolean) => () => { document.body.style.cursor = on ? 'pointer' : ''; };
const click = (fn: () => void) => (e: ThreeEvent<MouseEvent>) => { e.stopPropagation(); fn(); };

// ------------------------------------------------------------------ building shell
const STYLE_PREFIX: Record<WallStyle, string> = { blank: 'B:Wall_Blank', trim: 'B:Wall_Trim', baseboard: 'B:Wall_Baseboard', brick: 'B:Wall_Brick' };
const WINDOW_N = ['01', '02', '04'];
const BLIND_STATES = ['Open', 'Up', 'Down', 'Open', 'Closed'];
/** Door leaves by the room they open into. */
const DOOR_LEAF: Record<string, string> = { server: 'B:Door_05', cubicles: 'B:Door_04', lounge: 'B:Door_03', reception: 'B:Door_02', 'wc-women': 'B:Door_01', 'wc-men': 'B:Door_01' };

/** A door leaf: hinge position in the wall piece's frame, which way it swings (+1 / -1), and where the model sits relative to the hinge. */
interface Leaf { model: string; x: number; z: number; swing: number; offset?: [number, number] }
interface Piece {
  key: string; model: string; pos: [number, number, number]; rot: number; palette: Palette; low: boolean;
  blinds?: string; elevator?: boolean; pillar?: string; hide?: string[];
  /** Kaca ruang meeting: cermin satu arah, tanpa tirai. */
  mirror?: boolean;
  /** Dinding dalam: [potong di x lokal 0, potong di ujung, panjang potongan, skala tinggi] — lihat trimFor. */
  trim?: [number, number, number, number];
  /** Door leaves, the middle and half width of the opening (piece frame x), and whether there are light switches beside it. */
  door?: { leaves: Leaf[]; mid: number; half: number; switches: boolean };
}
const single = (model: string, back: boolean, z = 0.075): Piece['door'] => ({ mid: 1.25, half: 0.55, switches: true, leaves: [{ model, x: DOOR_OPEN[0] + 0.021, z, swing: back ? 1 : -1 }] }); // engsel tepat di dalam kusen (jamb 18 mm + celah 3 mm)
/** The glass wall's own door (frame x 0.11..1.2), hinged at its left edge. */
const glassDoor = (back: boolean): Piece['door'] => ({ mid: 0.65, half: 0.5, switches: false, leaves: [{ model: 'SM_Bld_Glass_Door_01', x: 0.11, z: 0.12, swing: back ? 1 : -1, offset: [-0.11, -0.12] }] });
const double = (): Piece['door'] => ({
  mid: 2.5, half: LARGE_DOOR_HALF, switches: true,
  leaves: [{ model: 'B:Door_Large_01_L', x: 2.5 - LARGE_DOOR_HALF, z: 0.11, swing: -1 }, { model: 'B:Door_Large_01_R', x: 2.5 + LARGE_DOOR_HALF, z: 0.11, swing: 1 }],
});

/**
 * Pertemuan dinding berbentuk T (penyekat menempel dinding koridor / dinding luar): dulu ujung penyekat sebidang dengan
 * muka dinding yang ditemuinya, dan puncaknya sebidang dengan puncak dinding itu → kedip (pemindai __zscan 2026-11-30).
 * Dinding dalam kini dimundurkan 1,2 cm di ujung jalurnya (ujungnya tersembunyi di dalam tebal dinding yang ditemui)
 * dan puncaknya sedikit lebih tinggi (dinding sepanjang z 1,5 mm, sepanjang x 3 mm) sehingga tidak pernah sebidang.
 * Dinding keliling luar tidak diubah.
 */
const TRIM = 0.012;
const isOuter = (run: WallRun) => {
  const alongX = run.a[1] === run.b[1];
  return alongX ? (Math.abs(run.a[1]) === 15 || (run.a[1] === -2.5 && Math.min(run.a[0], run.b[0]) >= 20)) : (run.a[0] === -20 || run.a[0] === 30);
};
function trimFor(run: WallRun, span: number, pos: [number, number, number], rot: number): Piece['trim'] {
  if (isOuter(run)) return undefined;
  const L = PIECE * span;
  const end = (lx: number): [number, number] => [pos[0] + lx * Math.cos(rot), pos[2] - lx * Math.sin(rot)];
  const at = (p: [number, number], q: [number, number]) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.01;
  const ends = [run.a, run.b] as [number, number][];
  const s0 = ends.some((e) => at(end(0), e)) ? TRIM : 0;
  const s1 = ends.some((e) => at(end(L), e)) ? TRIM : 0;
  const alongX = run.a[1] === run.b[1];
  return [s0, s1, L, alongX ? 1.001 : 1.0005];
}

function wallPieces(): Piece[] {
  // Cycle through the variants (window frames, blind positions) so every one of them shows up somewhere.
  const counters: Record<string, number> = {};
  const cycle = <T,>(key: string, list: readonly T[]) => list[(counters[key] = (counters[key] ?? -1) + 1) % list.length];
  return WALL_RUNS.flatMap((run, r) => run.pieces.map((kind, i): Piece | null => {
    const piece = makePiece(run, r, kind, i);
    if (!piece) return null;
    const wide = WIDE.has(kind);
    return { ...piece, trim: trimFor(run, wide ? 2 : 1, piece.pos, piece.rot) };
  }).filter((x): x is Piece => !!x));

  function makePiece(run: WallRun, r: number, kind: PieceKind, i: number): Piece | null {
    if (kind === 'open' || kind === 'covered') return null;
    const wide = WIDE.has(kind);
    const p = piecePlacement(run, i, wide ? 2 : 1);
    // The room each side of the piece: the face side picks colour and wall family.
    const mid = (p.lo + p.hi) / 2;
    const n = run.face === '+z' ? [0, 0.6] : run.face === '-z' ? [0, -0.6] : run.face === '+x' ? [0.6, 0] : [-0.6, 0];
    const at = (k: number) => (p.alongX ? roomAt(mid + n[0] * k, p.fixed + n[1] * k) : roomAt(p.fixed + n[0] * k, mid + n[1] * k));
    const front = at(1), back = at(-1);
    const S = STYLE_PREFIX[front?.style ?? 'blank'];
    const glassy = kind.startsWith('glass') || kind.startsWith('low');
    const base = { key: `${r}-${i}`, pos: p.pos, rot: p.rot, palette: (glassy ? '01' : front?.walls ?? '01') as Palette, low: kind === 'low' || kind === 'lowgap' };
    // ruang meeting modern: kaca cermin satu arah polos (tanpa tirai)
    if (glassy && (front?.id === 'meeting' || back?.id === 'meeting')) {
      if (kind === 'glass') return { ...base, model: 'B:Wall_Glass_01', mirror: true };
      if (kind === 'glassdoor') return { ...base, model: 'B:Wall_Glass_Door_01', pillar: 'B:Wall_Glass_Pillar_01', hide: ['SM_Bld_Glass_Door_01'], door: glassDoor(front?.id === 'corridor'), mirror: true };
    }
    switch (kind) {
      case 'solid': case 'whiteboard': return { ...base, model: `${S}_01` };
      case 'window': {
        const w = cycle(S, WINDOW_N);
        // Cyber Security keeps its blinds shut
        return { ...base, model: `${S}_Window_${w}`, blinds: `B:Wall_Window_Blinds_${front?.id === 'security' ? 'Closed' : cycle(w, BLIND_STATES)}_${w}` };
      }
      case 'window2x': return { ...base, model: `${S}_Window_03`, blinds: `B:Wall_Window_Blinds_${cycle('03', BLIND_STATES)}_03` };
      case 'door': {
        // restroom doors open into the restroom; the rest open into the room they face
        const wc = !!back?.id.startsWith('wc');
        return { ...base, model: `${S}_Door_01`, door: single(DOOR_LEAF[wc ? back!.id : front?.id ?? ''] ?? 'B:Door_02', wc) };
      }
      case 'doorLarge': return { ...base, model: `${S}_Door_Large_01`, door: double() };
      case 'elevator': return { ...base, model: r === 1 ? `${S}_Elevator_01` : 'B:Wall_Brick_Elevator_01', elevator: true };
      // glass next to a restroom keeps its blinds shut; Cyber Security's are rolled up so the corridor sees the video wall
      case 'glass': return { ...base, model: 'B:Wall_Glass_01', blinds: `B:Wall_Glass_Window_Blinds_${back?.id.startsWith('wc') ? 'Closed' : back?.id === 'security' ? 'Up' : cycle('glass', ['Open', 'Down', 'Up'])}_01` };
      // the piece's own all-glass door is invisible; a framed door that swings open reads as a door
      case 'glassdoor': return { ...base, model: 'B:Wall_Glass_Door_01', pillar: 'B:Wall_Glass_Pillar_01', hide: ['SM_Bld_Glass_Door_01'], door: glassDoor(front?.id === 'corridor') };
      case 'glassLarge': return { ...base, model: 'B:Wall_Glass_Large_01', blinds: `B:Wall_Glass_Large_Window_Blinds_${front?.id === 'meeting' || back?.id === 'meeting' ? 'Open' : back?.id === 'security' ? 'Up' : cycle('glassLarge', ['Up', 'Down'])}_01`, pillar: 'B:Wall_Glass_Pillar_02' };
      case 'glassLargeDoor': return { ...base, model: 'B:Wall_Glass_Large_Door_01', pillar: 'B:Wall_Glass_Pillar_02', door: double() };
      // the cut-down front wall: plain and in the room's colour, not squashed brick
      case 'low': return { ...base, model: 'B:Wall_Blank_01', palette: (front?.walls ?? '01') as Palette };
      case 'lowgap': return { ...base, model: 'B:Wall_Brick_Door_01' };
    }
    return null;
  }
}

/**
 * Should a door open? Only for someone in front of it and heading into it (or already in the doorway),
 * so people walking past along the wall don't set it off. Frame: centre c, along-wall axis a, normal n.
 */
function wantsThrough(c: { x: number; z: number }, a: [number, number], half: number) {
  const n: [number, number] = [-a[1], a[0]];
  const check = (x: number, z: number, rot: number) => {
    const dx = x - c.x, dz = z - c.z;
    const u = dx * a[0] + dz * a[1], v = dx * n[0] + dz * n[1];
    if (Math.abs(u) > half + 0.4 || Math.abs(v) > 1.8) return false;
    if (Math.abs(v) < 0.4) return true;
    const toward = -Math.sign(v) * (Math.sin(rot) * n[0] + Math.cos(rot) * n[1]);
    return toward > 0.35;
  };
  for (const b of Object.values(agentBodies)) if (check(b.x, b.z, b.rot)) return true;
  for (const w of walkers) if (check(w.x, w.z, w.rot)) return true;
  if (shotCamera.active && check(shotCamera.x, shotCamera.z, shotCamera.rot)) return true;
  return useOffice.getState().mode === 'life' && check(player.x, player.z, player.facing);
}

/** Doors stay shut and swing open when someone comes close, then close again behind them. */
function Door({ p }: { p: Piece }) {
  const door = p.door!;
  // Mode ringan: daun pintu (beranimasi, tidak bisa digabung) tidak digambar di Overview — dari atas hampir tak terlihat.
  const hideLite = useOffice((st) => !Q.doorsOverview && st.mode === 'overview');
  const hinges = useRef<(THREE.Group | null)[]>([]);
  const angle = useRef(0);
  const frame = useMemo(() => {
    const c = Math.cos(p.rot), s = Math.sin(p.rot);
    return {
      center: { x: p.pos[0] + door.mid * c + 0.075 * s, z: p.pos[2] - door.mid * s + 0.075 * c },
      along: [c, -s] as [number, number],
      half: door.half,
    };
  }, [p, door]);
  const wasOpen = useRef(false);
  useFrame((_, dt) => {
    const open = wantsThrough(frame.center, frame.along, frame.half);
    // bunyi pintu tepat saat mulai membuka / menutup
    if (open !== wasOpen.current) { wasOpen.current = open; sfx.door(frame.center.x, frame.center.z, open); }
    angle.current = THREE.MathUtils.damp(angle.current, open ? 1.45 : 0, 5, Math.min(dt, 0.05));
    door.leaves.forEach((l, i) => { const g = hinges.current[i]; if (g) g.rotation.y = l.swing * angle.current; });
  });
  return (
    <>
      {door.leaves.map((l, i) => (
        <group key={i} ref={(g) => { hinges.current[i] = g; }} position={[l.x, 0, l.z]} userData={{ noBatch: true }} visible={!hideLite}>
          <Prop name={l.model} position={l.offset ? [l.offset[0], 0, l.offset[1]] : undefined} glass={p.mirror ? MIRROR_GLASS : undefined} />
        </group>
      ))}
      {door.switches && (
        <>
          <Prop name="Socket_Switch_01" position={[door.mid - door.half - 0.3, 1.2, 0.17]} />
          <Prop name="Socket_Wall_02" position={[door.mid - door.half - 0.3, 0.3, 0.17]} />
        </>
      )}
    </>
  );
}

function Walls() {
  const pieces = useMemo(wallPieces, []);
  return (
    <>
      {pieces.map((p) => (
        <group key={p.key} position={p.pos} rotation-y={p.rot}>
          <group position={[p.trim?.[0] ?? 0, 0, 0]} scale={p.trim ? [(p.trim[2] - p.trim[0] - p.trim[1]) / p.trim[2], p.trim[3], 1] : 1}>
            <Prop name={p.model} scale={p.low ? [1, 0.36, 1] : 1} palette={p.palette} hide={p.hide} glass={p.mirror ? MIRROR_GLASS : undefined} />
            {p.blinds && <Prop name={p.blinds} />}
          </group>
          {p.pillar && <Prop name={p.pillar} />}
          {p.door && <Door p={p} />}
          {p.elevator && (
            <>
              <Prop name="B:Elevator_01" />
              <Prop name="B:Roof_01" position={[0, 2.95, -2.5]} />
              <Prop name={p.model.includes('Brick') ? 'Elevator_Button_02' : 'Elevator_Button_01'} position={[2.3, 1.25, 0.24]} />
            </>
          )}
        </group>
      ))}
    </>
  );
}

function Floors() {
  const tiles = useMemo(() => ROOMS.flatMap((r) => {
    const out: { key: string; name: string; palette: typeof r.palette; x: number; z: number }[] = [];
    // a tile belongs to the first room that contains it (the restrooms sit inside the lounge's box)
    for (let x = r.minX; x < r.maxX - 0.01; x += PIECE) for (let z = r.minZ; z < r.maxZ - 0.01; z += PIECE) if (roomAt(x + PIECE / 2, z + PIECE / 2) === r) out.push({ key: `${r.id}${x},${z}`, name: r.floor, palette: r.palette, x, z });
    return out;
  }), []);
  return <>{tiles.map((t) => <Prop key={t.key} name={t.name} palette={t.palette} position={[t.x, 0, t.z]} />)}</>;
}

/** Lawn, sidewalk, trees and lamps around the building. */
/** Low-poly fir trees (three stacked cones), one instanced mesh for the whole ring around the building. */
const PINES = (() => {
  const out: [number, number, number][] = [];
  const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
  let i = 0;
  const band = (x0: number, x1: number, z0: number, z1: number, step: number) => {
    for (let x = x0; x <= x1; x += step) for (let z = z0; z <= z1; z += step) {
      i++;
      const px = x + (rnd(i) - 0.5) * step * 0.7, pz = z + (rnd(i + 99) - 0.5) * step * 0.7;
      // jalur kosong di depan pintu utama: walk-in dimulai di trotoar (PLAYER_SPAWN), kamera tidak tertutup pohon
      if (px > -23 && px < -7 && pz > 19 && pz < 29) continue;
      out.push([px, pz, 0.75 + rnd(i + 7) * 0.6]);
    }
  };
  band(-35, 39, -29, -19, 3.4); // behind
  band(-35, 39, 22.5, 30, 3.4); // in front, past the street
  band(-35, -27, -16, 20, 3.4); // west
  band(35, 41, -16, 20, 3.4); // east, clear of the east wing and its elevator
  return out;
})();

function Pines() {
  const crown = useRef<THREE.InstancedMesh>(null!);
  const trunk = useRef<THREE.InstancedMesh>(null!);
  const geo = useMemo(() => {
    // pinus Blender (6 tingkat kerucut bergerigi, terkulai) bila GLB kit ada; kalau tidak, 3 kerucut lama
    const tag = (name: string) => { const m = new THREE.MeshBasicMaterial(); m.name = name; return m; };
    const pine = kitModel('pine', tag);
    const part = (name: string) => {
      const list: THREE.BufferGeometry[] = [];
      pine?.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && (m.material as THREE.Material).name === name) list.push(m.geometry.clone().applyMatrix4(m.matrix)); });
      return list.length ? mergeGeometries(list.map((g) => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (k !== 'position' && k !== 'normal') x.deleteAttribute(k); return x; })) : null;
    };
    return {
      crown: part('Leaf') ?? mergeGeometries([
        new THREE.ConeGeometry(1.3, 2.0, 7).translate(0, 1.7, 0),
        new THREE.ConeGeometry(1.0, 1.8, 7).translate(0, 2.65, 0),
        new THREE.ConeGeometry(0.68, 1.5, 7).translate(0, 3.5, 0),
      ])!,
      trunk: part('Trunk') ?? new THREE.CylinderGeometry(0.14, 0.2, 1.0, 6).translate(0, 0.5, 0),
    };
  }, []);
  useEffect(() => {
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    PINES.forEach(([x, z, s], i) => {
      m.compose(new THREE.Vector3(x, 0, z), q.setFromEuler(e.set(0, i * 1.7, 0)), new THREE.Vector3(s, s * (0.9 + (i % 3) * 0.12), s));
      crown.current.setMatrixAt(i, m);
      trunk.current.setMatrixAt(i, m);
    });
    crown.current.instanceMatrix.needsUpdate = true;
    trunk.current.instanceMatrix.needsUpdate = true;
  }, []);
  return (
    <>
      <instancedMesh ref={crown} args={[geo.crown, undefined, PINES.length]} castShadow receiveShadow>
        <meshStandardMaterial color="#2d5a3c" roughness={0.9} flatShading />
      </instancedMesh>
      <instancedMesh ref={trunk} args={[geo.trunk, undefined, PINES.length]} castShadow>
        <meshStandardMaterial color="#5a3d28" roughness={1} flatShading />
      </instancedMesh>
    </>
  );
}

const LAMPS = [-13, -5, 3, 11];
function Outside() {
  const walk = useMemo(() => Array.from({ length: 18 }, (_, i) => FLOOR.minX - 2.5 + i * PIECE), []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, 0]} receiveShadow>
        <planeGeometry args={[220, 220]} />
        <meshStandardMaterial color="#2c4a2c" roughness={1} />
      </mesh>
      {walk.map((x) => <Prop key={x} name="B:Floor_Concrete_01" position={[x, -0.01, FLOOR.maxZ + 1.0]} />)}
      {[-17, -9, -1, 7, 15].map((x, i) => <Prop key={x} name="Tree_Round_01" position={[x, 0, FLOOR.maxZ + 6]} scale={1.4 + (i % 2) * 0.3} />)}
      <Pines />
      {/* street lamps, lit for the evening */}
      {LAMPS.map((x) => (
        <group key={x} position={[x, 0, FLOOR.maxZ + 3.4]}>
          <Prop name="LampPost_01" rot={Math.PI} />
          <mesh position={[0, 3.32, -0.55]}>
            <sphereGeometry args={[0.12, 10, 8]} />
            <meshBasicMaterial color={[6, 4.2, 2.2]} toneMapped={false} />
          </mesh>
        </group>
      ))}
      <pointLight position={[-15, 2.75, 16.3]} intensity={8} distance={7} decay={2} color="#ffd9a8" />
      {[-21.5, 21.5].map((x) => [-0.5, 3].map((z) => <Prop key={`${x}${z}`} name="Small_Hedge_01" position={[x, 0, z]} rot={Math.PI / 2} />))}
      <Prop name="Outdoor_Seat_01" position={[-2, 0, FLOOR.maxZ + 4.4]} rot={Math.PI} />
    </group>
  );
}

// ------------------------------------------------------------------ live screens
function Whiteboard() {
  const project = useOffice(selectProject);
  const tasks = useOffice((s) => s.tasks);
  const openModal = useOffice((s) => s.openModal);
  const list = project ? project.taskIds.map((i) => tasks[i]).filter(Boolean) : [];
  const done = list.filter((t) => t.status === 'completed').length;
  const running = list.filter((t) => t.status === 'running');
  const pct = Math.round(project?.progress ?? 0);
  const tex = useCanvasTexture(1024, 600, (ctx, w) => {
    ctx.fillStyle = '#f7f8fb';
    ctx.fillRect(0, 0, w, 600);
    ctx.fillStyle = '#1d2433';
    ctx.font = `800 46px ${FONT}`;
    ctx.fillText('PROJECT BOARD', 44, 78);
    ctx.font = `500 28px ${FONT}`;
    ctx.fillStyle = '#5b6478';
    ctx.fillText(fitText(ctx, project ? project.title : 'No project yet', w - 88), 44, 124);
    roundRect(ctx, 44, 156, w - 88, 36, 18);
    ctx.fillStyle = '#e4e7ef';
    ctx.fill();
    roundRect(ctx, 44, 156, Math.max(36, ((w - 88) * pct) / 100), 36, 18);
    ctx.fillStyle = pct >= 100 ? '#16a34a' : '#3b82f6';
    ctx.fill();
    ctx.fillStyle = '#1d2433';
    ctx.font = `700 32px ${FONT}`;
    ctx.fillText(`${pct}%`, w - 140, 236);
    ctx.font = `600 26px ${FONT}`;
    ctx.fillText(`Done ${done}/${list.length}`, 44, 236);
    ctx.font = `500 24px ${MONO}`;
    running.slice(0, 6).forEach((t, i) => {
      ctx.fillStyle = PROFILES[t.assignee].color;
      ctx.beginPath();
      ctx.arc(58, 290 + i * 46, 10, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#2b3345';
      ctx.fillText(fitText(ctx, `${PROFILES[t.assignee].name}: ${t.title}`, w - 280), 80, 298 + i * 46);
      ctx.fillStyle = '#5b6478';
      ctx.fillText(`${Math.round(t.progress)}%`, w - 130, 298 + i * 46);
    });
    ctx.font = `600 24px ${FONT}`;
    ctx.fillStyle = '#9aa1b2';
    if (!running.length) ctx.fillText(project?.status === 'completed' ? 'All tasks completed ✓' : 'Waiting for the next brief…', 44, 300);
  }, [project?.title, pct, done, list.length, running.map((t) => t.id + Math.round(t.progress / 5)).join()]);

  return (
    <group position={[WHITEBOARD.x, 0, WHITEBOARD.z + 0.02]}>
      <group position={[0, 1.65, 0]} scale={[WHITEBOARD.w / 1.5, WHITEBOARD.h / 1.02, 1]}>
        <Prop name="Whiteboard_01" />
      </group>
      <mesh position={[0, 1.65, 0.075]} onClick={click(() => openModal('whiteboard'))} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <planeGeometry args={[WHITEBOARD.w - 0.22, WHITEBOARD.h - 0.2]} />
        <meshBasicMaterial map={tex} toneMapped={false} />
      </mesh>
    </group>
  );
}

function WallSign({ position, light = false, width = 2.9, halo = false }: { position: [number, number, number]; light?: boolean; width?: number; halo?: boolean }) {
  const draw = (ctx: CanvasRenderingContext2D, glow: boolean) => {
    ctx.font = `800 92px ${FONT}`;
    if (glow) { ctx.shadowColor = '#ffb867'; ctx.shadowBlur = 36; }
    ctx.fillStyle = light ? '#f6ead6' : '#1d2433';
    ctx.fillText('AGENT', 30, 130);
    ctx.fillStyle = light ? '#d7a65e' : '#4f6bff';
    ctx.fillText('OFFICE', 30 + ctx.measureText('AGENT ').width, 130);
    ctx.font = `600 26px ${MONO}`;
    ctx.fillStyle = light ? '#e8d3b4' : '#5b6478';
    ctx.fillText('AI TEAM · ALWAYS ON', 34, 180);
  };
  const tex = useCanvasTexture(1024, 200, (ctx) => draw(ctx, false), [light]);
  const glowTex = useCanvasTexture(1024, 200, (ctx) => { if (halo) { draw(ctx, true); draw(ctx, true); } }, [light, halo]);
  return (
    <group position={position}>
      {/* halo hangat di belakang huruf (aditif: tanpa urutan gambar → tidak berkedip) */}
      {halo && (
        <mesh position={[0, 0, -0.012]} scale={1.04}>
          <planeGeometry args={[width, width * 0.195]} />
          <meshBasicMaterial map={glowTex} transparent opacity={0.32} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
        </mesh>
      )}
      <mesh>
        <planeGeometry args={[width, width * 0.195]} />
        {/* potongan alpha, bukan transparan: urutan gambar transparan bisa bertukar saat kamera bergerak → kedip */}
        <meshBasicMaterial map={tex} alphaTest={0.35} toneMapped={false} />
      </mesh>
    </group>
  );
}

// ------------------------------------------------------------------ rooms
/** Garis LED biru (aksen ruang meeting modern), memancar → ikut bloom. */
function BlueLed({ from, to, y, z, alongZ = false, vertical = false, x = 0, color = '#2f6bff' }: { from: number; to: number; y: number; z?: number; x?: number; alongZ?: boolean; vertical?: boolean; color?: string }) {
  const len = to - from, mid = (from + to) / 2;
  const pos: [number, number, number] = vertical ? [x, mid, z ?? 0] : alongZ ? [x, y, mid] : [mid, y, z ?? 0];
  const size: [number, number, number] = vertical ? [0.03, len, 0.03] : alongZ ? [0.03, 0.03, len] : [len, 0.03, 0.03];
  return (
    <mesh position={pos}>
      <boxGeometry args={size} />
      <meshBasicMaterial color={color} toneMapped={false} />
    </mesh>
  );
}

/**
 * Ruang meeting modern (2026-11-29/30): lantai batu gelap poles, dinding hitam, meja walnut gelap berdasar pedestal hitam,
 * lampu linear LED, aksen LED biru di tepi plafon, meja walnut gelap berpendar hangat di bawahnya, kaca depan cermin satu arah. Tanpa barang klasik
 * (jam, karpet, rak, papan berkaki). Smart whiteboard (Excalidraw) di MeetingBoards.
 */
function MeetingRoom() {
  const openModal = useOffice((s) => s.openModal);
  const t = MEETING_TABLE;
  return (
    <group>
      <group onClick={click(() => openModal('meeting'))} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <Prop name="Table_Meeting_Walnut_01" position={[t.x, 0, t.z]} />
      </group>
      {MEETING_SEATS.map((s, i) => <Prop key={i} name="Chair_Conference_01" position={[s.x, 0, s.z]} rot={s.rot} />)}
      <Prop name="Phone_Conference_01" position={[t.x, 0.755, t.z]} />
      <Prop name="Laptop_01" position={[t.x - 3.0, 0.755, t.z - 0.4]} />
      <Prop name="Laptop_02" position={[t.x + 1.5, 0.755, t.z + 0.4]} rot={Math.PI} />
      {[-1.6, 0.6, 2.4].map((dx) => <Prop key={dx} name="Plant_11" position={[t.x + dx, 0.755, t.z + (dx > 0 ? -0.15 : 0.15)]} rot={dx} />)}
      {/* dinding timur sisi meeting dilapis hitam (muka dinding mengikuti warna kantor manajer di baliknya) */}
      <mesh position={[-2.52, 1.5, -10]} rotation-y={-Math.PI / 2}>
        <planeGeometry args={[9.98, 3]} />
        <meshStandardMaterial color="#131418" roughness={0.85} />
      </mesh>
      {/* neon biru seperti referensi: tepi plafon 4 sisi; bingkai panel dinding (garis atas 2,5 m + garis tegak +
          list lantai) di dinding barat, utara & timur; list lantai sepanjang kaca */}
      <BlueLed from={-19.84} to={-2.66} y={2.95} z={-14.83} />
      <BlueLed from={-19.84} to={-2.66} y={2.95} z={-5.2} />
      <BlueLed from={-14.83} to={-5.17} y={2.95} x={-2.68} alongZ />
      <BlueLed from={-14.83} to={-5.17} y={2.95} x={-19.82} alongZ />
      <BlueLed from={-19.84} to={-2.66} y={0.04} z={-14.83} />
      <BlueLed from={-19.84} to={-2.66} y={0.04} z={-5.2} />
      <BlueLed from={-14.83} to={-5.17} y={0.04} x={-2.68} alongZ />
      <BlueLed from={-14.83} to={-5.17} y={0.04} x={-19.82} alongZ />
      <BlueLed from={-14.83} to={-5.17} y={2.5} x={-19.82} alongZ />
      {[-12.5, -7.5].map((z) => <BlueLed key={z} from={0.04} to={2.95} y={0} x={-19.82} z={z} vertical />)}
      <BlueLed from={-17.5} to={-12.5} y={2.5} z={-14.83} />
      {[-17.45, -12.55, -10.05, -5.0].map((x) => <BlueLed key={x} from={0.04} to={2.95} y={0} x={x} z={-14.83} vertical />)}
      {[-12.6, -7.4].map((z) => <BlueLed key={z} from={0.04} to={2.95} y={0} x={-2.68} z={z} vertical />)}
      {/* cahaya hangat di bawah daun meja (seperti referensi), keempat sisi, sedikit menjorok ke dalam */}
      <BlueLed color="#ffd7a3" from={t.x - t.w / 2 + 0.3} to={t.x + t.w / 2 - 0.3} y={0.69} z={t.z - t.d / 2 + 0.22} />
      <BlueLed color="#ffd7a3" from={t.x - t.w / 2 + 0.3} to={t.x + t.w / 2 - 0.3} y={0.69} z={t.z + t.d / 2 - 0.22} />
      <BlueLed color="#ffd7a3" from={t.z - t.d / 2 + 0.25} to={t.z + t.d / 2 - 0.25} y={0.69} x={t.x - t.w / 2 + 0.22} alongZ />
      <BlueLed color="#ffd7a3" from={t.z - t.d / 2 + 0.25} to={t.z + t.d / 2 - 0.25} y={0.69} x={t.x + t.w / 2 - 0.22} alongZ />
    </group>
  );
}

/** Isi kantor manajer tetap dalam koordinat lamanya (x −10..−2,5), digeser utuh +MANAGER_DX ke bekas studio. */
function ManagerOffice() {
  const openModal = useOffice((s) => s.openModal);
  const d = { x: DESKS.manager.x - MANAGER_DX, z: DESKS.manager.z };
  return (
    <group position={[MANAGER_DX, 0, 0]}>
      <Workstation id="manager" x={d.x} z={d.z} rot={DESK_ROT.manager} />
      <Prop name="Rug_05" position={[d.x, 0.005, d.z - 0.5]} />
      <Prop name="Certificate_01" position={[-9.83, 1.7, -12.4]} rot={Math.PI / 2} />
      <Prop name="Certificate_01" position={[-9.83, 1.7, -11.7]} rot={Math.PI / 2} />
      <Prop name="Certificate_01" position={[-4.3, 1.7, -14.82]} />
      <Prop name="Couch_02" position={[-3.6, 0, -7.0]} rot={-Math.PI / 2} />
      <Prop name="CoffeeTable_03" position={[-4.75, 0, -7.0]} />
      <Prop name="Book_Magazine_01" position={[-4.75, 0.53, -7.0]} rot={0.4} />
      <Prop name="CoatRack_01" position={[-9.45, 0, -13.3]} />
      {/* putting green along the east wall, away from the door; it runs 2.7 m toward -z with the hole at the far end */}
      <Prop name="Minigolf_Green_01" position={[-3.05, 0, -10.95]} />
      <Prop name="Minigolf_Flag_01" position={[-3.05, 0.09, -13.35]} />
      <Prop name="Minigolf_Ball_01" position={[-3.0, 0.13, -12.1]} />
      <Prop name="Minigolf_Club_01" position={[-3.35, 0.71, -11.25]} rot={0.4} />
      <Prop name="Sign_Manager_01" position={[-9.35, 2.6, -4.84]} />
      <group onClick={click(() => openModal('manager'))} onPointerOver={pointer(true)} onPointerOut={pointer(false)}>
        <Prop name="Presentation_Chart_01" position={[d.x + 2.2, 0, d.z + 1.0]} rot={-0.6} />
      </group>
    </group>
  );
}

/**
 * Pantry (bekas server + game room, 2026-11-29): dapur lama diputar ke dinding utara (PANTRY_XFORM) di sisi barat,
 * sisi timur tetap santai (sofa, TV, biliar).
 */
function Pantry() {
  return (
    <group>
      <group position={PANTRY_XFORM.pos} rotation-y={PANTRY_XFORM.rot}><Kitchen /></group>
      <Prop name="Couch_06" position={[17.6, 0, -14.2]} />
      <Prop name="Lobby_Rug_01" position={[17.1, 0.005, -12.9]} scale={[0.85, 1, 0.75]} />
      {/* di atas karpet lobi (dulu sebidang → kedip) */}
      <Prop name="Rug_04" position={[15.6, 0.014, -13.0]} rot={Math.PI / 2} palette="02" />
      <Prop name="Billiard_Table_01" position={[BILLIARD.x, 0, BILLIARD.z]} />
      <Prop name="Billiard_Lamp_01" position={[BILLIARD.x, WALL_H, BILLIARD.z]} />
      <Prop name="Billiard_CueRack_01" position={[19.845, 0, -7.8]} rot={-Math.PI / 2} />
      <Prop name="Sign_Kitchen_01" position={[8.75, 2.6, -4.84]} />
    </group>
  );
}

/** Small things on the consoles: [prop, x, z, rotY]; each desk takes its own few. */
const SOC_CLUTTER: [string, number, number, number][][] = [
  [['EnergyDrink_01', -0.85, 0.25, 0], ['NotePad_02', -0.55, 0.3, 0.3], ['Pen_03', -0.42, 0.3, 1.2]],
  [['Cup_Coffee_Disposable_Closed_01', -0.8, 0.22, 0], ['Phone_Desk_01', 0.88, -0.12, -0.3], ['Flash_Drive_01', -0.5, 0.32, 0.8]],
  [['Donut_Box_01', -0.7, 0.1, 0.25], ['Can_Soda_01', 0.9, 0.3, 0]],
  [['Cup_Boss_01', -0.82, 0.25, 0], ['Clipboard_01', -0.5, 0.18, 0.2]],
  [['Laptop_Folding_01', -0.62, 0.08, 0.35], ['Book_Phone_01', 0.85, 0.28, -0.2]],
  [['EnergyDrink_01', 0.88, 0.3, 0], ['EnergyDrink_01', 0.8, 0.12, 0.6], ['HDD_USB_02', -0.6, 0.3, 0.4]],
];

/** An analyst console: a cubicle desk with no partitions, a bank of monitors on the shared SIEM screen, a headset. */
function SocConsole({ x, z, i }: { x: number; z: number; i: number }) {
  const front = i < 3, free = i === 4;
  return (
    <group position={[x, 0, z]}>
      <Prop name="Desk_04" scale={[0.93, 1, 1]} palette="04" />
      {front
        ? <Prop name="Computer_Monitor_Triple_01" position={[0, 0.75, -0.27]} screen="Live_Soc" />
        : <Prop name="Computer_Monitor_Double_01" position={[0.1, 0.75, -0.22]} screen="Live_Soc" />}
      <Prop name="Computer_Keyboard_02" position={[0, 0.75, 0.2]} />
      <Prop name="Computer_Mousepad_02" position={[0.5, 0.75, 0.2]} />
      <Prop name="Computer_Mouse_03" position={[0.5, 0.76, 0.2]} />
      {!free && <Prop name={i % 2 ? 'Headset_02' : 'Headset_01'} position={[0.78, 0.75, -0.05]} rot={-0.4} />}
      <Prop name={i % 2 ? 'Computer_Tower_Modern_01' : 'Computer_Tower_02'} position={[0.72, 0, -0.12]} />
      {SOC_CLUTTER[i].map(([name, cx, cz, r], k) => <Prop key={k} name={name} position={[cx, 0.75, cz]} rot={r} />)}
      <Prop name={front ? 'Chair_10' : 'Chair_05'} position={free ? [0.25, 0, 0.95] : [0, 0, 0.82]} rot={free ? Math.PI - 0.35 : Math.PI} />
    </group>
  );
}

function SecurityRoom() {
  return (
    <group>
      {SOC_DESKS.map((d, i) => <SocConsole key={i} x={d.x} z={d.z} i={i} />)}
      {VIDEO_WALL.map((s, i) => <Prop key={i} name="TV_Wall_01" position={[s.x, s.y, TV_Z]} scale={s.s} />)}
      {BEACONS.map(([x, y, z], i) => <Prop key={i} name="Fire_Detector_01" position={[x, y, z]} />)}
      <SecurityLive />
      <Prop name="Rug_04" position={[25, 0.005, -12.9]} rot={Math.PI / 2} palette="04" scale={[0.9, 1, 1.5]} />
      <Prop name="Security_Camera_01" position={[20.3, 2.75, -14.6]} rot={Math.PI / 4} />
      <Prop name="Card_Scanner_02" position={[22.43, 1.2, -4.83]} />
      <Prop name="Keypad_01" position={[22.43, 1.2, -5.0]} rot={Math.PI} />
      <Prop name="Clock_02" position={[20.17, 2.45, -11.4]} rot={Math.PI / 2} />
      <Prop name="Wall_Electronics_01" position={[29.84, 0.3, -11.6]} rot={-Math.PI / 2} />
    </group>
  );
}

function Corridor() {
  return (
    <group>
      <Prop name="Employee_Wall_01" position={[3.75, 2.0, -5.2]} rot={Math.PI} />
      <Prop name="Poster_01" position={[-1.9, 2.1, -5.2]} rot={Math.PI} />
      <Prop name="Poster_04" position={[11.25, 2.0, -5.2]} rot={Math.PI} />
      <Prop name="Sign_Exit_01" position={[-18.75, 2.6, -2.66]} rot={Math.PI} />
      <Prop name="Janitor_Cart_01" position={[6.4, 0, -4.4]} rot={0.15} />
      <Prop name="Sign_Wetfloor_01" position={[4.6, 0, -3.6]} rot={0.6} />
      <Prop name="Mop_01" position={[7.6, 0, -4.4]} rot={-0.4} />
      <Prop name="Security_Camera_01" position={[0, 2.8, -4.95]} rot={Math.PI} />
      {[-15, -4, 8, 16, 25].map((x) => <Prop key={x} name="Rug_02" position={[x, 0.005, -3.75]} rot={Math.PI / 2} />)}
      {/* the east end, past Cyber Security: the elevator moved here when the wing was built */}
      <Prop name="Security_Camera_01" position={[29.8, 2.8, -2.7]} rot={-2.4} />
    </group>
  );
}

function Kitchen() {
  const k = KITCHEN_ISLAND;
  return (
    <group>
      {['Kitchen_Counter_01', 'Kitchen_CounterSink_01', 'Kitchen_Counter_01', 'Kitchen_Counter_01'].map((n, i) => (
        <Prop key={i} name={n} position={[FLOOR.minX + 0.05, 0, -1.0 + i]} rot={Math.PI / 2} />
      ))}
      <Prop name="Microwave_01" position={[-19.45, 0.95, -0.5]} rot={Math.PI / 2} />
      <Prop name="Kettle_01" position={[-19.45, 0.95, 0.9]} rot={Math.PI / 2} />
      <Prop name="CoffeeMachine_01" position={[-19.5, 0.95, 2.5]} rot={Math.PI / 2} scale={0.75} />
      <Prop name="Fridge_01" position={[-19.4, 0, 3.9]} rot={Math.PI / 2} />
      <Prop name="B:FeatureWall_Wood_01" position={[FLOOR.minX + 0.155, 0, 2.5]} rot={Math.PI / 2} />
      {[0, 1].map((z) => <Prop key={z} name="Kitchen_Cabinet_01" position={[-19.76, 1.55, z]} rot={Math.PI / 2} />)}
      <Prop name="Plant_09" position={[-19.45, 0.95, 1.7]} />
      <Prop name="Cup_03" position={[-19.4, 0.95, 0.4]} />
      <Prop name="Plant_Flowers_01" position={[k.x - 0.75, 0.95, k.z - 0.35]} />
      {/* island: two counters facing +z, two facing -z */}
      <Prop name="Kitchen_Counter_01" position={[k.x, 0, k.z]} />
      <Prop name="Kitchen_Counter_01" position={[k.x + 1, 0, k.z]} />
      <Prop name="Kitchen_Counter_01" position={[k.x - 1, 0, k.z]} rot={Math.PI} />
      <Prop name="Kitchen_Counter_01" position={[k.x, 0, k.z]} rot={Math.PI} />
      <Prop name="FruitBowl_01" position={[k.x - 0.4, 0.95, k.z + 0.3]} />
      <Prop name="Donut_Box_01" position={[k.x + 0.5, 0.95, k.z - 0.3]} rot={0.4} />
      <Prop name="Toaster_01" position={[k.x + 0.6, 0.95, k.z + 0.5]} />
      <Prop name="Cup_01" position={[k.x - 0.2, 0.95, k.z - 0.4]} />
      {[[-0.5, 1.45, Math.PI], [0.5, 1.45, Math.PI], [-0.5, -1.45, 0], [0.5, -1.45, 0]].map(([dx, dz, r], i) => (
        <Prop key={i} name="Chair_11" position={[k.x + dx, 0, k.z + dz]} rot={r} />
      ))}
      <Prop name="VendingMachine_01" position={[-11.0, 0, -1.8]} />
      <Prop name="WaterCooler_01" position={[-12.6, 0, -1.9]} />
      <Prop name="Bin_02" position={[-17.8, 0, -2.1]} />
    </group>
  );
}

/** Garis LED hangat (dinding logo lobi). */
function LedStrip({ from, to, y, z }: { from: number; to: number; y: number; z: number }) {
  return (
    <mesh position={[(from + to) / 2, y, z]}>
      <boxGeometry args={[to - from, 0.016, 0.016]} />
      <meshBasicMaterial color="#ffd9a6" toneMapped={false} />
    </mesh>
  );
}

/**
 * Lobi (2026-11-28): rapi & berkesan mewah — konter stadion bilah kayu + puncak batu + LED (Blender) di sumbu pintu
 * masuk, dinding logo bilah kayu dengan logo kuningan bercahaya, ruang tunggu (sofa, kursi kulit, meja batu) di sisi
 * barat. Barang kecil di konter dihapus; dekorasi lantai (kursi, meja, tanaman) ada di FLOOR_DECOR.
 */
function Reception() {
  const r = RECEPTION;
  return (
    <group>
      <Prop name="Reception_Desk_01" position={[r.x, 0, r.z]} />
      <Prop name="Chair_05" position={[RECEPTIONIST.x, 0, RECEPTIONIST.z]} />
      <Prop name="Computer_Monitor_01" position={[RECEPTIONIST.x, 0.75, r.z - 0.14]} rot={Math.PI} />
      <Prop name="Computer_Keyboard_02" position={[RECEPTIONIST.x, 0.75, r.z - 0.36]} rot={Math.PI} />
      <Prop name="Computer_Mouse_02" position={[RECEPTIONIST.x - 0.33, 0.75, r.z - 0.36]} rot={Math.PI} />
      <Prop name="Flowers_01" position={[r.x - 1.25, 1.09, r.z - 0.28]} />
      {/* ujung barat 1 cm di dalam dinding luar: tidak ada muka sebidang dengan sisi luar gedung (kedip) */}
      <Prop name="B:FeatureWall_Wood_01" position={[-19.99, 0, 5.155]} />
      <Prop name="B:FeatureWall_Wood_01" position={[-17.5, 0, 5.155]} />
      <Prop name="B:FeatureWall_Wood_01" position={[-15, 0, 5.155]} />
      <LedStrip from={-19.85} to={-12.5} y={0.012} z={5.262} />
      <LedStrip from={-19.85} to={-12.5} y={2.965} z={5.262} />
      <WallSign position={[-15, 2.3, 5.275]} light halo width={3.3} />
      <WallSign position={[-15, 3.23, 17.83]} light width={2.6} />
      <Prop name="Lobby_Rug_01" position={[-18.05, 0.005, LOBBY_SOFA.z]} rot={Math.PI / 2} />
      <Prop name="Lobby_Sofa_01" position={[LOBBY_SOFA.x, 0, LOBBY_SOFA.z]} rot={Math.PI / 2} />
      <Prop name="Lobby_Mat_01" position={[-15, 0.005, 14.15]} />
      <Prop name="Sign_Exit_01" position={[-15, 2.75, 14.8]} rot={Math.PI} />
    </group>
  );
}

function Lounge() {
  // tanpa permainan (biliar, foosball, beanbag, arcade, konsol) — disetujui pemilik 2026-11-28: ruang lebih lapang
  return (
    <group>
      <Prop name="Rug_01" position={[SOFA.x, 0.005, LOUNGE_TABLE.z - 0.3]} rot={Math.PI / 2} />
      <Prop name="Couch_03" position={[SOFA.x, 0, SOFA.z]} rot={Math.PI} />
      <Prop name="CoffeeTable_02" position={[LOUNGE_TABLE.x, 0, LOUNGE_TABLE.z]} />
      <Prop name="Book_Magazine_02" position={[LOUNGE_TABLE.x - 0.2, 0.51, LOUNGE_TABLE.z]} rot={0.5} />
      <Prop name="Fishtank_01" position={[-9.3, 0, 3.6]} rot={Math.PI / 2} />
      <Prop name="Sign_Director_01" position={[-6.25, 2.6, -2.36]} />
      {/* second seating corner by the fish tank */}
      <Prop name="Rug_02" position={[-8.0, 0.005, 10.4]} palette="02" />
      {/* sofa sudut tidak saling tumpuk (dulu dudukannya sebidang di sudut → berkedip) */}
      <Prop name="Couch_05" position={[-9.3, 0, 9.55]} rot={Math.PI / 2} />
      <Prop name="Couch_06" position={[-8.1, 0, 8.1]} />
      <Prop name="CoffeeTable_03" position={[-8.1, 0, 9.4]} />
      <Prop name="Cup_Red_01" position={[-8.0, 0.53, 9.3]} />
      <Prop name="Plant_14" position={[-9.2, 0, 6.6]} />
      <Prop name="Plant_06" position={[1.4, 0, 5.4]} />
      {/* meja komunal untuk kerja santai mengisi tengah lounge (2026-11-29) */}
      <Prop name="Table_Communal_01" position={[COMMUNAL.x, 0, COMMUNAL.z]} />
      {[-0.9, 0, 0.9].flatMap((dx) => [
        <Prop key={`n${dx}`} name="Chair_07" position={[COMMUNAL.x + dx, 0, COMMUNAL.z - 0.78]} rot={dx * 0.05} />,
        <Prop key={`s${dx}`} name="Chair_07" position={[COMMUNAL.x + dx, 0, COMMUNAL.z + 0.78]} rot={Math.PI - dx * 0.05} />,
      ])}
      <Prop name="Light_01" position={[COMMUNAL.x - 0.8, WALL_H, COMMUNAL.z]} />
      <Prop name="Light_01" position={[COMMUNAL.x + 0.8, WALL_H, COMMUNAL.z]} />
      <Prop name="Laptop_01" position={[COMMUNAL.x - 0.9, 0.755, COMMUNAL.z - 0.2]} rot={Math.PI} />
      <Prop name="Cup_Coffee_Disposable_Closed_01" position={[COMMUNAL.x - 0.5, 0.755, COMMUNAL.z - 0.25]} />
      <Prop name="NotePad_01" position={[COMMUNAL.x + 0.85, 0.755, COMMUNAL.z + 0.2]} rot={2.9} />
    </group>
  );
}

function Workspace() {
  return (
    <group>
      {AGENT_IDS.filter((id) => id !== 'manager').map((id) => <Workstation key={id} id={id} x={DESKS[id].x} z={DESKS[id].z} />)}
      {STAFF_DESKS.map((d, i) => <StaffDesk key={i} x={d.x} z={d.z} seed={i + 2} empty={i % 4 === 3} />)}
      <Whiteboard />
      <WallSign position={[WHITEBOARD.x, 2.84, WHITEBOARD.z + 0.08]} />
      {/* rapi & lega (2026-11-29): lemari putih + rak suplai di dinding timur, kardus & tas di lantai, dan deret stasiun di
          belakang (kopi, meja treadmill, cetak, fotokopi, penghancur kertas, sekat) dihapus — lorong belakang dulu sempit */}
      <Prop name="WaterCooler_01" position={[19.5, 0, 8.4]} rot={-Math.PI / 2} />
      <Prop name="Sign_Sales_01" position={[8.75, 2.55, -2.36]} />
    </group>
  );
}

// ------------------------------------------------------------------ cozy details
/** Posters, boards and frames on the walls: [model, x, y, z, rotY]. Wall faces are 0.15 m off the wall line. */
const WALL_DECOR: [string, number, number, number, number][] = [
  // corridor, north side
  ['Poster_03', -1.9, 1.9, -4.97, 0], ['WallDressing_01', 3.75, 1.0, -4.97, 0], ['Poster_04', 8.75, 1.95, -4.97, 0],
  ['Poster_02', 11.25, 1.9, -4.97, 0], ['WallDressing_03', 18.75, 1.0, -4.97, 0],
  // corridor, south side
  ['Poster_02', -18.75, 1.7, -2.53, Math.PI], ['WallDressing_02', -11.25, 1.0, -2.53, Math.PI], ['Poster_Stocks_01', 3.75, 1.9, -2.53, Math.PI],
  ['Poster_03', 8.75, 1.9, -2.53, Math.PI], ['WallDressing_01', 12.5, 1.0, -2.53, Math.PI], ['Poster_04', 16.25, 1.95, -2.53, Math.PI],
  // workspace side of the corridor wall, and its east wall
  ['WallDressing_01', 3.75, 1.0, -2.34, 0], ['Poster_02', 8.75, 1.75, -2.34, 0], ['WallDressing_04', 16.25, 1.0, -2.34, 0],
  ['Poster_Stocks_01', 19.84, 2.0, 11.25, -Math.PI / 2],
  // kitchen
  ['WallDressing_04', -16.25, 1.0, 4.98, Math.PI], ['Poster_04', -13.75, 1.95, 4.98, Math.PI],
  // manager office: a picture over the couch (east wall, x = 5)
  ['WallDressing_04', 4.98, 1.15, -9.0, -Math.PI / 2],
  // the corridor's east end
  ['Poster_01', 21.25, 1.9, -2.66, Math.PI], ['WallDressing_02', 28.75, 1.0, -2.66, Math.PI],
];

function Decor() {
  // CC0 kit: area tabrak dekorasi = model yang tampil (sekali, sebelum pemain bergerak).
  if (!asset.premium) fitDecorToKit();
  return (
    <group>
      {FLOOR_DECOR.map(([name, x, z, r], i) => name.startsWith('Shelf_')
        ? <Bookcase key={i} name={name} position={[x, 0, z]} rot={r} seed={i + 3} />
        : <Prop key={i} name={name} position={[x, 0, z]} rot={r} />)}
      {WALL_DECOR.map(([name, x, y, z, r], i) => <Prop key={i} name={name} position={[x, y, z]} rot={r} />)}
    </group>
  );
}

export function Office() {
  return (
    <Suspense fallback={null}>
      <StaticBatch>
        <Outside />
        <Floors />
        <Walls />
        <MeetingRoom />
        <ManagerOffice />
        <Pantry />
        <SecurityRoom />
        <Corridor />
        <Reception />
        <Lounge />
        <Workspace />
        <Decor />
        <Fitout />
        {PLANTS.map(([x, z, model], i) => <Prop key={i} name={model} position={[x, 0, z]} rot={i * 1.3} />)}
      </StaticBatch>
    </Suspense>
  );
}

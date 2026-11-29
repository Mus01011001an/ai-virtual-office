// "Panggil AI" ke ruang meeting (seperti tombol Kumpulkan di office lama): agen yang dipanggil berjalan ke ruang
// meeting dan duduk di kursi kosong terdekat dari pemain; bila kursi habis, berdiri di sisi meja menghadap pemain.
// Hanya tampilan di kantor ini (agen tetap bekerja di backend); Bubarkan = kembali ke tempat semula.
import { create } from 'zustand';
import { AGENT_IDS, type AgentId } from '../core/types';
import { MEETING_SEATS, MEETING_STAND, type Spot } from '../world/layout';
import { player } from '../world/runtime';
import { useOffice } from './useOffice';

export interface SummonSpot { spot: Spot; seated: boolean }

interface SummonState {
  /** Agen yang dipanggil → tempatnya di ruang meeting (tetap selama dipanggil, tidak berpindah-pindah). */
  spots: Partial<Record<AgentId, SummonSpot>>;
  summon(ids: AgentId[]): void;
  dismiss(ids?: AgentId[]): void;
}

const same = (a: Spot, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z) < 0.3;

/** Kursi yang sudah terpakai: agen yang dijadwalkan rapat oleh sumber data, agen yang dipanggil, dan pemain. */
function taken(spots: SummonState['spots']): Spot[] {
  const agents = useOffice.getState().agents;
  const out: Spot[] = [];
  for (const id of AGENT_IDS) {
    const a = agents[id];
    if (a.place === 'meeting' && !spots[id]) out.push(MEETING_SEATS[a.seat ?? 0]);
  }
  for (const s of Object.values(spots)) if (s) out.push(s.spot);
  if (player.seat) out.push(player.seat);
  return out;
}

export const useSummon = create<SummonState>((set, get) => ({
  spots: {},
  summon(ids) {
    const spots = { ...get().spots };
    for (const id of ids) {
      if (spots[id]) continue;
      const used = taken(spots);
      const free = MEETING_SEATS.filter((s) => !used.some((u) => same(s, u)));
      // kursi kosong terdekat dari pemain; kalau tidak ada, berdiri menghadap pemain
      const near = (s: Spot) => Math.hypot(s.x - player.x, s.z - player.z);
      const seat = free.sort((a, b) => near(a) - near(b))[0];
      if (seat) { spots[id] = { spot: seat, seated: true }; continue; }
      const stand = MEETING_STAND.filter((s) => !used.some((u) => same(s, u))).sort((a, b) => near(a) - near(b))[0] ?? MEETING_STAND[0];
      spots[id] = { spot: { ...stand, rot: Math.atan2(player.x - stand.x, player.z - stand.z) }, seated: false };
    }
    set({ spots });
  },
  dismiss(ids) {
    const spots = { ...get().spots };
    for (const id of ids ?? (Object.keys(spots) as AgentId[])) delete spots[id];
    set({ spots });
  },
}));

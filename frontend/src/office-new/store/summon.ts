// "Panggil AI" ke ruang meeting (seperti tombol Kumpulkan di office lama): agen yang dipanggil berjalan ke ruang
// meeting dan duduk di kursi kosong terdekat dari pemain; bila kursi habis, berdiri di sisi meja menghadap pemain.
// Kursi pemain tidak pernah ditempati agen: saat pemain duduk, agen yang menuju kursi itu dipindah ke kursi lain
// (juga agen yang dijadwalkan rapat oleh sumber data). Hanya tampilan; Bubarkan = kembali ke tempat semula.
import { create } from 'zustand';
import { AGENT_IDS, type AgentId } from '../core/types';
import { MEETING_SEATS, MEETING_STAND, type Spot } from '../world/layout';
import { player } from '../world/runtime';
import { useOffice } from './useOffice';

export interface SummonSpot { spot: Spot; seated: boolean }

interface SummonState {
  /** Agen yang dipanggil → tempatnya di ruang meeting (tetap selama dipanggil, tidak berpindah-pindah). */
  spots: Partial<Record<AgentId, SummonSpot>>;
  /** Kursi yang sedang diduduki pemain (null = berdiri). */
  playerSeat: Spot | null;
  summon(ids: AgentId[]): void;
  dismiss(ids?: AgentId[]): void;
  setPlayerSeat(seat: Spot | null): void;
}

export const sameSpot = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z) < 0.3;

/** Kursi terpakai: agen yang dijadwalkan rapat, agen yang dipanggil, dan pemain (kecuali `except`). */
function taken(spots: SummonState['spots'], seat: Spot | null, except?: AgentId): Spot[] {
  const agents = useOffice.getState().agents;
  const out: Spot[] = [];
  for (const id of AGENT_IDS) {
    if (id === except) continue;
    const a = agents[id];
    if (a.place === 'meeting' && !spots[id]) out.push(MEETING_SEATS[a.seat ?? 0]);
  }
  for (const [id, s] of Object.entries(spots)) if (s && id !== except) out.push(s.spot);
  if (seat) out.push(seat);
  return out;
}

/** Tempat bebas terdekat dari pemain: kursi dulu, kalau habis berdiri menghadap pemain. */
function freeSpot(used: Spot[]): SummonSpot {
  const near = (s: Spot) => Math.hypot(s.x - player.x, s.z - player.z);
  const seat = MEETING_SEATS.filter((s) => !used.some((u) => sameSpot(s, u))).sort((a, b) => near(a) - near(b))[0];
  if (seat) return { spot: seat, seated: true };
  const stand = MEETING_STAND.filter((s) => !used.some((u) => sameSpot(s, u))).sort((a, b) => near(a) - near(b))[0] ?? MEETING_STAND[0];
  return { spot: { ...stand, rot: Math.atan2(player.x - stand.x, player.z - stand.z) }, seated: false };
}

export const useSummon = create<SummonState>((set, get) => ({
  spots: {},
  playerSeat: null,
  summon(ids) {
    const spots = { ...get().spots };
    for (const id of ids) {
      if (spots[id]) continue;
      spots[id] = freeSpot(taken(spots, get().playerSeat));
    }
    set({ spots });
  },
  dismiss(ids) {
    const spots = { ...get().spots };
    for (const id of ids ?? (Object.keys(spots) as AgentId[])) delete spots[id];
    set({ spots });
  },
  setPlayerSeat(seat) {
    const spots = { ...get().spots };
    if (seat) {
      // agen yang dipanggil ke kursi ini pindah ke kursi bebas lain
      for (const id of Object.keys(spots) as AgentId[]) {
        if (spots[id] && sameSpot(spots[id]!.spot, seat)) spots[id] = freeSpot(taken(spots, seat, id));
      }
    }
    set({ playerSeat: seat, spots });
  },
}));

/** Kursi rapat untuk agen yang dijadwalkan sumber data (place 'meeting'): kursinya sendiri, kecuali sedang diduduki
 *  pemain → kursi bebas lain (atau berdiri). */
export function meetingSpotFor(id: AgentId, seatIdx: number): SummonSpot {
  const own = MEETING_SEATS[seatIdx];
  const st = useSummon.getState();
  if (!st.playerSeat || !sameSpot(own, st.playerSeat)) return { spot: own, seated: true };
  return freeSpot(taken(st.spots, st.playerSeat, id));
}

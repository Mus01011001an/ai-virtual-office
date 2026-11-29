// Smart whiteboard ruang meeting (Excalidraw).
// Live (login + sumber backend): disimpan permanen per office di backend (GET/PUT /office/meeting-board/whiteboard,
// SSE `meeting-board.updated`). Demo / tanpa login: localStorage di perangkat ini.
import { create } from 'zustand';
import { getToken, one } from '../core/avo/api';
import { useOffice } from './useOffice';

export interface WhiteboardData {
  /** Elemen Excalidraw (disimpan apa adanya). */
  elements: unknown[];
  /** Latar kanvas Excalidraw. */
  background?: string;
  /** Gambar pratinjau (data URL WebP) untuk papan 3D. */
  preview?: string;
}
interface Row { key: string; data: WhiteboardData; updatedAt: string | null }

const LS = 'avo-office-new-meeting-whiteboard';
const live = () => !!getToken() && useOffice.getState().source !== 'demo';
const EMPTY: WhiteboardData = { elements: [] };

interface BoardState {
  whiteboard: WhiteboardData;
  loaded: boolean;
  saving: boolean;
  error: string | null;
  load(): Promise<void>;
  save(data: WhiteboardData): Promise<boolean>;
  /** Event SSE dari backend (anggota lain menyimpan). */
  apply(row: { key: string; data: unknown }): void;
}

export const useMeetingBoard = create<BoardState>((set) => ({
  whiteboard: EMPTY,
  loaded: false,
  saving: false,
  error: null,
  async load() {
    if (!live()) {
      let wb = EMPTY;
      try { const v = localStorage.getItem(LS); if (v) wb = JSON.parse(v) as WhiteboardData; } catch { /* mode privat */ }
      set({ whiteboard: wb, loaded: true });
      return;
    }
    try {
      const row = await one<Row>('GET', '/office/meeting-board/whiteboard');
      set({ whiteboard: { ...EMPTY, ...(row?.data ?? {}) }, loaded: true, error: null });
    } catch {
      set({ loaded: true, error: 'Could not load the whiteboard.' });
    }
  },
  async save(data) {
    set({ saving: true, error: null, whiteboard: data });
    try {
      if (live()) await one('PUT', '/office/meeting-board/whiteboard', { data });
      else localStorage.setItem(LS, JSON.stringify(data));
      set({ saving: false });
      return true;
    } catch {
      set({ saving: false, error: 'Could not save. Try again.' });
      return false;
    }
  },
  apply(row) {
    if (row.key === 'whiteboard') set({ whiteboard: { ...EMPTY, ...(row.data as WhiteboardData) } });
  },
}));

/** Editor whiteboard terbuka: semua pintasan global (H, V, E, WASD, Esc, dock) diam agar tombol milik editor. */
export const boardEditing = () => useOffice.getState().modal === 'meetingBoard';

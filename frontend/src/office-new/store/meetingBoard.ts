// Papan ruang meeting: whiteboard (Excalidraw) + catatan/agenda di TV.
// Live (login + sumber backend): disimpan permanen per office di backend (GET/PUT /office/meeting-board/:key, SSE
// `meeting-board.updated`). Demo / tanpa login: localStorage di perangkat ini.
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
export interface NotesData { text: string }
type Key = 'whiteboard' | 'notes';
interface Row<T> { key: Key; data: T; updatedAt: string | null }

const LS = (k: Key) => `avo-office-new-meeting-${k}`;
const live = () => !!getToken() && useOffice.getState().source !== 'demo';

interface BoardState {
  whiteboard: WhiteboardData;
  notes: NotesData;
  loaded: boolean;
  saving: boolean;
  error: string | null;
  load(): Promise<void>;
  save(key: 'whiteboard', data: WhiteboardData): Promise<boolean>;
  save(key: 'notes', data: NotesData): Promise<boolean>;
  /** Event SSE dari backend (anggota lain menyimpan). */
  apply(row: { key: string; data: unknown }): void;
}

const EMPTY_WB: WhiteboardData = { elements: [] };
const EMPTY_NOTES: NotesData = { text: '' };

function readLocal<T>(k: Key, fallback: T): T {
  try { const v = localStorage.getItem(LS(k)); return v ? (JSON.parse(v) as T) : fallback; } catch { return fallback; }
}

export const useMeetingBoard = create<BoardState>((set) => ({
  whiteboard: EMPTY_WB,
  notes: EMPTY_NOTES,
  loaded: false,
  saving: false,
  error: null,
  async load() {
    if (!live()) {
      set({ whiteboard: readLocal('whiteboard', EMPTY_WB), notes: readLocal('notes', EMPTY_NOTES), loaded: true });
      return;
    }
    try {
      const [wb, notes] = await Promise.all([
        one<Row<WhiteboardData>>('GET', '/office/meeting-board/whiteboard'),
        one<Row<NotesData>>('GET', '/office/meeting-board/notes'),
      ]);
      set({
        whiteboard: { ...EMPTY_WB, ...(wb?.data ?? {}) },
        notes: { ...EMPTY_NOTES, ...(notes?.data ?? {}) },
        loaded: true, error: null,
      });
    } catch {
      set({ loaded: true, error: 'Could not load the meeting board.' });
    }
  },
  async save(key: Key, data: WhiteboardData | NotesData) {
    set({ saving: true, error: null, ...(key === 'whiteboard' ? { whiteboard: data as WhiteboardData } : { notes: data as NotesData }) });
    try {
      if (live()) await one('PUT', `/office/meeting-board/${key}`, { data });
      else localStorage.setItem(LS(key), JSON.stringify(data));
      set({ saving: false });
      return true;
    } catch {
      set({ saving: false, error: 'Could not save. Try again.' });
      return false;
    }
  },
  apply(row) {
    if (row.key === 'whiteboard') set({ whiteboard: { ...EMPTY_WB, ...(row.data as WhiteboardData) } });
    if (row.key === 'notes') set({ notes: { ...EMPTY_NOTES, ...(row.data as NotesData) } });
  },
}));

/** Editor papan/catatan terbuka: semua pintasan global (H, V, E, WASD, Esc, dock) diam agar tombol milik editor. */
export const boardEditing = () => { const m = useOffice.getState().modal; return m === 'meetingBoard' || m === 'meetingNotes'; };

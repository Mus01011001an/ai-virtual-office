// Diskusi grup di ruang meeting: satu pesan untuk semua agen yang hadir (dipanggil). Agen menjawab bergiliran lewat
// adapter.ask (demo: simulasi; live: AI agen sungguhan). Menyebut nama agen ("Leo, …") = hanya dia yang menjawab.
// Pesan masuk kanal tim dengan `inMeeting` (ikut terlihat di Comms / modal Meeting).
import { create } from 'zustand';
import { uid, type AgentId, type Message } from '../core/types';
import { PROFILES } from '../core/agents';
import { detectLang } from '../core/simulation/dialogue';
import { useOffice } from './useOffice';

interface MeetingChatState {
  /** Agen yang sedang menyusun jawaban. */
  pending: AgentId | null;
  /** Pesan diskusi sejak waktu ini yang ditampilkan (mulai rapat = panggilan pertama). */
  since: number;
  start(): void;
  send(present: AgentId[], text: string): Promise<void>;
}

const push = (m: Message) => useOffice.setState((st) => ({ messages: [...st.messages, m].slice(-400) }));

export const useMeetingChat = create<MeetingChatState>((set, get) => ({
  pending: null,
  since: Date.now(),
  start() { set({ since: Date.now() }); },
  async send(present, text) {
    const q = text.trim();
    if (!q || get().pending || !present.length) return;
    const lang = detectLang(q, useOffice.getState().lang);
    push({ id: uid('msg'), ts: Date.now(), from: 'user', to: 'all', text: q, channel: 'team', inMeeting: true });
    const named = present.filter((id) => new RegExp(`\\b${PROFILES[id].name}\\b`, 'i').test(q));
    const who = named.length ? named : present;
    for (const id of who) {
      set({ pending: id });
      try {
        const answer = await useOffice.getState().adapter.ask(id, q, lang);
        push({ id: uid('msg'), ts: Date.now(), from: id, to: 'user', text: answer, channel: 'team', inMeeting: true });
        const d = useOffice.getState().dispatch;
        d({ type: 'agent.patch', id, patch: { speaking: true } });
        setTimeout(() => d({ type: 'agent.patch', id, patch: { speaking: false } }), 1800);
      } catch {
        push({ id: uid('msg'), ts: Date.now(), from: 'system', text: `${PROFILES[id].name} could not answer right now.`, channel: 'team', inMeeting: true });
      }
    }
    set({ pending: null });
  },
}));

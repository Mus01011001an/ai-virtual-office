// Panel "Panggil AI" — hanya muncul saat pemain (kamu) berada di ruang meeting dalam mode Walk-in.
// Panggil semua / pilih per agen; Bubarkan. G = panggil semua ↔ bubarkan (praktis saat kursor terkunci).
import { useEffect, useState } from 'react';
import { useOffice } from '../../store/useOffice';
import { useSummon } from '../../store/summon';
import { boardEditing } from '../../store/meetingBoard';
import { AGENT_IDS, type AgentId } from '../../core/types';
import { PROFILES } from '../../core/agents';
import { roomAt } from '../../world/layout';
import { player } from '../../world/runtime';
import { AgentBadge } from '../common';
import { MeetingChat } from './MeetingChat';
import { useMeetingChat } from '../../store/meetingChat';

/** Pemain sedang di ruang meeting? (dicek 3× per detik, cukup untuk panel) */
function useInMeeting() {
  const [inside, setInside] = useState(false);
  useEffect(() => {
    const t = setInterval(() => setInside(roomAt(player.x, player.z)?.id === 'meeting'), 300);
    return () => clearInterval(t);
  }, []);
  return inside;
}

export function SummonPanel() {
  const inside = useInMeeting();
  const spots = useSummon((s) => s.spots);
  const summon = useSummon((s) => s.summon);
  const dismiss = useSummon((s) => s.dismiss);
  const agents = useOffice((s) => s.agents);
  const blocked = useOffice((s) => !!(s.modal || s.menuOpen));
  const present = AGENT_IDS.filter((id) => !agents[id].vacant);
  const called = present.filter((id) => spots[id]);
  const all = called.length > 0 && called.length === present.length;

  useEffect(() => {
    if (!inside) return;
    const on = (e: KeyboardEvent) => {
      const el = document.activeElement as HTMLElement | null;
      if (boardEditing() || e.metaKey || e.ctrlKey || (el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable))) return;
      if (e.key.toLowerCase() !== 'g') return;
      const s = useSummon.getState();
      if (Object.keys(s.spots).length) s.dismiss(); else { useMeetingChat.getState().start(); s.summon(present); }
    };
    window.addEventListener('keydown', on);
    return () => window.removeEventListener('keydown', on);
  }, [inside, present.join()]);

  if (!inside || blocked) return null;
  const call = (ids: AgentId[]) => { if (!called.length) useMeetingChat.getState().start(); summon(ids); };
  const toggle = (id: AgentId) => (spots[id] ? dismiss([id]) : call([id]));
  return (
    <>
    <MeetingChat />
    <div className="pointer-events-auto fixed right-3 top-16 z-20 w-60 rounded-2xl border border-line bg-slate-950/80 p-2.5 shadow-xl backdrop-blur">
      <div className="mb-2 flex items-center justify-between px-0.5">
        <span className="text-[12.5px] font-semibold text-ink">Meeting</span>
        <span className="text-[11px] text-muted"><span className="kbd mr-1">G</span>{all ? 'dismiss' : 'call all'}</span>
      </div>
      <button onClick={() => (called.length ? dismiss() : call(present))}
        className={`mb-2 h-8 w-full rounded-lg text-[12.5px] font-semibold ${called.length ? 'bg-white/10 text-ink hover:bg-white/15' : 'bg-accent text-slate-950 hover:brightness-110'}`}>
        {called.length ? `Dismiss all (${called.length})` : 'Call everyone'}
      </button>
      <div className="flex flex-col gap-0.5">
        {present.map((id) => (
          <div key={id} className="flex items-center gap-2 rounded-lg px-1.5 py-1 hover:bg-white/5">
            <AgentBadge id={id} size={20} />
            <span className="min-w-0 flex-1 truncate text-[12.5px] text-ink/90">{PROFILES[id].name}</span>
            {spots[id] && (
              <button onClick={() => useOffice.getState().openChat(id)} className="rounded-md px-1.5 py-0.5 text-[11.5px] text-muted hover:bg-white/10 hover:text-ink">Chat</button>
            )}
            <button onClick={() => toggle(id)}
              className={`rounded-md px-2 py-0.5 text-[11.5px] font-semibold ${spots[id] ? 'text-muted hover:bg-white/10 hover:text-ink' : 'bg-white/10 text-ink hover:bg-white/15'}`}>
              {spots[id] ? 'Dismiss' : 'Call'}
            </button>
          </div>
        ))}
      </div>
      <p className="mt-2 px-0.5 text-[11px] leading-snug text-muted">Esc frees the cursor. Whiteboard: walk up and press E.</p>
    </div>
    </>
  );
}

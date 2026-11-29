// Kolom diskusi grup ruang meeting: tampil saat pemain di ruang meeting dan ada agen yang dipanggil.
import { useEffect, useRef, useState } from 'react';
import { useOffice } from '../../store/useOffice';
import { useSummon } from '../../store/summon';
import { useMeetingChat } from '../../store/meetingChat';
import { AGENT_IDS, type AgentId } from '../../core/types';
import { PROFILES } from '../../core/agents';
import { AgentBadge } from '../common';

export function MeetingChat() {
  const spots = useSummon((s) => s.spots);
  const present = AGENT_IDS.filter((id) => spots[id]) as AgentId[];
  const since = useMeetingChat((s) => s.since);
  const pending = useMeetingChat((s) => s.pending);
  const send = useMeetingChat((s) => s.send);
  const messages = useOffice((s) => s.messages).filter((m) => m.inMeeting && m.ts >= since && (m.from === 'user' || m.from === 'system' || present.includes(m.from as AgentId)));
  const [text, setText] = useState('');
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => { box.current?.scrollTo({ top: box.current.scrollHeight, behavior: 'smooth' }); }, [messages.length, pending]);
  if (!present.length) return null;
  const submit = () => { if (!text.trim() || pending) return; void send(present, text); setText(''); };
  return (
    <div className="pointer-events-auto fixed bottom-4 right-3 z-20 flex h-[340px] w-80 flex-col rounded-2xl border border-line bg-slate-950/85 shadow-xl backdrop-blur">
      <div className="flex items-center gap-2 border-b border-line px-3 py-2">
        <span className="text-[12.5px] font-semibold text-ink">Discussion</span>
        <div className="flex -space-x-1.5">{present.map((id) => <AgentBadge key={id} id={id} size={18} />)}</div>
      </div>
      <div ref={box} className="scroll-thin min-h-0 flex-1 space-y-2 overflow-y-auto px-3 py-2">
        {!messages.length && <p className="text-[12px] text-muted">Ask the room. Only the agents relevant to your question answer; say “everyone” for all, or a name (e.g. “{PROFILES[present[0]].name}, …”) for one.</p>}
        {messages.map((m) => m.from === 'user' ? (
          <div key={m.id} className="ml-8 rounded-xl rounded-br-sm bg-accent/90 px-2.5 py-1.5 text-[12.5px] text-slate-950">{m.text}</div>
        ) : m.from === 'system' ? (
          <div key={m.id} className="text-center text-[11px] text-muted">{m.text}</div>
        ) : (
          <div key={m.id} className="flex gap-2">
            <AgentBadge id={m.from as AgentId} size={20} />
            <div className="min-w-0 rounded-xl rounded-tl-sm bg-white/[0.06] px-2.5 py-1.5 text-[12.5px] text-ink/90">
              <div className="mb-0.5 text-[11px] font-semibold" style={{ color: PROFILES[m.from as AgentId].color }}>{PROFILES[m.from as AgentId].name}</div>
              {m.text}
            </div>
          </div>
        ))}
        {pending && <div className="text-[11.5px] text-muted">{PROFILES[pending].name} is typing…</div>}
      </div>
      <div className="flex gap-1.5 border-t border-line p-2">
        <input value={text} onChange={(e) => setText(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter') submit(); e.stopPropagation(); }}
          placeholder="Message everyone…" className="h-8 min-w-0 flex-1 rounded-lg border border-line bg-black/30 px-2.5 text-[12.5px] text-ink outline-none focus:border-accent" />
        <button onClick={submit} disabled={!!pending || !text.trim()} className="h-8 rounded-lg bg-accent px-3 text-[12.5px] font-semibold text-slate-950 disabled:opacity-50">Send</button>
      </div>
    </div>
  );
}

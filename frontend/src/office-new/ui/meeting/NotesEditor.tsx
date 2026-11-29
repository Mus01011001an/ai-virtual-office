// Editor agenda & catatan rapat yang tampil di TV ruang meeting. Baris diawali "- " jadi butir.
import { useState } from 'react';
import { Shell } from '../Modals';
import { useOffice } from '../../store/useOffice';
import { useMeetingBoard } from '../../store/meetingBoard';

export function NotesEditor() {
  const initial = useMeetingBoard((s) => s.notes.text);
  const save = useMeetingBoard((s) => s.save);
  const saving = useMeetingBoard((s) => s.saving);
  const error = useMeetingBoard((s) => s.error);
  const [text, setText] = useState(initial);
  const onSave = async () => { if (await save('notes', { text })) useOffice.getState().openModal(null); };
  return (
    <Shell title="Meeting notes (TV)">
      <textarea value={text} onChange={(e) => setText(e.target.value)} autoFocus rows={12}
        placeholder={'Agenda\n- Sprint review\n- Next release'}
        className="w-full resize-none rounded-lg border border-line bg-black/30 p-3 font-mono text-[13px] leading-relaxed text-ink outline-none focus:border-accent" />
      <div className="mt-3 flex items-center gap-2">
        <span className="text-[12px] text-muted">Lines starting with “- ” become bullets.</span>
        {error && <span className="text-[12px] text-red-300">{error}</span>}
        <div className="flex-1" />
        <button onClick={() => void onSave()} disabled={saving}
          className="h-8 rounded-lg bg-accent px-3 text-[13px] font-semibold text-slate-950 hover:brightness-110 disabled:opacity-60">
          {saving ? 'Saving…' : 'Save'}
        </button>
      </div>
    </Shell>
  );
}

// Editor whiteboard ruang meeting: Excalidraw layar penuh (pena, bentuk, teks, panah, hapus). Simpan = elemen +
// pratinjau gambar (untuk papan 3D) → backend per office (live) atau localStorage (demo). Dimuat lazy (paket besar).
import { useRef } from 'react';
import { Excalidraw, exportToCanvas, getSceneVersion } from '@excalidraw/excalidraw';
import '@excalidraw/excalidraw/index.css';
import { useOffice } from '../../store/useOffice';
import { useMeetingBoard } from '../../store/meetingBoard';

type Api = Parameters<NonNullable<React.ComponentProps<typeof Excalidraw>['excalidrawAPI']>>[0];

/** Ukuran pratinjau = rasio papan 3D (4,0 × 2,0 m). */
const PW = 1280, PH = 640;

async function preview(api: Api): Promise<string | undefined> {
  const elements = api.getSceneElements();
  if (!elements.length) return undefined;
  const src = await exportToCanvas({
    elements, files: api.getFiles(), exportPadding: 24,
    appState: { ...api.getAppState(), exportBackground: true, viewBackgroundColor: '#ffffff' },
    getDimensions: (w: number, h: number) => { const s = Math.min(PW / w, PH / h, 2); return { width: w * s, height: h * s, scale: s }; },
  });
  const c = document.createElement('canvas');
  c.width = PW; c.height = PH;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, PW, PH);
  ctx.drawImage(src, (PW - src.width) / 2, (PH - src.height) / 2);
  return c.toDataURL('image/webp', 0.85);
}

export default function BoardEditor() {
  const initial = useMeetingBoard((s) => s.whiteboard);
  const save = useMeetingBoard((s) => s.save);
  const saving = useMeetingBoard((s) => s.saving);
  const error = useMeetingBoard((s) => s.error);
  const api = useRef<Api | null>(null);
  // versi isi papan saat dibuka; onChange juga terpanggil untuk gerak kursor/zoom → pakai ref (tanpa render ulang)
  const base = useRef<number | null>(null);
  const changed = () => !!api.current && base.current !== null && getSceneVersion(api.current.getSceneElements()) !== base.current;
  const close = () => useOffice.getState().openModal(null);

  const onSave = async () => {
    if (!api.current) return;
    const elements = api.current.getSceneElements().map((e) => ({ ...e }));
    const ok = await save({ elements, background: '#ffffff', preview: await preview(api.current) });
    if (ok) close();
  };
  const onClose = () => {
    if (changed() && !confirm('Discard the unsaved drawing?')) return;
    close();
  };

  return (
    <div className="pointer-events-auto fixed inset-0 z-50 flex flex-col bg-[#0b0d12]">
      <div className="flex h-12 shrink-0 items-center gap-2 border-b border-white/10 px-3">
        <span className="text-[14px] font-semibold text-white">Meeting whiteboard</span>
        {error && <span className="text-[12px] text-red-300">{error}</span>}
        <div className="flex-1" />
        <button onClick={onClose} className="h-8 rounded-lg px-3 text-[13px] font-semibold text-white/70 hover:bg-white/10 hover:text-white">Close</button>
        <button onClick={() => void onSave()} disabled={saving}
          className="h-8 rounded-lg bg-accent px-3 text-[13px] font-semibold text-slate-950 hover:brightness-110 disabled:opacity-60">
          {saving ? 'Saving…' : 'Save'}
        </button>
      </div>
      <div className="min-h-0 flex-1">
        <Excalidraw
          excalidrawAPI={(a) => { api.current = a; }}
          initialData={{ elements: initial.elements as never, appState: { viewBackgroundColor: initial.background ?? '#ffffff' }, scrollToContent: true }}
          onChange={(els) => { if (base.current === null) base.current = getSceneVersion(els); }}
          UIOptions={{ canvasActions: { loadScene: false, saveToActiveFile: false, export: false, toggleTheme: false } }}
        />
      </div>
    </div>
  );
}

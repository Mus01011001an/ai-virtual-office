// Penghemat tanpa mengubah grafis (2026-11-30):
// 1) FrameDriver: gambar maksimal 60 fps. Layar 120/144/165 Hz (banyak laptop Windows) dulu menggambar office
//    2–3× lebih sering tanpa beda yang terlihat → GPU/CPU penuh, terasa berat. Canvas memakai frameloop 'never' dan
//    komponen ini memanggil advance() sendiri (waktu dalam detik, sinambung sejak halaman dibuka).
// 2) Precompile: kompilasi semua shader di awal (paralel bila browser mendukung) dan saat ganti mode, supaya tidak
//    patah-patah ketika sebuah material pertama kali terlihat (mis. masuk ruangan).
import { useEffect } from 'react';
import { useThree } from '@react-three/fiber';

const T0 = performance.now();
const FRAME = 1000 / 60;

export function FrameDriver({ active }: { active: boolean }) {
  const advance = useThree((s) => s.advance);
  useEffect(() => {
    if (!active) return;
    let raf = 0;
    let next = 0;
    const loop = (now: number) => {
      raf = requestAnimationFrame(loop);
      if (now < next - 2) return; // layar >60 Hz: frame ini dilewati
      // jadwal frame berikutnya tepat 1/60 dtk kemudian (rata-rata 60 fps di 75–240 Hz, uji simulasi); perangkat lambat
      // (<60 fps) tetap menggambar setiap frame yang sempat
      next = Math.max(next + FRAME, now - FRAME);
      advance((now - T0) / 1000);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [active, advance]);
  return null;
}

export function Precompile({ token }: { token: string }) {
  const { gl, scene, camera } = useThree();
  useEffect(() => {
    // tunggu model & batch selesai dipasang, lalu kompilasi semua material sekaligus (tanpa menggambar)
    const t = setTimeout(() => { void gl.compileAsync(scene, camera).catch(() => { /* browser lama: dikompilasi saat tampil */ }); }, 1200);
    return () => clearTimeout(t);
  }, [gl, scene, camera, token]);
  return null;
}

// Siapa yang menjawab pesan diskusi grup ruang meeting (2026-11-30): hanya agen yang relevan dengan isi pertanyaan,
// seperti office lama (state/discussion.ts). Urutan aturan:
// 1) menyebut nama agen ("Leo, …")            → hanya agen itu
// 2) ditujukan ke semua ("semua", "everyone")  → semua yang hadir
// 3) kata kunci topik (ID + EN) per peran       → agen dengan skor tertinggi (yang skornya ≥ 50% skor teratas)
// 4) tidak ada topik (sapaan / umum)            → satu koordinator: manajer bila hadir, selain itu agen pertama
import type { AgentId } from './types';
import { PROFILES } from './agents';

const TOPICS: Record<AgentId, string[]> = {
  manager: ['deadline', 'jadwal', 'timeline', 'sprint', 'prioritas', 'priority', 'priorities', 'rencana', 'plan', 'planning', 'target',
    'estimasi', 'estimate', 'progress', 'progres', 'roadmap', 'rilis', 'release', 'budget', 'anggaran', 'biaya', 'cost', 'tugas', 'task',
    'tasks', 'assign', 'bagi', 'pembagian', 'siapa', 'who', 'status', 'keputusan', 'decision', 'decide', 'klien', 'client', 'proyek', 'project',
    'milestone', 'risiko', 'risk', 'kapan', 'when', 'koordinasi', 'coordinate', 'jadwalnya', 'prioritasnya', 'deadlinenya'],
  research: ['riset', 'research', 'analisa', 'analisis', 'analysis', 'analyze', 'data', 'market', 'pasar', 'kompetitor', 'competitor',
    'pesaing', 'tren', 'trend', 'trends', 'survei', 'survey', 'referensi', 'reference', 'statistik', 'statistics', 'insight', 'laporan', 'report',
    'cari', 'carikan', 'find', 'sumber', 'source', 'benchmark', 'interview', 'wawancara', 'pengguna', 'users', 'persona', 'studi', 'study', 'risetnya', 'datanya'],
  developer: ['kode', 'code', 'coding', 'program', 'api', 'backend', 'frontend', 'database', 'db', 'server', 'deploy', 'deployment', 'build',
    'error', 'crash', 'performa', 'performance', 'lambat', 'lemot', 'slow', 'integrasi', 'integration', 'fitur', 'feature', 'implement',
    'implementasi', 'refactor', 'react', 'node', 'sql', 'endpoint', 'git', 'docker', 'script', 'teknis', 'technical', 'arsitektur', 'architecture',
    'perbaiki', 'fix', 'aplikasi', 'app', 'website', 'web', 'mobile', 'login', 'auth', 'dideploy', 'dibuat', 'diimplementasi', 'ngoding'],
  designer: ['desain', 'design', 'ui', 'ux', 'tampilan', 'layout', 'warna', 'color', 'colour', 'font', 'tipografi', 'typography', 'logo', 'ikon',
    'icon', 'icons', 'mockup', 'figma', 'wireframe', 'prototype', 'prototipe', 'branding', 'brand', 'gambar', 'image', 'visual', 'ilustrasi',
    'illustration', 'halaman', 'page', 'landing', 'tombol', 'button', 'animasi', 'animation', 'cantik', 'jelek', 'rapi', 'didesain', 'tampilannya', 'desainnya'],
  qa: ['test', 'tes', 'testing', 'uji', 'pengujian', 'qa', 'quality', 'kualitas', 'bug', 'bugs', 'regresi', 'regression', 'e2e', 'rusak',
    'broken', 'cek', 'check', 'verifikasi', 'verify', 'validasi', 'validate', 'edge', 'skenario', 'scenario', 'reproduce', 'reproduksi', 'gagal', 'fail',
    'failing', 'stabil', 'stable', 'dites', 'ditest', 'diuji', 'dicek', 'ngetes', 'ngecek', 'tested', 'checked'],
};

const ALL = /\b(semua|semuanya|kalian|everyone|everybody|all of you|you all|guys|tim semua)\b/i;
const words = (t: string) => t.toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N}\s]/gu, ' ').split(/\s+/).filter(Boolean);

/** Agen yang menjawab, urut dari yang paling relevan. */
export function meetingResponders(present: AgentId[], text: string): AgentId[] {
  if (!present.length) return [];
  const named = present.filter((id) => new RegExp(`\\b${PROFILES[id].name}\\b`, 'i').test(text));
  if (named.length) return named;
  if (ALL.test(text)) return present;
  const w = words(text);
  const scored = present
    .map((id) => ({ id, score: w.reduce((n, x) => n + (TOPICS[id].includes(x) ? 1 : 0), 0) }))
    .filter((s) => s.score > 0)
    .sort((a, b) => b.score - a.score);
  if (scored.length) {
    const top = scored[0].score;
    return scored.filter((s) => s.score >= Math.max(1, top * 0.5)).map((s) => s.id);
  }
  return [present.includes('manager') ? 'manager' : present[0]];
}

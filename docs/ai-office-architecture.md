# Office Baru — Arsitektur

Spesifikasi: [ai-office-product-spec.md](ai-office-product-spec.md). Referensi: [ai-office-reference-analysis.md](ai-office-reference-analysis.md).

## 1. Dasar kode

Office Baru dibangun di atas source `premium-app/` dari repo referensi **`GENERAL009/Agent-Office` (MIT)** — aplikasi
yang dipakai di video itu sendiri, dengan stack sama (React 19, R3F 9, drei, zustand, Tailwind 4). Lisensi disertakan
di `frontend/src/office-new/LICENSE.agent-office.txt` dan `tools/office-new/LICENSE.agent-office.txt`.
Yang diubah dari referensi: sumber data (adapter AVO + transport hook), kit aset CC0, Agent HQ, `motion` → shim CSS,
N8AO dibuang, URL model.

## 2. Isolasi dari office lama

| | Office lama | Office Baru |
|---|---|---|
| HTML entry | `frontend/index.html` | `frontend/office-new/index.html` (Vite multi-page, `vite.config.ts` → `rollupOptions.input`) |
| Kode | `frontend/src/{office,characters,hud,state,…}` | `frontend/src/office-new/**` (tidak meng-import kode office lama selain `src/lib/api.ts`) |
| Style | `src/index.css` (Fredoka, amber) | `src/office-new/index.css` (Inter/JetBrains Mono, token panel gelap) |
| State | `state/store.ts` (persist `avo-office`) | `office-new/store/useOffice.ts` (tanpa persist) |
| Bundle | `main-*.js` | `officeNew-*.js` + chunk terpisah |

**Sejak 2026-11-27 office lama disembunyikan:** `frontend/index.html` mengarahkan `/` ke `/office-new/` kecuali `?legacy`;
login & pilih office ada di `office-new/ui/Gate.tsx` (`resolveGate()` di `main.tsx`: token → `/auth/me` → office aktif).
File office lama yang disentuh: `vite.config.ts` (input build), `index.html` (redirect) dan **pintu masuk** pilihan jenis kantor (permintaan user
2026-11-27): `hud/Overlay.tsx` (kartu kantor: dua pintu), `hud/Modals.tsx` (*Jenis kantor*, tombol jadi "+ Buat kantor"),
`state/remote.ts` (`experience`, `openOfficeNew()`), `state/types.ts` (`Office.experience`). 3D/HUD office lama tidak berubah.
Backend: `system/company/office-experience.ts`, DTO create/update company, `auth.service.getMyWorkspaces` (+`experience`).
Deploy nginx: `/office-new/` dilayani oleh `office-new/index.html` (try_files `$uri/` sudah menanganinya).

## 3. Struktur `frontend/src/office-new`

```
main.tsx            probeAssets() → App
App.tsx             Overview/Walk in (OfficeScene) + Agent HQ (HqScene), keduanya tetap ter-mount
core/
  types.ts agents.ts adapter.ts     model domain & kontrak AgentDataAdapter (referensi)
  avo/api.ts                        token & fetch dari lib/api.ts, officeStream() SSE
  avo/BackendAdapter.ts             AI employee backend → agen/kursi/task/log/pesan
  avo/claudeTransport.ts            hook Claude Code via backend → PluginAdapter
  plugin/PluginAdapter.ts team.ts   logika hook → kursi (referensi; + HookTransport)
  simulation/*                      tim demo (DEMO)
store/useOffice.ts  zustand: agents/tasks/projects/messages/logs + mode, source, roster, approvals
world/              layout (10 ruangan, dinding, kursi), nav A*, runtime per-frame
scene/              Office/Fitout/Furniture/Agents/Npcs/Player/CameraDirector (referensi)
  assets.tsx        <Prop>: Synty glTF bila ada, selain itu kit CC0
  assetMode.ts      deteksi /office-new/models/office_props.gltf
  fallback/kit.ts   ±550 nama prop Synty → geometri prosedural (regex), material dibagi untuk StaticBatch
  fallback/textures.ts  kanvas: batu poles (marmer), karpet, ubin, bata, papan tanda, layar
  SyntyAvatar.tsx   rig Synty bila ada, selain itu Avatar prosedural dengan warna per karakter
hq/                 Agent HQ: HqScene (3D, useDesks: skill Claude atau agen), HqHud (tile, prompt, live log, approval),
                    claudeHq.ts (state skill dari hook: Skill tool → bangun, Notification/Stop → WAITING FOR YOUR OK), hqState
ui/                 TopBar, Dashboard, CommsPanel, AgentPanel, ChatWindow, LifeHud, Modals, motion shim, ClaudeHookHelp
```

## 4. Aliran data

```
Backend AVO                                   Office Baru
AgentRuntimeService ──emit──► SSE office/stream ──► BackendAdapter ──► store ──► 3D (Agents: status→posisi/pose)
 employee.updated / task.event /                      │                       └─► HUD (Dashboard, Comms, HQ)
 activity.created / approval.*                        └─ POST /office/employees/:id/tasks (New task, assign)
                                                         POST /office/ai-engine/generate (chat bebas)
Claude Code hooks ─► .claude/avo-office-hook.mjs (dari public/office-new/claude-hook.mjs) ─► POST /office/claude-code/events
                     ClaudeCodeService (ring 400/office) ─► SSE claude.event ─► claudeTransport ─► PluginAdapter
```

Pemetaan status backend → agen (`agentState`): `WORKING/TOOL_EXECUTING`→working, `THINKING`→thinking,
`WAITING`→paused (HQ: WAITING FOR OK), `ON_BREAK`→coffee, `IN_MEETING/COLLABORATING`→meeting, lainnya idle.
Task: `QUEUED/EXECUTING/WAITING/COMPLETED/FAILED|CANCELLED` → `queued/running/paused/completed/error`.
Task dengan `source` `delegation:N` yang muncul saat project berjalan masuk ke project itu (manager memecah kerja).

### Backend baru: `backend/src/office/claude-code/`

| Endpoint | Izin | Isi |
|---|---|---|
| `POST /office/claude-code/events` | `employee.instruction:send` | JSON stdin hook (objek/array ≤50) → normalisasi → SSE `claude.event` |
| `GET /office/claude-code/events?since=` | `employee.read` | buffer terbaru (dipakai saat office dibuka, 10 menit terakhir) |
| `GET /office/claude-code/team` | `employee.read` | tim dari `.claude/agents/*.md` (dikirim hook saat SessionStart) |

Tidak ada tabel/migrasi. `OfficeEventType` ditambah `'claude.event'`.

## 5. Aset

- **Default (CC0, buatan sendiri):** `scene/fallback/kit.ts` — dinding 2.5 m (blank/trim/baseboard/brick, jendela,
  pintu, kaca, blinds), lantai 2.5×2.5 bertekstur, plafon, furnitur, papan tanda, lampu gantung kerucut, cubicle teal,
  dll. Karakter: `Avatar.tsx` prosedural referensi. Pose prosedural (jalan, lari, duduk, mengetik, bicara).
- **Drop-in Synty (berbayar):** beli *POLYGON Office* + (opsional) 11 klip Mixamo, lalu
  `npm run office-new:assets -- ~/Downloads/POLYGON_Office_SourceFiles.zip --mixamo ~/Downloads/mixamo`.
  `tools/office-new/premium/build.mjs` menjalankan Blender (`/Applications/Blender.app`, terpasang 2026-11-27, v5.3)
  dengan `synty_to_gltf.py`/`mixamo_to_synty.py` → `frontend/public/office-new/models/` (gitignored). Office otomatis
  memakai model itu; `?cc0` memaksa kit CC0. Belum diuji dengan pack asli (pack belum dibeli).
- **Deteksi:** `frontend/public/office-new/models.json` (di-commit, `{"premium": false}`) dibaca saat start; build Synty
  menulisnya `true`. glTF hanya dicek bila manifest `true` → build biasa tanpa request 404. Jangan commit `true` tanpa model.

## 6. Performa

`StaticBatch` (referensi) menggabung semua prop statis per material — kit CC0 memakai cache material (`mat()`)
sehingga draw call tetap rendah. Scene yang tidak terlihat (office saat HQ, HQ saat office) memakai
`frameloop="never"`.

## 7. Known issues

- Label HUD berbahasa Inggris (sengaja, identik referensi); jawaban agen mengikuti bahasa pertanyaan.
- Maksimal 5 agen berkursi (seperti referensi); AI ke-6 dst. tidak tampil sebagai avatar.
- Kickoff di ruang rapat ±9 dtk adalah visualisasi event nyata "project dimulai", bukan status backend.
- Event Claude Code tidak persisten (memori backend).
- Peringatan dev React "synchronously unmount a root" dari label drei `<Html>` bisa muncul saat scene pertama dimuat (dev-only, tidak crash).

## 8. Hasil uji (2026-11-27, lokal: frontend :5173, backend :8011 — :8010 dipakai backend lain)

| Uji | Hasil |
|---|---|
| Typecheck frontend & backend, `vite build` dua entry | lulus |
| Office lama `/` setelah perubahan | login & daftar office normal |
| Demo: overview, project, walk-in, chat, Agent HQ, ganti mode | lulus, tanpa error baru saat ganti mode |
| Live AI team (office "Testing", 1 AI): New task → kickoff → QUEUED → EXECUTING (Thinking 23 %) → FAILED | alur & tampilan benar; task gagal karena provider menolak model (HTTP 403 dari provider, konfigurasi DB dev) |
| Chat live: chip cepat → jawaban state; pertanyaan bebas → `POST /office/ai-engine/generate` | benar; saat provider gagal (400) jatuh ke jawaban state |
| Claude Code: event hook mentah → `POST /office/claude-code/events` (202) → SSE → tim Michael/Emma/Jake/Olivia, delegasi, tool call, error merah, `SubagentStop` Done ✅, `Stop` → project 100 % | lulus (event uji berlabel "TES PIPELINE") |
| Pipeline Synty/Mixamo via Blender | hanya cek sintaks — belum ada pack |
| Pilihan jenis kantor (lokal + dev) | daftar kantor tampil dua pintu; *Buka di Kantor baru* → `/office-new/` office "Testing" LIVE; modal *Jenis kantor* tampil; dev API menolak `experience` tak valid (400) & `/auth/workspaces` mengembalikan `experience` — pembuatan office sungguhan belum diuji (agar tidak membuat data) |
| + AI (Katalog) | modal tampil; 8 template default berstatus *No model connected yet* — provider global belum diisi admin |

Perbaikan dari uji live: log "Task:" ganda (QUEUED dari respons POST + SSE), laporan gagal/selesai manager kini ke user
(bukan ke dirinya sendiri), task gagal tidak dihitung kemajuan, respons POST tidak lagi menurunkan status bila SSE datang lebih dulu.

## 9. Deploy dev

`./deploy.sh all` (atau `fe` / `be`) dari root repo → VM dev `192.168.64.10`: frontend `dist/` (termasuk
`dist/office-new/`) ke nginx `office.musyan.my.id`, backend ke pm2 `office-api` (`office-api.musyan.my.id`).
Nginx tidak perlu diubah: `try_files $uri $uri/ /index.html` melayani `/office-new/` dari `dist/office-new/index.html`.
Deploy 2026-11-27: `/office-new/` 200, `/` tetap office lama, `GET /office/claude-code/team` 401 tanpa token (route aktif),
tanpa migrasi baru. Office Baru di domain dev: **https://office.musyan.my.id/office-new/** (login dulu di `/` agar sumber = AI team).

## 10. Sama dengan video: Claude Code sebagai otak (2026-11-27)

- Default sumber = Claude Code (`store/useOffice.ts`, `SOURCE_KEY`). Tanpa `.claude/agents` → tim default
  `backend/frontend/devops` = Michael · Emma · Jake · Ryan (`claudeTransport.DEFAULT_TEAM`, nama dari `team.ts`).
- Tim & skill ikut dikirim tiap `UserPromptSubmit`, jadi kursi berubah begitu `/office-setup` selesai (PluginAdapter `lastTeam`).
- Hook script disajikan frontend: `frontend/public/office-new/claude-hook.mjs` (mode `install` + mode hook);
  backend menyimpan `skills`, `tokens`, `message`, `last_message` di event (`ClaudeCodeService.normalize`), `GET /office/claude-code/team` → `{team, skills}`.
- Uji: installer di folder uji (idempoten, `.gitignore`), payload ditangkap server lokal (token 3085 dari transcript
  contoh, dedup per pesan), alur Quill → Relay → *WAITING FOR YOUR OK* lewat event uji di localhost & HQ dicek visual;
  deploy dev OK. Belum diuji dengan sesi Claude Code sungguhan di project Anda.

## 11. Walk-in, karakter & performa (2026-11-27)

**Karakter blocky (ala Roblox, grafis office lama).** `scene/BlockyAvatar.tsx` memakai geometri & pose
`characters/Humanoid.tsx` / `characters/poses.ts` (office lama, hanya ditambah `export`), tetapi sebagai **satu
SkinnedMesh per orang** (11 tulang, 1 draw call; versi lama ±11, avatar prosedural ±15). Tampilan per peran dari nama
model Synty + variasi per orang (`SyntyAvatar.blockyLook`, seed). Mode Synty (pack dibeli) tetap memakai rig Synty.

**Performa (draw call per frame, desktop 1280×720, tim demo):**

| Tampilan | Sebelum | Sesudah | Video |
|---|---|---|---|
| Overview | 1.083 | 225 | 174 |
| Walk in 3rd person | 1.030 | 153 | — |
| Walk in 1st person | 510 | 144 | — |

Caranya: karakter SkinnedMesh; prop kit CC0 digabung per material (`kit.mergeByMaterial`) dan warna polos dipindah ke
vertex color sehingga ratusan warna = beberapa material (`plainMaterial`); plafon walk-in punya `StaticBatch` sendiri;
mesh yang sudah digabung dilepas dari scene graph (ribuan objek → CPU lega). N8AO tetap crash di three r187 (diuji),
SSAO berbintik → ambient occlusion diganti **bayangan kontak**: blob di bawah furnitur (ikut batch) + satu
`InstancedMesh` untuk semua karakter (`CharacterShadows.tsx`). Lantai kayu: tekstur PBR CC0 `wood_floor_worn`.

**Walk-in seperti video:** mulai di trotoar depan pintu utama (`PLAYER_SPAWN`, area jalan `PLAYER_BOUNDS`, jalur pohon
dikosongkan), dua satpam, pintu terbuka saat didekati, **resepsionis** menyapa (gelembung + berdiri) dan `E` membuka
panel *Reception* (siapa yang ada, status & lokasi live, *Take me there*). Atap gedung **dihapus** (2026-11-28, §22:
zoom ke pandangan atas). **Tembus pandang** (`occlusion.ts`): di 3rd person, fragmen di antara kamera dan
pemain (kerucut) dibuang berpola dither 4×4 di shader — berlaku untuk mesh batch & karakter; lantai/kaca/bayangan dikecualikan.

**Kontrol:** desktop — klik atau `V` ke 1st person mengunci kursor (Pointer Lock) + crosshair `+` (kuning bila ada yang
bisa di-`E`). **iPad/iPhone: Safari tidak punya Pointer Lock** (WebKit bug 216621) → kursor tidak bisa dikunci di tengah;
gantinya kamera **mengikuti posisi mouse** (di luar zona tengah = menoleh), geser jari = menoleh, joystick + tombol E/lompat/
kamera di layar (`ui/TouchControls.tsx`). Dev: `window.__officeRuntime` (player, look) untuk uji skrip.

## 12. Known issue diperbaiki: layar biru seperti "select all" (2026-11-27)

Menyeret kamera (mouse atau jari, terutama di iPad) ikut memicu seleksi teks browser sehingga seluruh layar terblok
biru, ditambah kilatan biru *tap highlight* Safari. Perbaikan di `office-new/index.css` (`user-select: none`,
`-webkit-touch-callout: none`, `-webkit-tap-highlight-color: transparent`, `touch-action: none` pada kanvas,
`::selection` transparan; kolom isian tetap bisa diseleksi), cadangan JS di `main.tsx` (`selectstart`/`contextmenu`
dibatalkan di luar kolom isian), dan viewport tanpa zoom ganda (`office-new/index.html`).

## 13. Render hanya yang terlihat + mode ringan (2026-11-27)

Ukuran per frame (tim demo, 1280×720) — segitiga adalah penyebab utama berat di iPad:

| | Overview | Walk in (reception) | Walk in (workspace) |
|---|---|---|---|
| Sebelum | 225 draw · **1.101.883** segitiga | 113 · 361.231 | — |
| Penuh (`?full`) | 314 · 310.975 | 148 · 131.833 | 135 · 165.081 |
| Ringan (otomatis iPad/HP, `?lite`) | 218 · 249.023 | 130 · 123.293 | 112 · 134.237 |

- **Karakter ringan**: `setBlockyLowDetail()` (characters/Humanoid.tsx) — sudut membulat 1 segmen, kepala 2, bola/kapsul
  kasar; bentuk sama, ±18 rb → ±3 rb segitiga per orang.
- **Hanya yang terlihat**: `StaticBatch` memecah gabungan per area 20×20 m sehingga frustum culling three.js melewati
  area di luar pandangan (dulu satu gabungan = seluruh gedung selalu digambar). Karakter (SkinnedMesh) juga di-cull.
- **Mode ringan** (`scene/quality.ts`: iPad/iPhone, ≤4 core / ≤4 GB, atau `?lite`; `?full` memaksa penuh): resolusi 1×,
  tanpa MSAA & bloom, peta bayangan 2048, hanya **4 lampu ruangan terdekat posisi kamera** (`NearestLights`, pudar + histeresis sejak §22, jumlah
  tetap → tanpa kompilasi ulang shader; lampu per piksel 12 → 6), daun pintu disembunyikan di Overview, separuh staf diam
  (resepsionis, satpam, cleaner, staf berjalan tetap).
- **Panel tanpa `backdrop-filter`**: blur di atas kanvas WebGL sangat mahal di Safari iPad.

## 14. Menu Graphics (2026-11-27)

☰ → **Graphics**: `Auto` (default) · `Low` · `Medium` · `High`, disimpan per perangkat (`localStorage avo-office-new-gfx`);
memilih level menyimpan lalu memuat ulang office (resolusi, bayangan, daftar staf dibangun saat mulai). `?lite` / `?full`
memaksa Low / High untuk uji. Sumber: `scene/quality.ts` (`Q`), dipakai `OfficeScene`, `HqScene`, `Npcs`, `Office` (pintu).

| | Low | Medium | High |
|---|---|---|---|
| Resolusi (dpr) | 1× | ≤1.25× | ≤1.5× |
| Anti-aliasing (MSAA) | — | — | 2× |
| Bloom (glow) | — | ✓ | ✓ |
| Peta bayangan | 2048 | 2048 | 4096 |
| Lampu ruangan per piksel | 4 terdekat | 6 terdekat | 10 |
| Staf diam | separuh | semua | semua |
| Pintu di Overview | disembunyikan | tampil | tampil |

`Auto` = Low di iPad/iPhone & perangkat ≤4 core / ≤4 GB, High di komputer (menu menampilkan "Auto → …").

## 15. Area tabrak dekorasi = model yang tampil (2026-11-27)

Bug: "tiang ungu" di resepsi menghalangi jalan. Penyebab: ukuran tabrak `FLOOR_DECOR`/`PLANTS` (`world/layout.ts`)
adalah ukuran model Synty, sedangkan kit CC0 menggambar banyak prop lebih kecil — `Sculpture_Base_01` (tabrak 1,7×1,7 m)
dan `Sculpture_02` jadi kotak ungu 10 cm, sisanya dinding tak terlihat (mis. `Powerbox_01` 0,8×1,0 vs 0,23×0,68).

- `layout.ts` `DECOR_BOXES`: footprint tanaman besar + `FLOOR_DECOR`; objek `Box` yang sama ada di `OBSTACLES`.
- `scene/fallback/fitDecor.ts` `fitDecorToKit()` (dipanggil `Office.tsx` `Decor`, hanya bila `!asset.premium`): ukur
  bbox model kit (tanpa bayangan `Blob`), putar sesuai `rot`, tulis ke box (+4 cm). Model kosong / setipis karpet → tidak
  menghalangi. Grid A* NPC (`nav.ts`) tetap memakai ukuran Synty (lebih besar = NPC tetap menghindar, aman).
- Kit: alas patung lobi (1,2×0,31 m, batu terang) + patung perunggu cincin, dipindah ke pojok jendela lobi (−12,4; 14,1)
  karena di posisi lama alasnya menutup pintu lounge (x −10, z 11,6–13,4); ember janitor; rak `Shelf_01..07` memakai
  lebar, papan & tinggi model Synty (`SHELF_SPEC`, sama dengan `Furniture.tsx` `SHELF`) sehingga isi rak duduk di papan
  (dulu `Shelf_07` 1,2 m dengan buku melayang hingga 3 m).
- Synty (premium): ukuran di `layout.ts` tetap dipakai apa adanya.

## 16. Lebih nyata, tidak seperti mainan (2026-11-28)

Dibandingkan frame demi frame dengan video 2 (walk-in 4:17–5:22): video gelap-hangat dengan plafon gelap, lensa lebar,
sekat cubicle tinggi, dinding resepsi panel kayu. Office Baru sebelumnya terang rata, plafon putih penuh lampu, lensa 45°.

| Area | Perubahan | File |
|---|---|---|
| Kamera walk-in | FOV 64° (1st) / 56° (3rd), kembali 45° di overview | `scene/CameraDirector.tsx` |
| Cahaya dalam | fill lebih redup (`INSIDE` ambient 0.28, hemisphere 0.5, decay 1.35) → genangan cahaya hangat, sudut gelap | `scene/inside.ts` |
| Grade dalam | saturasi −0.14, kontras +0.14, vignette 0.62 (overview tetap) | `scene/OfficeScene.tsx` |
| Plafon | warna greige/coklat gelap, lampu panel redup & hanya tiap 2 ubin | `fallback/kit.ts`, `Fitout.tsx` CEILING |
| Workspace | sekat cubicle 1,2 → 1,38 m, panel teal `#5a7a7a`, karpet maroon `#5e2620` motif kotak halus, sticky note tegak kecil di panel (dulu lempeng kuning datar), papan gabus di atas meja | `fallback/kit.ts`, `fallback/textures.ts`, `Furniture.tsx` |
| Resepsi | diganti lobi baru (§21): konter stadion Blender, dinding logo walnut, lantai batu poles | `Office.tsx`, `fallback/kit.ts` |
| Panel kayu dinding | `FeatureWall_*` sebelumnya terkubur di dalam tembok (tembok kit tebal 0,15) → digeser ke muka tembok | `Office.tsx`, `Fitout.tsx` |

Penghalang pintu: selain patung, `Plant_06` di depan pintu koridor→workspace timur (19,35; −0,4) dipindah ke (19,35; 1,0).
Uji jalan lurus melewati 18 pintu (`nav.collide`, radius 0,3) — semua lolos.

Karakter tetap blocky ala Roblox (permintaan pemilik). Tech stack sama dengan referensi (React Three Fiber + three);
pembeda terbesar yang tersisa = aset Synty POLYGON Office (berbayar, drop-in §5).

## 17. Lima hal dari reel "animasi 3D bikinan Claude" (2026-11-28)

Reel (Instagram @jipraks, 48 dtk) menunjukkan 5 perubahan: gerak motion capture Mixamo, kamera seperti lensa asli,
tekstur & cahaya Poly Haven, karakter tidak tembus barang, efek suara tepat momennya. Semua diterapkan:

1. **Gerak Mixamo** — `tools/office-new/mocap/build-mocap.mjs <glb Mixamo>` me-retarget klip `idle/walk/run` ke 11 tulang
   rig blocky (rotasi global sumber × koreksi arah istirahat; lengan T-pose → lengan turun) →
   `scene/mocap/clips.json` (38 KB, 30 fps, plus fase injakan kaki). Sumber: `Xbot.glb` repo three.js r170 (rekaman
   Mixamo; glb tidak di-commit). `BlockyAvatar` memadukan klip (bobot teredam, tanpa loncatan) untuk jalan/lari/diam;
   duduk, mengetik, bicara, gestur tetap prosedural. Klip diputar secepat gerak sebenarnya (`Pose.speed`:
   NPC 1,25, agen 1,5×speed, pemain 2,2/5,0 m/s) agar kaki tidak meluncur.
2. **Kamera dipegang tangan** (`scene/lens.ts`) — goyang tangan halus + ayunan kepala seirama langkah (Walk in &
   rekaman kamera). Depth of field (latar blur) **dihapus** 2026-11-28 (§21): di High semua tampak kabur & seperti
   miniatur.
3. **Poly Haven** (CC0, `public/assets`) — HDRI interior `lebombo_1k.hdr` untuk cahaya pantul; bahan `pbr()` di
   `fallback/kit.ts`: kain `fabric_pattern_07` (sofa, kursi kantor, panel cubicle), kulit `brown_leather`
   (kursi rapat/tamu), kayu `wood_table_001` (meja, konter, rak, panel kayu), dinding `beige_wall_001`, plafon
   `ceiling_interior`, serat karpet `dirty_carpet` (normal/kekasaran di atas motif kita). Warna asli dinetralkan
   (`detailTexture`) lalu diwarnai palet office; UV diproyeksikan per meter (`boxUV`) agar tidak melar. Grafis Low:
   warna polos (hemat memori iPad).
4. **Tidak tembus** — `world/solids.ts`: prop lantai (kursi, tanaman, kardus, troli, tong, meja kecil, …) didaftarkan
   saat tampil → `OBSTACLES` (pemain) + sel grid A* (`nav.blockBox`). Orang juga padat: pemain terdorong keluar dari
   agen/staf; staf & agen berhenti saat ada orang di depan (`runtime.personAhead`), lalu memutar ke kanan setelah
   ±1 dtk.
5. **Suara** (`scene/sfx.ts`, Web Audio sintetis, tanpa file) — langkah tepat saat kaki menapak di rekaman (bunyi
   karpet/kayu/ubin/luar sesuai lantai), ketikan keyboard, kursi diduduki, denting cangkir saat minum, pintu buka/tutup,
   bunyi tugas selesai & pesan tim. Volume menurun dengan jarak ke kamera (senyap > 14 m), kiri/kanan sesuai arah
   pandang. ☰ → *Sound effects* (disimpan per perangkat, aktif setelah klik/ketik pertama).

## 18. Dua arah: office → Claude Code (2026-11-28)

Runner `node .claude/avo-office-hook.mjs listen` di komputer pemilik mengambil tugas/chat dari office (long-poll) dan
menjalankan `claude -p` di folder project; balasan kembali lewat SSE `claude.reply`. Backend:
`backend/src/office/claude-code/*` (antrean memori, status runner, izin pemilik/`--team`); frontend:
`core/avo/claudeTransport.ts` (`runner()`, `send()`), `PluginAdapter` (`can.submit/assign/chat` mengikuti runner,
`ask()` menunggu jawaban), `ui/Dashboard.tsx` (`RunnerLine`), `ui/ClaudeHookHelp.tsx` (langkah 4). Detail:
`docs/ai-office-claude-code.md` §Dua arah.

## 19. Tanpa kedip (z-fighting) + draw call (2026-11-28)

**Kedip-kedip** = dua permukaan sebidang (atau berjarak 1 mm) sehingga GPU bergantian menggambar keduanya saat kamera
bergerak. Dideteksi otomatis: kamera diam, `near/far` diubah sedikit beberapa kali, piksel yang berubah = z-fighting,
lalu raycast ke titik itu untuk tahu bendanya. Hasil per tampilan (piksel berkedip): overview 5.115 → 133,
workspace 2.509 → 76, dapur 1.478 → 9, lounge 937 → 96, security 370 → 77.

| Sumber | Perbaikan | File |
|---|---|---|
| Kusen pintu/jendela & ambang sebidang dengan ujung dinding | kusen menutupi sisi lubang 3 mm, ambang 3 mm di atas dinding bawah | `fallback/kit.ts` `wall()` |
| Bahu karakter: kotak kulit & lengan baju puncaknya sama | lengan baju 3 mm lebih tinggi; lengan panjang tanpa kotak kulit | `characters/Humanoid.tsx` (juga office lama) |
| Karpet: lapisan dalam/luar 1 mm, bayangan kontak 1 mm di bawah puncak karpet + polygonOffset | lapisan 5 mm; bayangan prop 2,8 cm, karakter 3 cm, tanpa polygonOffset; karpet pintu masuk dinaikkan | `kit.ts`, `CharacterShadows.tsx`, `Office.tsx` |
| Overview: presisi kedalaman | `near` 0,35 m di Overview (0,1 m di Walk in & rekaman) → 3,5× lebih presisi | `CameraDirector.tsx` |
| List parapet menjorok 14 cm ke ruang & sebidang dengan video wall | tutup parapet simetris di atas dinding (±11 cm) | `kit.ts` `Roof_Side` |
| Tiang dinding kaca sebidang dengan dinding sebelahnya | tiang 4 mm lebih tebal & tinggi | `kit.ts` `Wall_Glass_Pillar` |
| Penutup jendela luar Synty jatuh di dalam dinding | tidak digambar di kit | `kit.ts` `Window_(Net|Cover)` |
| Dua sofa sudut lounge bertumpuk; papan nama pintu masuk tertanam di kanopi | posisi digeser | `Office.tsx` |
| Panel kayu dinding setinggi list atas | 5 mm lebih pendek | `kit.ts` `FeatureWall*` |
| Rak: panel belakang setengah di bawah lantai, papan sebidang dengan panel samping | panel belakang dari lantai, papan 2 mm masuk; papan berakhir tepat di level isi rak | `kit.ts` `shelf()` |
| Papan nama transparan (urutan gambar bertukar) | `alphaTest` (potongan), bukan transparan | `Office.tsx` `WallSign` |

**Draw call** (seluruh gedung terlihat, grafis High, satu frame termasuk pasca-proses): 391 → 275 (adegan saja
374 → 258; versi pertama Office Baru ±1.083; video referensi 174). Caranya: warna bahan Poly Haven pindah ke vertex
color → satu material per jenis bahan (`pbrSharedFor`), material polos 6 kelas (3 kekasaran × 2 logam), sel
`StaticBatch` 20 → 30 m. Sisa yang memang terpisah: ±46 karakter (1 draw call/orang), daun pintu beranimasi, layar.
☰ → **Show FPS & draw calls** menampilkan `FPS · draw calls · tris` di pojok kanan bawah (`scene/perf.ts`,
`OfficeScene` `PerfMeter`, `ui/PerfBadge.tsx`).

## 20. Ruang lega, menu ☰, cuaca & furnitur Blender (2026-11-28)

**Esc & menu ☰** — Esc hanya melepas kursor (dan menutup chat/panel/menu yang terbuka); tidak ada lagi layar "Paused"
(`PauseMenu` di `ui/LifeHud.tsx` dihapus). Semua pengaturan ada di tombol ☰ kanan atas (`ui/TopBar.tsx` `MainMenu` →
`MenuBody`): Resume, Respawn, 1st/3rd person, Overview (saat Walk in), Weather & time, office/sign out, Graphics,
kecepatan demo, Claude Code, camera shots (Overview), Sound effects, Show FPS, baca jawaban. Membuka ☰ melepas kursor.

**Spawn di posisi terakhir** — `world/spawn.ts`: posisi pemain disimpan ±1 dtk sekali (tidak saat duduk) di
`localStorage avo-office-new-pos`, mode Overview/Walk in di `avo-office-new-mode`. Refresh → langsung Walk in di posisi
itu; posisi di luar `PLAYER_BOUNDS` diabaikan (kembali ke pintu masuk). ☰ → **Respawn** = kembali ke pintu masuk.

**Cuaca & waktu** — ☰ → *Weather & time*: Morning · Noon · Afternoon · Night (default) + Rain, disimpan
`avo-office-new-weather` (`scene/weather.ts`). `skyFor()` mengatur warna langit & kabut, hemisphere, posisi/warna/kekuatan
matahari dan intensitas HDRI di luar gedung; bayangan statis dihitung ulang saat waktu berubah (`StaticShadows version`).
Hujan: `scene/Rain.tsx` (InstancedMesh 500/900/1.400 garis hujan sesuai Graphics, hanya di luar gedung) + `sfx.setRain()`
— desis hujan lembut (noise lowpass) + tetesan acak, teredam saat pemain di dalam gedung; langkah di luar terdengar basah.

**Suara** — langkah pemain di orang pertama dulu senyap (avatar disembunyikan → animasi & injakan dilewati, sehingga
langkah baru terdengar dari NPC di dalam kantor); kini `BlockyAvatar` `stepsOnly()` tetap menghitung injakan saat
avatar tak terlihat. Baru: `sfx.jump()` saat loncat, `sfx.land()` saat mendarat (keras sesuai kecepatan jatuh).

**Ruang lega (dihapus)**
| Apa | Detail | File |
|---|---|---|
| ±40 NPC (staf jalan-jalan, main game, ngobrol) | tersisa resepsionis (menyapa tamu) + 5 agen AI + pemain | `scene/Npcs.tsx` |
| Mainan lounge | meja biliar (bola, stik, segitiga, lampu gantungnya), foosball, konsol, beanbag, kipas berdiri, arcade, tenis meja, jukebox, kaktus neon | `scene/Office.tsx`, `scene/Fitout.tsx` |
| Isi game room | meja kopi + konsol | `scene/Office.tsx` (`GameRoom`) |
| Pernak-pernik kecil Synty | mainan meja, figur, pesawat, puzzle cube, balon, bunting/streamer, topi pesta, minigolf, swiss ball, air horn, dekor Natal | `scene/assets.tsx` (`REMOVED`) |
| Area tabrak barang di atas | dihapus bersama bendanya | `world/layout.ts` (`OBSTACLES`) |

**Furnitur Blender** — kursi & meja tidak lagi kotak: `tools/office-new/blender/furniture.py` (Blender 5.x headless;
bevel + weighted normal, sudut membulat, sandaran melengkung, kaki bintang beroda): `chair_office`, `chair_exec`,
`chair_meeting`, `desk_150x75`, `desk_160x80`, `desk_180x75`, `table_conference`, `table_small`, `table_round`,
`table_coffee`. Sejak §21 dibangun bersama `props.py` lewat `build.py` (perintah di §21).

`scene/fallback/kitModels.ts` memuat glb saat boot (`main.tsx`, bersama `probeAssets`); `kitModel(name, materials)`
mengganti material Blender (Fabric/Leather/Wood/Laminate/Chrome/Plastic/Metal) dengan material kit (Poly Haven di
Medium/High, polos di Low) sehingga tetap ikut `StaticBatch`. Dipakai `fallback/kit.ts`: `chair()`, kursi eksekutif,
`desk()` (+ laci untuk meja 3/4), `Table_Conference`, `Table_Round`, `Table_0`, `CoffeeTable`.

**Hasil uji** (lokal :5173, demo): kursi/meja Blender tampil di cubicle & ruang rapat (kursi menghadap meja); draw call
Walk in ±243 (ruang rapat 65); karakter ±46 → 7; ☰ (Resume/Respawn/cuaca) jalan; pagi/siang/sore/malam + hujan tampil;
refresh → posisi terakhir; langkah orang pertama, loncat & mendarat berbunyi; Low (`?lite`) tanpa error.

## 21. Seluruh gedung tidak kotak-kotak, tanpa blur, lobi "wah" (2026-11-28)

Keluhan: bangunan terasa seperti Roblox/mainan (benda = balok polos), grafik High kabur total, resepsionis serba putih,
lobi kurang rapi. Video referensi memakai aset Synty POLYGON Office (berbayar); di sini semuanya dimodelkan sendiri.

**Tanpa blur** — `DepthOfField` dihapus dari `OfficeScene` (juga `LensFocus`, `FOCUS`/`autoFocus` di `lens.ts`,
flag `dof` di `quality.ts`). Blur lensa + fokus dekat = efek miniatur (tilt-shift) → justru membuat kantor tampak seperti
mainan. Bloom, grade warna, vignette tetap.

**Model Blender** — skrip dipecah: `tools/office-new/blender/lib.py` (helper bevel/prisma/daun/layar),
`furniture.py` (kursi & meja), `props.py` (baru), `build.py` (bangun semua → satu GLB, opsional render pratinjau):

```
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python tools/office-new/blender/build.py -- frontend/src/office-new/assets/kit/furniture.glb [preview.png]
```

`furniture.glb` ±1,26 MB, 30 model. Baru di `props.py` (nama Blender → dipakai kit untuk):

| Model | Dipakai untuk | Catatan |
|---|---|---|
| `reception_desk` | `Reception_Desk_01` | stadion 3,6 × 1,0 m, bilah walnut vertikal, puncak batu, garis LED di bawah puncak & di kaki (tampak melayang), meja kerja di belakang |
| `sofa_3`, `armchair` | `Couch_0N` (lebar 2,0/2,4 m seperti dulu), `Lobby_Sofa_01`, `Lobby_Armchair_01` | bantal empuk (bevel 4 segmen), bantal lempar, kaki kayu |
| `coffee_round`, `side_table` | `Lobby_CoffeeTable_01`, `Lobby_SideTable_01` | puncak batu, kaki logam/kuningan |
| `plant_tall`, `plant_snake`, `plant_bush`, `plant_desk` | `Plant_12–14`, `Plant_03/06`, `Plant_09/11` (rak), lainnya; `Flowers*` | daun berlipat & melengkung (2 sisi), pot berbibir + tanah; dulu bola hijau |
| `monitor`, `keyboard`, `mouse`, `pc_tower` | `Computer_Monitor*` (juga ganda/tripel/lengkung), `Computer_Keyboard*`, `Computer_Mouse*`, `Computer_Tower*` | layar = bidang ber-UV → tekstur layar kit |
| `pendant_dome`, `pendant_ring` | `Light_01–05` (kap hitam/putih/kuningan), `Lobby_Pendant_01` | cincin cahaya Ø1,6 m di tengah lobi |
| `cabinet_tall`, `cabinet_low` | `Cabinets_0N` | laci dengan celah + pegangan |
| `fridge`, `water_cooler`, `sculpture_rings` | `Fridge*`, `WaterCooler*`, `Sculpture_0N` | kulkas stainless 2 pintu + laci, galon kaca, patung cincin kuningan |

Bahan per nama material Blender di `fallback/kit.ts` `MODEL_DEFAULT` (Fabric, Fabric2, Leather, Wood, WoodDark, Laminate,
Stone, Metal, Chrome, Plastic, Keys, Brass, Steel, Glow, GlowBlue, Screen, Glass, Leaf, Leaf2, Pot, Soil, Trunk); pemanggil
menimpa per prop lewat `kit(name, { … })`. Daun memakai material dua sisi (`mat(…, { double: true })`; `plainMaterial`
ikut menyimpan `side`). Tanpa GLB → bentuk kotak lama tetap jalan.

**Tepi miring untuk semua kotak prop** — `r()`/`b()` di `fallback/kit.ts` membuat `chamferBox` (44 segitiga, tepi
miring ≤ 1,2 cm, normal per muka) untuk prop di Medium/High: sekat cubicle, rak, lemari, papan, meja kecil, dst. Tidak
untuk dinding/lantai/plafon (`SM_Bld_*`: sambungan antar potongan akan beralur), material bertekstur tanpa `boxUV`,
kaca, layar, dan grafis Low.

**Lantai** — kayu `03/04` (ruang rapat, koridor) dulu herringbone kanvas (tampak petak-petak) → papan PBR
`wood_floor_worn` warna walnut. Lobi: `B:Floor_Stone_01` = batu poles taupe (`textures.ts` `marble()`: ubin 1,25 m,
urat halus, nat tipis; kekasaran 0,16 → memantulkan HDRI). Mesin minuman: rangka arang + etalase kaca berlampu berisi
rak & produk (dulu kotak merah).

**Lobi baru** (`Office.tsx` `Reception`, `layout.ts`, `Fitout.tsx`):
- Sumbu pintu masuk (x −15): konter stadion di z 7,7 (`RECEPTION`), resepsionis duduk di belakangnya
  (`RECEPTIONIST`), dinding logo 2,5 m di belakang: bilah walnut gelap selebar dinding (x −19,99…−12,5), garis LED hangat
  atas & bawah (`LedStrip`), logo "AGENT OFFICE" warna krem/kuningan dengan halo aditif (`WallSign halo`).
- Plafon kayu gelap (`Ceiling_02`), cincin cahaya besar di tengah lobi, 3 lampu kubah di atas konter (digantung lebih
  tinggi agar tidak menutupi logo dari pintu).
- Ruang tunggu sisi barat: sofa hijau sage + bantal camel, 2 kursi kulit cognac, meja kopi batu, meja samping kuningan,
  karpet wol, tanaman (fiddle leaf di sudut, lidah mertua mengapit dinding logo).
- Dihapus (lebih rapi): rak buku warna-warni, gantungan mantel, troli surat, 2 kursi tamu di depan konter, sofa kedua,
  galon, sertifikat, 3 karpet, papan "RECEPTIONIST", dan semua barang kecil di konter (telepon, permen, kartu, printer,
  tas). Tersisa monitor, keyboard, mouse resepsionis + satu tanaman kecil.
- Resepsionis: blazer navy + kemeja putih + dasi, rambut gelap dicepol (dulu kemeja krem + rambut pirang → tampak putih
  semua). Lewat `look` di `Npcs.tsx` (`SyntyAvatar` menggabung `look` ke tampilan blocky).
- Kotak tabrak: konter `box(RECEPTION, 3,72 × 1,07)`; kursi/meja/tanaman lobi di `FLOOR_DECOR` (`fitDecor` menyesuaikan
  ke model).

**Hasil uji** (lokal :5173, demo, High): lobi dari pintu 177 draw call / 338k segitiga; lounge 123 / 327k; ruang kerja
tajam (tanpa blur); Overview 234 draw call / 509k segitiga (dulu ±275 / ±250k — segitiga naik karena model & tepi
miring, draw call turun). Low (`?lite`): lobi 148 draw call / 312k, tanpa error konsol.

## 22. Lampu tidak padam saat berpaling, scroll = zoom, tanpa atap (2026-11-28)

**Bug lampu** (grafik Low/Medium: hanya 4/6 dari 10 lampu ruangan yang dihitung) — `NearestLights` dulu memilih lampu
terdekat dari titik ±8 m di depan arah pandang. Begitu kamera berpaling, lampu di atas/belakang pemain dipindah ke
tempat lain → sekitar pemain gelap, dan pindahnya meloncat. Sekarang (`scene/OfficeScene.tsx`): diukur dari tempat
kamera berdiri (digeser 2,5 m ke arah pandang; di Overview/pandangan atas: titik lantai yang dilihat), lampu yang sedang
menyala mendapat bonus 2 m (tidak berkedip di antara dua lampu), dan pergantian memudar 0,4 s keluar + 0,4 s masuk.
Uji `?lite`: lobi, ruang kerja, ruang manajer — lampu ruangan pemain tetap penuh di 8 arah pandang. High (10 lampu)
tidak terpengaruh (semua lampu statis).

**Scroll = zoom** (Walk in, desktop) — `scene/zoom.ts` + `store.zoom`/`setZoom` (disimpan `avo-office-new-zoom`):
- 0 = orang pertama; 1,2–4,5 m = orang ketiga di belakang bahu (di bawah plafon, menabrak dinding seperti dulu);
  lebih jauh kamera naik & menunduk ke ±54° sampai 24 m = pandangan atas ala Dota (menatap pemain, yaw tetap dari
  mouse). Plafon otomatis tersembunyi saat kamera di atasnya.
- Zoom masuk mentok di 1,2 m: gulir sedikit lagi (akumulasi 80) → orang pertama (trackpad tidak kebablasan); gulir
  keluar dari orang pertama → 1,2 m. `V` / tombol 1st-3rd: orang pertama ↔ jarak orang ketiga terakhir.
- Hanya saat menggulir di atas kanvas 3D (atau kursor terkunci); panel yang digulir tidak ikut zoom.
- Lensa ikut zoom (`CameraDirector`): FOV 56° → 42° di pandangan atas, `near` 0,3 m (presisi kedalaman, tanpa kedip),
  goyang tangan dikurangi. Telinga (`SfxListener`) di kepala pemain selama Walk in, jadi langkah tetap terdengar saat
  zoom jauh.
- Petunjuk kontrol: `Scroll` zoom · 1st ↔ top view (`ui/LifeHud.tsx`).

**Atap dihapus** — `scene/Roof.tsx` dibuang (dulu tampil di Walk in); pandangan atas melihat isi gedung. `ShadowRoof`
(tak terlihat, hanya menahan sinar matahari) tetap ada sehingga cahaya dalam ruangan tidak berubah.

## 23. Redup & nyaman seperti video, kursi cangkang (2026-11-28)

Diukur dari storyboard video referensi (rata-rata kecerahan frame dalam ruangan 40–55/255, koridor 20–25); office kita
dulu ±90. Perubahan: `INSIDE` ambient 0.16 / hemisphere 0.32 (`scene/inside.ts`), HDRI di dalam 0.38 siang / 0.28 malam,
bloom 0.28, brightness −0.05, vignette 0.72 (`OfficeScene.tsx`), lampu dapur 15; dinding `01` `#ad9881`, `02` `#8f877b`,
plafon `#5f5446` / ubin `#6f675c`, kayu lounge `#c29766` (`fallback/kit.ts`); koridor berdinding merah marun (`layout.ts`).
Hasil malam: ruang kerja 45, lobi 51, lounge 44, ruang rapat 48.

Bug karpet: panel tengah krem (`visible = false`) ikut tergabung di semua karpet → kini hanya `Rug_01`, warna lebih gelap;
`Rug_02` merah tua seperti runner koridor video. Tirai `#b3a58e`. Meja dapur dirapikan (kotak abu-abu kecil dibuang;
piring & mangkuk buah punya bentuk).

Kursi: model kotak `chair_meeting` dihapus → `chair_shell` (Blender `furniture.py`: cangkang satu bagian melengkung,
kaki kayu miring + kawat silang, 2,1k segitiga) untuk `Chair_03/04/07/09/11` (dapur, studio, teras, ruang game, cetak);
warna cangkang di `kit.ts` `SHELL`. `build.py` argumen ke-3 = render pratinjau model tertentu.

Lanjutan §23: diukur ulang (malam) koridor 22, dapur 70, lounge 42 — dalam rentang video. Peralatan dapur di
`fallback/kit.ts` `small()` kini berbentuk (microwave berpintu kaca gelap + panel, mesin kopi + teko kaca, ketel kerucut
berpegangan, pemanggang berlubang roti, blender bergelas); `Kettle_*_Base` tidak digambar (sudah termasuk ketel,
posisinya sama → kedip).

GLB kit dipindah ke `frontend/src/office-new/assets/kit/furniture.glb` dan diimpor `?url` di `kitModels.ts`: Vite memberi nama ber-hash,
sehingga browser tidak memakai model lama (file di `public/` dikirim `max-age=604800, immutable`).

## 24. Buku & akuarium Blender, tanpa kipas & rak penghalang (2026-11-29)

- `props.py`: `books_01…08` (deret buku di rak dengan rentang & tinggi sama `BOOKS` di `Furniture.tsx`: sampul merah
  tua/navy/hijau/krem, pita judul, buku terakhir bersandar; `04/08` tumpukan mendatar) dan `aquarium` (kabinet walnut,
  kaca, air, kerikil, batu, tanaman air, 6 ikan, tutup berlampu). Kit: `Book_Group_0N` → `books_0N`, `Fishtank*` →
  `aquarium`; `Fishtank_FX`/`Fish_*` tidak digambar lagi (dulu kotak).
- Isi rak (`Furniture.tsx` `TRINKETS`/`TOPS`): tanpa figur, pesawat, globe, piala, permen, kotak, radio.
- Kipas plafon (`CeilingFan_*`, `Fitout.tsx`) dihapus. Rak rendah + buku + radio di bukaan lounge → koridor (−6; −2,28)
  dihapus beserta kotak tabraknya (`layout.ts`).

## 25. Ruang server & toilet dirapikan (2026-11-29)

Survei semua ruangan (manajer, studio, server, ruang game, keamanan, toilet, pintu masuk): yang masih kotak/gelap
diperbaiki.
- `props.py`: `server_rack` (rangka, pintu jaring berbingkai, handle, lampu indikator hijau/biru per unit) untuk
  `Server_Cabinet*`; `toilet`, `urinal`, `sink_vanity` (kabinet walnut + puncak batu + wastafel keramik + keran krom).
  Kloset/urinoir/wastafel digeser ke depan dari muka dinding (dulu separuh tertanam).
- `ToiletStalls_01` (`kit.ts`): deret 2 bilik 2,1 × 1,5 m dari dinding belakang (sekat laminasi, rel aluminium, pintu
  sedikit terbuka); posisinya di `Fitout.tsx` dipindah ke tengah tiap toilet (dulu separuh di lounge).
- Ruang server diberi lampu ruangan (`ROOM_LIGHTS` [7,5; −11], High kini 11 lampu) — dulu gelap total.

## 26. Cubicle tinggi abu, meja kerja, pintu, mesin minuman (Blender) + ruang nonton (2026-11-29)

- `props.py`: `cubicle_wall_2` / `cubicle_wall_1` / `cubicle_post` — sekat **1,65 m** (menutupi orang duduk; yang
  terlihat dari luar hanya label nama di atasnya), kain abu `#6c6f75`, rangka & tutup atas aluminium, kaki. Dipakai
  `CubicalWall_*`; `Divider_*` (prosedural) ikut abu/aluminium. `desk_work` (daun tebal, kaki panel, panel modesti, talang
  kabel, laci 3 susun berpegangan) untuk `Desk_04` (meja tiap agen & staf).
- `door_leaf` / `door_leaf_glass` (panel timbul, gagang tuas krom kedua sisi, 3 engsel, pelat tendang; 03 berkaca intip)
  untuk semua `Door_0N` (04 kini abu, bukan hijau). `vending` (etalase kaca berlampu, rak kaleng/botol, keypad, slot,
  lampu merek) untuk `VendingMachine*`.
- Meja manajer: globe & piala kotak diganti tanaman & tumpukan buku.
- Ruang game → ruang nonton: kursi kulit, meja kopi batu, karpet di depan sofa & TV, 2 rak buku (`Shelf_01`) di
  dinding utara (`FLOOR_DECOR` + `Office.tsx`).

## 27. Kusen pintu berprofil, daun pintu pas, dapur & fotokopi (2026-11-29)

- `props.py` `door_casing` / `door_casing_large`: kusen walnut — jamb menutup tebal dinding, list penahan daun,
  architrave membulat + bead di kedua muka, plint di kaki. `kit.ts` `wall()` memakainya untuk lubang pintu (dulu 3 balok
  krem); list lantai berhenti 8,5 cm dari lubang agar tidak bertumpuk dengan architrave.
- Daun pintu `door_leaf*` kini 1,058 × 2,176 m (= bukaan dalam kusen − celah 3 mm), engsel di `DOOR_OPEN[0] + 0,021`
  (`Office.tsx` `single`) → pintu penuh mengisi kusen, tidak ada celah 5 cm di atas / 2 cm di sisi.
- `kitchen_counter` / `kitchen_counter_sink` / `wall_cabinet`: kabinet 2 pintu bercelah + pegangan krom, plint, puncak
  batu gelap ber-overhang, bak cuci + keran; lemari gantung. `photocopier` (laci kertas, panel layar, kaca pindai);
  `Photocopier_02`/`Printer_0N` di meja diperkecil jadi printer laser.
- Dibuang: kotak biru `Container_01` di konter dapur, `Printer_3D_Toy_01`.

## 28. Lukisan galeri, tanpa troli kebersihan (2026-11-29)

- Poster & `WallDressing_*` (dulu persegi warna polos) → lukisan berbingkai: `props.py` `art_portrait` (0,6 × 0,8) /
  `art_landscape` (1,0 × 0,7) — bingkai kayu bertepi bulat, passe-partout, kanvas ber-UV; gambar dari
  `textures.ts` `artTexture(k)` (6 gaya redup: pegunungan senja, bidang warna, cakrawala laut, daun tropis, bukit
  berlapis, abstrak sapuan + tekstur kuas). Gaya & warna bingkai dipilih dari hash nama prop.
- Dihapus (`assets.tsx` `REMOVED`): troli kebersihan kuning, pel, sapu, ember, papan "lantai basah", semprotan,
  sertifikat, dinding foto karyawan, gambar anak (+ kotak tabrak `Janitor_Bucket_01` di `layout.ts`).
- Luar gedung belum diubah (ditunda pemilik).

## 29. Studio & jam dinding (2026-11-29)

- `props.py`: `tripod_camera` (tripod 3 kaki, kepala, kamera berlensa + jendela bidik, gagang) untuk `Camera_Tripod_*`;
  `softbox_light` (`Softbox_01`, baru: 2 lampu studio mengapit set); `wall_clock` (bingkai, 12 penanda, jarum
  jam/menit/detik) untuk `Clock_*` (dulu cakram polos).
- Studio dirapikan: green screen putih kedua yang terpasang melintang di tengah set, sekat lipat (2), kardus, dan
  gulungan kabel dihapus (`Office.tsx` `Studio`, `Fitout.tsx`).

## 30. Papan tulis, flip chart, TV, APAR, tempat sampah (2026-11-29)

`props.py`: `whiteboard_mobile` (bingkai aluminium, baki spidol + 3 spidol, 2 tiang, kaki T beroda) untuk
`Whiteboard_02`/`Darkboard_*`; `whiteboard_wall` untuk papan dinding (`Whiteboard_01`, `Blackboard_*`; papan gelap
diwarnai di kit); `flipchart` (easel kayu 3 kaki, kertas bergrafik `chartTexture`); `tv_wall` / `tv_rolling` (bezel
tipis, layar ber-UV, braket / tiang + alas beroda) untuk `TV_Wall_*` / `Rolling_TV_*`; `fire_extinguisher` (tabung
membulat, katup, tuas, selang, label) dan `waste_bin` (tabung meruncing berbibir) untuk `Fire_Extinguisher_*`,
`Bin_*`, `Trashbin_*`.

## 31. Luar gedung (2026-11-29)

`props.py`: `tree_round` (batang meruncing, 4 cabang, tajuk 18 gumpalan daun dua warna — icosphere bergeser acak,
shading halus) untuk `Tree_Round_*` (skala 0,75); `pine` (6 tingkat kerucut bergerigi terkulai) dipakai instanced mesh
`Pines` di `Office.tsx` (geometri diambil dari GLB per material `Leaf`/`Trunk`; tanpa GLB → 3 kerucut lama);
`lamp_post` (alas, tiang meruncing, lengan + penyangga, kepala lentera kaca bercahaya) untuk `LampPost_*`; `bench`
(5 bilah dudukan + 3 bilah sandaran kayu, rangka besi + sandaran tangan) untuk `Benchseat_*`/`Outdoor_Seat_*`;
`hedge` (gumpalan daun memanjang) untuk `Small_Hedge_*`. Helper `clump()` di `props.py`.

## 32. Kanopi pintu masuk & pergola teras (2026-11-29)

- `props.py` `entrance_canopy`: pelat tebal + fascia gelap, plafon bawah bilah kayu, 6 lampu sorot tanam (Glow) —
  menggantikan `WeatherCover_01` (dulu lempeng krem bergaris biru).
- `kit.ts` `Window_Awning_Slates_*` (atap teras barat): pergola — 2 balok gelap, bilah kayu melintang tiap 22 cm,
  2 tiang luar menapak lantai teras (dulu satu lempeng putih miring).

## 33. Lift, peneduh jendela, pot beton (2026-11-29)

- `props.py` `elevator_front`: portal stainless kedua sisi, kusen dalam, 2 daun pintu baja sikat bercelah tengah +
  garis panel, tombol panggil menyala, penunjuk lantai di atas. `kit.ts` `wall()` memakainya untuk lubang lift
  (dulu 2 lempeng abu + bingkai balok).
- `Window_Awning_*` (peneduh jendela luar): rangka aluminium gelap + bilah louver miring (dulu lempeng krem).
- `Concrete_Cube_*` (pintu masuk): pot beton bertepi miring berisi tanah + semak `plant_bush`.

## 34. Lampu plafon, AC, bollard, papan gabus (2026-11-29)

`props.py`: `downlight` (trim bulat + cincin krom + cahaya) untuk `Light_06/07`; `panel_light` (bingkai aluminium +
diffuser LED) untuk `Ceiling_Panel_Light_*`; `ac_cassette` (kisi tengah + 4 celah hembus) untuk `Ceiling_Aircon_*`;
`ac_split` (badan membulat, celah hembus berbilah, lampu indikator; dimajukan 23 cm dari dinding) untuk
`Aircon_*`/`AirVent_*`; `bollard` (tiang baja berkepala bulat + cincin cahaya) untuk `Pole_0N`; `corkboard`
(bingkai kayu, gabus, kertas & catatan berpaku warna) untuk `CorkBoard_*`.

## 35. Barang kecil meja & plafon (2026-11-29)

`props.py`: `desk_lamp` (alas bulat, 2 lengan bersendi, kap kerucut bercahaya; warna per varian) untuk
`Desklamp_*`/`DeskLamp_*`; `desk_phone` (badan miring, gagang, keypad, layar) untuk `Phone_Desk_*`/
`Phone_Conference_*`; `headphones` untuk `Headphones_*`/`Headset_*`; `security_camera` (pelat, lengan, badan peluru,
kap, lensa) untuk `Security_Camera_*`; `smoke_detector` untuk `Fire_Detector_*`/`Sprinkler`; `projector` (lensa,
kisi) untuk `Projector_0*` (versi plafon digantung 25 cm). Sebelumnya semua kotak kecil berwarna (`small()` SIZE).

## 36. Kardus & barang kecil meja (2026-11-29)

`props.py`: `cardboard_box` (tepi lembut, lakban tutup & sisi, garis lipatan) / `cardboard_open` (tutup terbuka) untuk
`CardboardBox_*`/`Box_*` (`*Stack*` = 2 kardus, atas diputar); `stapler`, `calculator` (layar + tombol), `router`
(antena, lampu status) untuk `Modem*`/`HDD*`, `speaker` (2 corong) untuk `Speaker*`, `pen_cup` (wadah + 6 pena warna)
untuk `Cup_Pens*`/`PencilCup*`. Barang meja lain yang sangat kecil (penghapus, flashdisk, dsb.) tetap kotak mini.

## 37. Dapur kecil, gelas, laptop, toilet, dokumen, layar proyektor (2026-11-29)

`props.py` (material baru `Coffee`):
- Dapur: `microwave` (pintu kaca, panel tombol, layar), `espresso` (`CoffeeMachine*`; group head, gagang, cangkir, wand),
  `coffee_drip` (`CoffeeMachine_Dripper*`, teko kaca berisi kopi — `*_Pot*` kosong agar tidak dobel), `kettle` (alas +
  badan baja, `Kettle_NN_Base` tetap kosong), `toaster`, `blender_jar` (`Blender_*`).
- Gelas: `mug` (`Cup_0*`/`Cup_Boss`/`Cup_Saucer`/`Mug*`, warna bervariasi), `cup_paper` / `cup_paper_open`
  (`Cup_Coffee*`/`Cup_Styrofoam`; `Cup_Red` = versi terbuka merah), `bottle`, `can` (`Can_*`/`EnergyDrink*`),
  `coffee_tray` (4 gelas kertas). Regex gelas generik kini `^Cup(?!_Pens)` agar `Cup_Pens` memakai `pen_cup`.
- `laptop` (`Laptop_*`, layar = `SKIN_SCREEN`), `paper_shredder`.
- Toilet (dinding, belakang di y=0): `hand_dryer` (`HandDryer_01` dinaikkan 1,15 m), `paper_towel`, `soap_dispenser`,
  `toilet_paper` (gulungan + lembar menjuntai).
- Dokumen: `folder_tray` (3 tingkat + kertas; `FolderTray*`/`PaperTray*`), `folder_holder` (box file miring + map),
  `paper_pile`.
- `projector_screen` (`ProjectorScreen_*`, gulungan + layar turun; `_Up` = gulungan saja, `_01` dinaikkan 0,9 m),
  `electric_panel` (`Wall_Electronics*`).

## 38. Cermin, rak dinding, server, kulkas mini, troli, barang kantor & dapur (2026-11-29)

`props.py` (material baru `Mirror`), hook di awal `furniture()` (`fhooks`) dan `small()` (`hooks`):
- `bathroom_mirror` (bingkai baja sudut membulat, pusat 1,55 m), rak dinding `shelf_wall_c` (`Shelf_Wall_01`, 3 tingkat
  di tengah pivot), `shelf_wall_3` (`_02`, 3 tingkat ke depan dari dinding), `shelf_wall_1` (`_03`, 1 papan + siku).
- Ruang server/gudang: `server_node` (bezel, ventilasi, LED), `ups_cabinet` (`Powerbox_01`; `PowerBox_02` =
  `electric_panel`), `utility_cart` (`Cart_0*`, 3 rak + roda), `mini_fridge`, `fluorescent` (`Light_Fluorescent*`).
- Kantor: `crt_monitor`, `ohp` (`OHP_01`, dulu kotak 0,6×0,8 m), `typewriter`, `fax_machine` (`FaxMachine*`/
  `Printer_Mini*`), `printer_3d`, `laptop_stand`, `desk_treadmill` (alas treadmill + meja berdiri 1,03 m — laptop di
  atasnya tidak lagi melayang), `fan_desk`, `briefcase`.
- Dapur: `knife_block` (`Knife_Holder*`), `pan` (`Pan_0*`), `chopping_board`, `milk_carton` (`Milk*`).

## 39. Survei semua ruangan: rak buku, lampu ruang, meja staf rapi (2026-11-29)

- Rak buku `Shelf_01..07` → `bookcase(n)` di `props.py` (`shelf_N`, ukuran & tinggi level = `SHELF_SPEC` lama sehingga
  isi rak di `Furniture.tsx` tetap duduk di papan): samping, papan, panel belakang masuk, papan atas; rak berlevel
  pertama > 0,1 m dapat lemari pintu + gagang, `Shelf_07` dapat sekat bilik. Ganjil = putih, genap = kayu.
- `drafting_table` (`Table_Drafting*`), `coat_rack` (`CoatRack*`), `mic_stand` (`Microphone_01/02`), `mic_desk`
  (`Microphone_03`; dulu tiang 1,4 m berdiri di atas meja).
- `OfficeScene.tsx` `ROOM_LIGHTS`: + Cyber Security `[25,-10]` (dulu tanpa lampu ruang → gelap) dan 2 titik koridor.
- `Furniture.tsx` `StaffDesk`: barang meja 8 → 2, hanya barang model Blender (kalkulator, baki, gelas, headphone,
  wadah pena, botol, stapler, kipas, kaleng, speaker); figurin, camilan, kabel/stopkontak/footrest kolong meja, kalender
  melayang di sekat dihapus; tas laptop di kolong 1 dari 3 meja.
- Dihapus: kertas berserakan di lantai workspace (`Office.tsx`); `REMOVED` (`assets.tsx`) + `Rubbish_`, `Paper_Plane`,
  `Snack_`, `Donut`, `Sandwich`, `Pills_`, `Inhaler`, `Mints_`, `Lunchbox`.

## 40. Game room: biliar realistis (2026-11-29)

- Tengah game room yang kosong diisi set biliar dari model Blender sendiri (`tools/office-new/blender/props.py`):
  - `pool_table`: meja 7 kaki, 2.4 × 1.36 m, kain hijau `Felt` (PBR fabric), rel kayu gelap dengan titik intan, 6 lubang dengan kantong kulit, kaki bubut, 15 bola tersusun segitiga + bola putih, dan stik di atas kain.
  - `pool_lamp`: lampu gantung berbilah 1.5 m dengan 3 kap hijau. Titik asalnya di plafon (`WALL_H`).
  - `cue_rack`: rak 5 stik di dinding timur.
- Nama prop: `Billiard_Table_01`, `Billiard_Lamp_01` dan `Billiard_CueRack_01`, di-hook di `furniture()` (`scene/fallback/kit.ts`). Prop lama `PoolTable_*`/`PoolBall_*` tetap ada di `REMOVED`.
- Posisi: `BILLIARD = { x: 16.0, z: -8.2 }` di `world/layout.ts`, dengan collider 2.4 × 1.36.
- Material model baru: `Felt` dan `Purple` (ada di `ModelMat` dan `MODEL_DEFAULT`, serta di `COL` pada `lib.py`).

## 41. Survei ulang semua ruangan; lounge diisi meja komunal (2026-11-29)

- Sudah dicek satu per satu: rapat, manajer, studio, server (lorong rak), game room, Cyber Security, dapur, resepsionis, lounge, toilet, workspace, koridor. Semuanya sudah rapi, kecuali bagian tengah lounge yang kosong sejak biliar/foosball lama dihapus.
- Lounge diisi meja komunal dari model Blender `communal_table` (`props.py`): daun kayu solid 2.8 × 1.0 m, kaki sled baja hitam, stopkontak tanam di tengah.
  - Nama prop `Table_Communal_01` (hook di `furniture()`), diletakkan di `COMMUNAL = { x: -5.0, z: 4.5 }` (`world/layout.ts`) dengan collider.
  - 6 kursi cangkang `Chair_07`, 2 lampu gantung `Light_01`, serta laptop, gelas kopi dan notes di atas meja.
- Dihapus: pot tanaman tumpah `Pot_Spilled_01` di lantai lounge (`Fitout.tsx`).

## 42. Audit penuh: semua prop kini model Blender (2026-11-29)

- Audit dilakukan dengan menandai sementara setiap prop yang dirender `fallbackProp` tanpa `kitModel`. Hasil awal: 249 prop prosedural. Sekarang tinggal:
  - cangkang bangunan `SM_Bld_*` (dinding, lantai, plafon, jendela, pilar), yaitu struktur bertekstur;
  - papan tanda teks `Sign_*`;
  - 3 slot yang memang sengaja kosong: `Fish_*` (ikan sudah ada di model akuarium), `Kettle_*_Base` (alas sudah ada di model ketel), dan teko `CoffeeMachine_Dripper_*_Pot`.
- Model baru di `props.py` (`build_batch5`). Hook-nya ada di `furniture()` (`kit.ts`) supaya didahulukan sebelum kotak generik di `small()`.
  - Instalasi:
    - Prop `Ducting_01` (duct spiral bulat, `dr_*`), `Ducting_02` (duct persegi, `ds_*`) dan `Pipe_01` (`pp_*`) memakai varian `long`/`short`/`tee`/`cross`/`elbow`/`vent`/`cap`.
    - Duct bulat digantung dengan batang ulir, kecuali varian `_free` yang tergeletak di halaman (`Curve*`/`Cross`).
    - `CableTray_01` menjadi tray tangga berisi kabel (`tray_*`). `Cable_End` berupa kabel yang turun.
  - Luar gedung: tabung gas, rak sepeda, pipa talang + kepala talang, palet kayu.
  - Dinding:
    - pembaca kartu, keypad, alarm kebakaran tarik, tombol lift, stopkontak, sakelar, kotak lantai;
    - bentuk pelatnya: belakang sedikit masuk dinding, menonjol ke depan (+z).
  - Ruang dan furnitur: green screen (rangka tripod, kain melandai ke lantai), bilik toilet, partisi lantai `Divider_*`, alas plinth patung, karpet `Rug_*`/`Lobby_Rug`/`Lobby_Mat` (alas tebal + pita tepi, rumbai).
  - Meja, dapur dan alat tulis:
    - tablet gambar, pen display, stylus;
    - botol whisky + gelas, mangkuk buah, tumpukan piring, tempat tisu, gulungan tisu dapur;
    - papan nama, bingkai foto, clipboard, map, majalah, buku telepon, legal pad, sticky note, pena, pensil, kertas, alas mouse, tutup gelas;
    - pelubang kertas, pemotong kertas (guillotine/trimmer), flash disk, kabel LAN, gulungan kabel, kabel dinding, kipas USB.
- Material model baru: `Chroma` dan `Amber`.
- `LaptopStand_*` sebelumnya tertangkap `/^Laptop/` prosedural; sekarang `/^Laptop(?!Stand)/`.
- Dihapus karena kesan mainan atau berantakan (`REMOVED` di `assets.tsx`):
  - pistol mainan `SM_Wep_*`, konsol, joystick, kue ulang tahun;
  - penyedot debu (beserta collider di `layout.ts`), tanda "Out of order", telepon putar, kapak darurat;
  - CD/DVD/VCR/VHS.

## 43. Overview: pilihan ruangan berjajar + sorot ruangan saat hover; langkah kaki pemain kembali (2026-11-29)

- Top bar mode Overview (`ui/TopBar.tsx`):
  - Dropdown "Rooms" (komponen `Menu`, kini dihapus) diganti deretan tombol langsung: Whole building, Workspace, Meeting room, Manager office, Lounge, Kitchen, Cyber Security.
  - Tombol yang aktif disorot. Di layar sempit deretan ini bisa digeser horizontal (`no-scrollbar`).
- `scene/RoomHover.tsx` (hanya mode Overview, dipasang di `OfficeScene`):
  - Kursor di-raycast ke bidang lantai, lalu `roomAt` menentukan ruangan di bawahnya.
  - Ruangan itu diberi lantai biru tipis, garis tepi di lantai dan di atas dinding (terlihat dari atas), serta label namanya.
  - Ruangan yang punya preset kamera (`ROOM_PRESET`: Workspace, Meeting, Manager, Lounge, Kitchen, Cyber Security) menampilkan "Click to view"; klik memindahkan kamera ke sana. Klik pada agen tetap memilih agen dan kamera tidak pindah.
- Bug langkah kaki: langkah pemain sendiri berada tepat di posisi pendengar (`sfx.setListener` = posisi pemain), sehingga pan kiri/kanan di `voice()` (`scene/sfx.ts`) membagi dengan jarak datar 0. Hasilnya NaN, `AudioParam` melempar error di `useFrame`, dan langkah pemain senyap. Sekarang pan bernilai 0 bila jarak datar di bawah 5 cm.

## 44. Lampu ruangan selalu menyala; workspace dirapikan (2026-11-29)

- (Diganti §46: semua lampu kini selalu menyala sungguhan, `FarGlow` dihapus.) Bug "dari jauh lampu mati, saat didekati baru hidup":
  - Penyebab: `ROOM_LIGHTS` bertambah menjadi 14 (server, Cyber Security, koridor ×2, §39), padahal kolam lampu High hanya 11. Akibatnya semua level memakai `NearestLights`, dan lampu ruangan yang jauh dipadamkan.
  - High: `Q.lights` 16 (`scene/quality.ts`), jadi semua lampu ruangan asli selalu menyala.
  - Low/Medium: kolam lampu terdekat tetap dipakai (hemat GPU). Ruangan yang lampu aslinya sedang padam diberi `FarGlow` (`OfficeScene.tsx`): genangan cahaya hangat di lantai berupa tekstur radial dengan blending aditif, dipotong ke batas ruangannya.
  - Glow memudar persis saat lampu asli ruangan itu menyala (array `LIT` yang ditulis `NearestLights`), sehingga cahaya tidak pernah dobel.
- Workspace (`Office.tsx` `Workspace`, `Fitout.tsx` `WORKSPACE`, `layout.ts`, `Furniture.tsx`):
  - Dihapus:
    - lemari putih `Cabinets_*` di dinding timur beserta printer, fax dan baki di atasnya;
    - rak suplai `Shelf_03` beserta kardusnya;
    - kardus dan tas di lantai;
    - deret stasiun paling belakang: pojok kopi, meja treadmill, stasiun cetak `Desk_05`, fotokopi, penghancur kertas, sekat `Divider_*`/`CubicalWall_Tall_*`. Lorong di belakangnya dulu sempit.
  - Collider meja-meja tersebut di `layout.ts` ikut dihapus.
  - Meja staf kosong (`StaffDesk empty`) tidak lagi berisi kardus dan tas di lantai.
  - Yang tersisa: 3 baris cubicle, water cooler, papan proyek.

## 45. Tanpa tembok tak terlihat; semua ruangan bisa diklik di overview (2026-11-29)

- Bug "jalan tertahan objek tak terlihat" di belakang workspace:
  - Penyebab: kotak tabrakan manual di `OBSTACLES` (`world/layout.ts`) tidak ikut hilang saat prop-nya dihapus (§44).
  - Kotak sisa yang dihapus: fotokopi (16.5, 12.8), treadmill, kursi stasiun cetak, 3 sekat, dan "lounge arcade" (-9.33, 5.2), yang mesinnya sudah dihapus sejak 2026-11-28.
  - Aturan: menghapus prop yang punya kotak manual berarti menghapus kotaknya juga (komentar `PENTING` di `OBSTACLES`). Prop lantai yang cocok `SOLID` mendaftarkan kotaknya sendiri saat tampil (`world/solids.ts`), jadi tidak pernah tertinggal.
  - Cek cepat: `OBSTACLES` di area belakang workspace kini hanya 2 pot tanaman sudut. Uji jalan x 4 → 18 di z 13.5 lolos dua arah.
- Overview: semua 13 ruangan bisa diklik dan dipilih di top bar.
  - `CameraPreset` (`store/useOffice.ts`) ditambah `studio`, `server`, `game`, `reception`, `restroom`, `corridor`, dengan kamera di `PRESETS` (`CameraDirector.tsx`).
  - Kamera Reception dibuat curam agar kanopi pintu masuk tidak menutupi.
  - `ROOM_PRESET` (`RoomHover.tsx`) memetakan setiap `ROOMS.id`. Dalam mode dev, ada peringatan console bila ruangan baru belum punya preset.

## 46. Semua lampu ruangan selalu menyala di semua level grafis (2026-11-29)

- Keluhan: lampu masih "baru hidup" saat didatangi. Di Low/Medium (Auto bisa memilihnya), hanya 4–6 lampu terdekat kamera yang menyala sungguhan; ruangan lain hanya mendapat `FarGlow` (§44), yaitu pancaran palsu di lantai.
- Keputusan pemilik: lampu harus sudah hidup walau tidak dilihat.
  - `NearestLights`, `FarGlow`, `LIGHT_POOL` dan `Q.lights` dihapus. `OfficeScene` selalu menggambar semua `ROOM_LIGHTS` (14) sebagai point light; ditambah lampu teras resepsionis dan lampu SOC, totalnya 16.
  - Jumlahnya tetap, jadi shader tidak dikompilasi ulang.
  - Jangan kembalikan pemilihan lampu berdasarkan jarak atau arah kamera.
- Petunjuk Graphics di menu (`TopBar.tsx`) tidak lagi menyebut jumlah lampu.
- Dicek di level Low: 16/16 lampu menyala dengan intensitas > 0 saat pemain berada di ujung barat koridor.

## 47. Kantor ramping + ruang meeting yang bisa dipakai (2026-11-29)

Keputusan pemilik: hanya ruangan yang berguna; ruang meeting lebih besar, bersih, whiteboard & TV bisa ditulis (simpan
permanen), tombol panggil AI khusus di ruang meeting.

### Tata ruang (13 → 10 area: 8 ruangan + koridor + toilet)
- Dihapus: Studio, Server room, Game room, ruangan Kitchen.
- **Meeting room** `x −20..−2,5` (17,5 × 10 m): gabungan meeting + kantor manajer lama.
  - Depan kaca dengan pintu ganda di tengah.
  - Meja `Table_Meeting_Long_01` (Blender `meeting_table_long`, 7,2 × 1,7 m, kaki panel, tanpa tiang) dan 12 kursi (`MEETING_SEATS`, 0–4 kursi agen).
  - Lantai bersih: OHP, proyektor, layar berkaki, flipchart, stopkontak lantai dan camilan dihapus.
- **Manager office** `x −2,5..5` (bekas studio).
  - Isi kantor lama digambar dalam grup bergeser `MANAGER_DX = 7,5`. Itu berlaku untuk `ManagerOffice`, daftar `MANAGER` di Fitout, dekor lantai, dan kotak sofa.
  - `DESKS.manager = (1,25, −11,2)`.
- **Pantry** `x 5..20` (bekas server + game room).
  - Isi dapur lama diputar −90° dengan `PANTRY_XFORM`: lama (x, z) → (10 − z, x + 5).
  - Konter ada di dinding utara (bagian jendela 5..12,5 jadi solid). `COFFEE_SPOTS` dan kotak tabrak ikut dihitung dengan `toPantry`/`pantryBox`.
  - Sisi timur pantry: sofa, TV, biliar.
- **Reception** `z −2,5..15`: dapur lama jadi lobi belakang dengan ruang tunggu (sofa, 2 kursi kulit, meja, tanaman). Dinding logo `z = 5` tetap ada; ujung timurnya kini terbuka.
- Ikut diperbarui: `ROOM_LIGHTS`, `CameraPreset`/`PRESETS`, tombol top bar, `ROOM_PRESET` (hover-klik), dan shot kamera (`pantry` menggantikan kitchen/game/server/studio).

### Whiteboard & TV (permanen per office) — diganti §48: TV dihapus, whiteboard pindah ke dinding timur
- **Whiteboard:** dinding utara meeting (`MEETING_BOARD`).
  - Klik di overview atau E di walk-in membuka `ui/meeting/BoardEditor.tsx`: **Excalidraw** 0.18 (MIT), dimuat lazy sebagai chunk terpisah. Font Excalidraw diambil dari CDN bawaannya.
  - Simpan berisi elemen dan pratinjau WebP 1024 × 455, yang tampil di papan 3D (`scene/MeetingBoards.tsx`).
- **TV:** dinding timur meeting (`MEETING_TV`).
  - Menampilkan agenda dan catatan (`ui/meeting/NotesEditor.tsx`; baris "- " jadi butir), judul proyek, dan jumlah orang di ruangan.
- **Penyimpanan:** `store/meetingBoard.ts`.
  - Live (login + sumber bukan demo): backend `GET/PUT /api/v1/office/meeting-board/:key` (`whiteboard` | `notes`), per office aktif. SSE `meeting-board.updated` memperbarui papan anggota lain (`BackendAdapter`).
  - Demo: localStorage.
- **Backend:** modul `backend/src/office/meeting-board/`, model `MeetingBoard` (`prisma/schema/meeting.prisma`), dengan batas isi 1,5 MB.
  - Migrasi **aditif** `20261129120000_meeting_board` (CREATE TABLE IF NOT EXISTS + index) diterapkan `prisma migrate deploy` saat `./deploy.sh be`.
- **Keyboard:** saat editor terbuka, pintasan global (H, V, E, WASD, Esc, dock) diam (`boardEditing()`) supaya tombolnya dipakai editor.

### Panggil AI (seperti "Kumpulkan" di office lama)
- `ui/meeting/SummonPanel.tsx` hanya muncul saat pemain berada di ruang meeting dalam mode Walk-in.
  - Isinya: "Call everyone" / "Dismiss all", lalu per agen tombol Call / Dismiss dan Chat. **G** = panggil semua ↔ bubarkan.
- `store/summon.ts`: agen yang dipanggil mendapat tempat tetap selama dipanggil.
  - Agen duduk di kursi meeting kosong terdekat dari pemain. Kursi agen yang dijadwalkan rapat, agen lain yang dipanggil, dan kursi pemain dilewati.
  - Bila kursi habis, agen berdiri di `MEETING_STAND` menghadap pemain.
  - `Agents.tsx` memakai tempat ini di atas tempat dari sumber data. Bubarkan = kembali ke tempat semula.
  - Hanya tampilan di kantor; pekerjaan agen di backend tetap jalan.

## 48. Ruang meeting modern: smart whiteboard tanpa lag, kaca cermin satu arah, aksen biru (2026-11-29)

- **Lag whiteboard:**
  - Penyebab: saat editor Excalidraw layar penuh terbuka, scene 3D (lampu, bloom, bayangan) tetap dirender di belakangnya.
  - Kini `OfficeScene` memakai `frameloop='never'` selama `modal === 'meetingBoard'`. Terukur 0 render selama editor terbuka; render jalan lagi saat editor ditutup.
  - Editor tidak lagi memakai state React per perubahan. Penanda "belum disimpan" dihitung dari `getSceneVersion` pada ref.
- **TV dihapus** (`NotesEditor` dan modal `meetingNotes` ikut dihapus).
  - **Smart whiteboard** kini ada di posisi bekas TV: dinding timur, ujung meja (`MEETING_BOARD`: x −2,66, z −10, 4,0 × 2,0 m).
  - Layar tipis berbingkai hitam, pendar LED biru di dinding belakangnya, lampu status. Saat kosong tampil grid + "SMART WHITEBOARD".
  - Pratinjau 1280 × 640.
  - Store `meetingBoard.ts` hanya menyimpan `whiteboard`. Key `notes` di backend tetap ada tapi tidak dipakai.
- **Kaca depan meeting = cermin satu arah** (`scene/mirrorGlass.tsx`):
  - Semua panel kaca dan pintu kaca (tanpa tirai) memakai satu material bersama `MIRROR_GLASS`, lewat prop `glass` pada `Prop` yang mengganti material bernama `Glass`.
  - `MirrorGlassController` menukar sifat material saat kamera masuk/keluar ruang meeting:
    - di luar: logam mengilap, memantulkan HDRI, hampir opak;
    - di dalam: kaca bening.
  - Tanpa kompilasi ulang shader.
  - Depan meeting kini: `glass ×3, glassdoor, glass ×3`.
- **Modern, bukan kantor klasik:**
  - Lantai batu gelap poles (`Floor_Stone` palet 04), dinding arang polos (`blank`/04), plafon `Ceiling_01`.
  - Meja putih matte berkaki panel hitam.
  - Lampu gantung **linear LED** (Blender `led_linear`, prop `Light_Linear_01`) ×2 di atas meja.
  - Lampu ruang putih netral (`ROOM_LIGHTS` kini punya warna opsional) + satu cahaya aksen biru (selalu menyala).
  - Garis **LED biru** di tepi plafon tiga dinding dan di bawah meja (memancar, ikut bloom).
  - Dihapus: jam, karpet, rak sideboard, rak dinding.

## 49. Kaca meeting opak tanpa pantulan; ruang lebih gelap, neon biru lebih banyak (2026-11-29)

- **Kaca dari luar** (`mirrorGlass.tsx`):
  - Dulu: memantulkan HDRI, sehingga tampak "gedung lain" yang aneh, dan isi ruangan masih terlihat.
  - Kini: kaca gelap berkilap yang **opak** (opacity 1, `envMapIntensity 0`, warna `#10141b`). Kilapnya hanya dari lampu sekitar, isi ruangan tidak terlihat, dan tidak ada pantulan lingkungan.
  - Dari dalam ruangan tetap bening.
- **Ruang meeting lebih gelap:**
  - Lampu ruang putih netral diredupkan (2 × 7), plafon gelap `Ceiling_03` (`#15161a`).
  - Lampu linear LED putih lebih terang (ei 3,2).
  - Dua cahaya neon biru `#2f66ff` (16) menggantikan satu cahaya biru.
- **Neon biru** (`BlueLed`, 3 cm, memancar → bloom):
  - tepi plafon 4 sisi;
  - list lantai 3 dinding;
  - 2 garis plafon sejajar meja;
  - garis tegak di sisi jendela dinding utara dan mengapit whiteboard;
  - 2 garis bawah meja.
- (2026-11-29) Tiga pemadam api `Fire_Extinguisher_01` di koridor dekat pintu dihapus atas permintaan pemilik (`Corridor()` di `Office.tsx`). Pemadam ini tidak punya kotak tabrak manual, jadi tidak ada collider yang tertinggal.

## 50. Mulai langsung di dalam ruangan + lebih ringan tanpa mengubah grafis (2026-11-30)

- **Masuk website dalam mode Walk-in:**
  - Dulu kamera mulai dari pandangan atas gedung lalu terbang turun selama ±1,3 dtk. Sepanjang transisi itu seluruh gedung tergambar, sehingga terasa berat dan kadang lag.
  - Kini `CameraDirector` langsung menempatkan kamera di posisi pemain (posisi terakhir yang tersimpan) sejak frame pertama (`firstLife` + `snapFrames`). Terukur: kamera setinggi mata 1,62 m sejak frame pertama.
  - Transisi terbang saat pindah mode secara manual tetap ada.
- **Lebih ringan, grafis sama:**
  - `scene/frameDriver.tsx` → `FrameDriver`:
    - Canvas memakai `frameloop="never"` dan dipacu sendiri maksimal **60 fps**.
    - Layar 120/144/165 Hz (umum di laptop Windows) dulu menggambar office 2–3× lebih sering tanpa beda yang terlihat. Penjadwalannya berbasis waktu frame berikutnya: uji simulasi 60–240 Hz → 60 fps.
    - Perangkat yang lebih lambat tetap menggambar setiap frame yang sempat.
    - Nonaktif saat editor whiteboard terbuka, di Agent HQ, dan saat merekam (`RENDER` memakai `advance` sendiri).
  - `Precompile`: `gl.compileAsync(scene, camera)` 1,2 dtk setelah mount dan setiap ganti mode. Semua shader dikompilasi di awal (paralel bila didukung), jadi tidak patah-patah saat material pertama kali terlihat.
  - `powerPreference: 'high-performance'`: laptop Windows dengan dua GPU memakai GPU utama, bukan GPU Intel bawaan.

## 51. Ruang meeting mengikuti foto referensi pemilik (2026-11-30)

Rujukannya foto ruang rapat gelap dengan neon biru. Tiga balok putih yang tergeletak di foto sengaja tidak dibuat, sesuai permintaan.
- **Dinding hitam:**
  - Palet baru `'05'` (`#131418`, `WALL` di `kit.ts`; tipe `Pal`/`Palette`).
  - Dinding timur sisi meeting dilapis panel hitam, karena muka dinding mengikuti warna kantor manajer di baliknya.
  - Dinding barat ruang meeting kini **solid**; dulu dua jendela lebar.
- **Lantai batu gelap mengilap** (`Floor_Stone` palet 05, `#202228`). **Plafon hitam halus** (`Ceiling_03` → material polos `#0f1013`, tanpa tekstur plester).
- **Bingkai panel neon biru** seperti di foto:
  - tepi plafon 4 sisi;
  - list lantai 4 sisi (termasuk sepanjang kaca);
  - garis atas panel setinggi 2,5 m di dinding barat dan utara;
  - garis tegak pembagi panel di dinding barat (z −12,5 / −7,5), di sisi jendela utara, dan mengapit whiteboard.
- **Meja:**
  - Cahaya **hangat** di bawah daun meja di keempat sisi (dulu biru), plus lampu hangat redup di bawah meja yang memantul di lantai.
  - 3 tanaman kecil di atas meja.
- **Kursi hitam** (`Chair_05`).
- **Whiteboard:** bingkai **sudut membulat** (`RoundedBox`) dengan pendar biru.
- Dua lampu biru diturunkan ke ketinggian 1,5 m, supaya cahayanya mengenai dinding dan tidak meninggalkan noda di plafon.

## 52. Pantulan lantai ruang meeting yang nyata (2026-11-30)

- Dulu "kilap" lantai hanya kilau titik lampu (specular point light) berbentuk oval terang, tanpa pantulan benda. Hasilnya tidak tampak nyata dibanding foto referensi.
- `scene/MeetingFloor.tsx`: bidang lantai seluas ruang meeting memakai `MeshReflectorMaterial` (drei).
  - Ruangan digambar sekali lagi dari kamera cermin, lalu diburamkan berdasarkan kedalaman. Neon biru, meja, kursi, lampu sorot dan whiteboard terlihat terbalik di lantai dan memudar menjauh, seperti ubin poles.
  - Ubin gelap 1,25 m dengan nat tipis (tekstur kanvas).
  - Kekasaran tinggi (0,92): bercak oval palsu hilang; kilap datang dari pantulan.
  - Pengaturan: `mixStrength 10`, `blur [180, 40]`, `mirror 1`.
- **Biaya:** hanya dipasang saat kamera berada di dalam ruang meeting dan grafis Medium/High.
  - Resolusi pantulan: High 1024, Medium 512.
  - Di luar ruangan dan di grafis Low tidak ada biaya tambahan.
  - Program shader di-cache Three.js, jadi masuk ruangan lagi tidak mengompilasi ulang.

## 53. Kursi rapat Blender, semua kursi bisa diduduki, kursi pemain dijaga, diskusi grup (2026-11-30)

- **Kursi rapat eksekutif Blender** `chair_conference` (`props.py`, prop `Chair_Conference_01`), 12 buah di ruang meeting. Bagian-bagiannya:
  - kaki bintang aluminium poles yang meruncing, roda berkap, gas lift, mekanisme tilt;
  - dudukan kulit tebal bertepi membulat;
  - sandaran **jaring melengkung** dalam rangka aluminium, penyangga lumbar;
  - sandaran lengan lengkung dengan bantal.
- **Semua 12 kursi bisa diduduki:**
  - Interactable `meeting-seat-0..11` dengan prompt "Press E · Sit at the meeting table".
  - Kursi yang sedang diduduki agen (badan agen < 0,45 m) dilewati: prompt tidak muncul dan E tidak bisa dipakai (`seatTaken` di `Player.tsx`).
- **Kursi pemain tidak pernah ditempati agen** (`store/summon.ts`):
  - `setPlayerSeat` dipanggil saat pemain duduk/berdiri. Agen yang dipanggil ke kursi itu dipindah ke kursi bebas terdekat lain, atau berdiri bila kursi habis.
  - Agen yang dijadwalkan rapat oleh sumber data memakai `meetingSpotFor` (kursi sendiri, kecuali sedang diduduki pemain).
  - `Agents.tsx` ikut render ulang saat kursi pemain berubah.
  - Diuji: agen dipanggil saat pemain berdiri lalu pemain duduk di kursi #9; agen yang tadinya menuju kursi #9 dipindah.
- **Diskusi grup** (`store/meetingChat.ts`, `ui/meeting/MeetingChat.tsx`):
  - Kolom "Discussion" muncul di ruang meeting begitu ada agen yang dipanggil.
  - Satu pesan dikirim ke semua yang hadir; mereka menjawab bergiliran lewat `adapter.ask` (demo: simulasi; live: AI agen).
  - Menyebut nama ("Leo, …") membuat hanya agen itu yang menjawab.
  - Pesan masuk kanal tim `inMeeting` (terlihat juga di Comms). Chat per agen (tombol Chat) tetap ada.

## 54. Diskusi hanya agen relevan; kaca luar hitam mengilap opak; meja walnut (2026-11-30)

- **Siapa yang menjawab diskusi** (`core/meetingRouting.ts`, dipakai `store/meetingChat.ts`). Aturannya berurutan:
  1. menyebut nama → hanya agen itu;
  2. "semua", "kalian", "everyone" → semua yang hadir;
  3. kata kunci topik (Indonesia + Inggris, termasuk bentuk berimbuhan: dites, dicek, dideploy, …) per peran → agen dengan skor ≥ 50% skor teratas:
     - manajer: jadwal, prioritas, tugas, rilis;
     - riset: data, pasar, analisis;
     - developer: kode, API, deploy, error;
     - desainer: UI, warna, mockup;
     - QA: tes, bug, verifikasi;
  4. tanpa topik (sapaan) → satu koordinator (manajer).
  - Diuji, contoh:
    - "API login error" → Max;
    - "warna tombol landing" → Mia;
    - "sudah di-deploy, sudah dites?" → Max + Sam;
    - "deadline rilis" → Olivia;
    - "Hai" → Olivia;
    - "Halo semuanya" → semua.
- **Kaca meeting dari luar** (`mirrorGlass.tsx`):
  - Kini **hitam mengilap**: memantulkan kilau lampu sekitar, ditambah guratan glare diagonal halus (emissiveMap redup) di tiap panel, tetap tanpa pantulan HDRI.
  - **Bug "dari samping masih terlihat bayangan isi ruangan"**: penyebabnya kaca transparan yang tidak menulis depth, sehingga benda transparan/aditif di dalam (mis. pendar whiteboard) tergambar di atasnya. Kini dari luar kaca **opak dan menulis depth** (`transparent=false`, `depthWrite=true`); dari dalam kembali bening.
- **Meja rapat** Blender baru `meeting_table_walnut` (prop `Table_Meeting_Walnut_01`):
  - daun walnut 5 cm dengan bawah tepi miring;
  - list aluminium tipis mengelilingi daun;
  - dasar pedestal hitam pejal yang menjorok ke dalam;
  - 2 kotak kabel tanam.
  - Garis cahaya hangat di bawah daun meja digeser ke dalam di keempat sisi.
  - Dulu daun meja putih, terlalu silau.

## 55. Kursi rapat lebih empuk, tanpa bagian putih (2026-11-30)

- `chair_conference` (Blender) diganti:
  - **sandaran kulit tebal berlapis busa** (permukaan melengkung tebal 7,5 cm, subdivisi 2) dengan bantal lumbar menonjol dan 3 jahitan kanal;
  - **dudukan dua lapis busa** bertepi sangat membulat;
  - sandaran lengan berbantal kulit.
- Rangka, tiang dan kaki bintang kini **grafit gelap** (`Metal #2b2d32`). Dulu chrome/aluminium poles tampak putih menyilaukan di ruangan gelap.
- Tim AI di Office Baru: **5 kursi agen** (manager, research, developer, designer, qa).
  - Demo: Olivia, Leo, Max, Mia, Sam.
  - Live: `seatTeam` (`BackendAdapter`) memilih maksimal 5 AI kantor yang paling cocok dengan peran tiap kursi. AI lain tetap tercatat di backend/roster tapi tidak tampil sebagai figur.
  - Panel Meeting hanya mendaftar kursi yang terisi (`vacant` dilewati).

## 56. Garis kursi dihapus; tepi beton taman tidak menembus gedung (2026-11-30)

- `chair_conference`: 3 garis jahitan sandaran dihapus. Garisnya menonjol keluar dari permukaan sandaran yang melengkung.
- **Bug bedeng taman** (`GardenBed`, `Fitout.tsx`):
  - Sisi panjang tepi beton dipasang membentang 5 m ke +x, padahal rumputnya hanya 2,5 m. Akibatnya bedeng barat (x −22,95) menembus dinding barat ±2 m ke dalam ruang meeting.
  - Kini 6 potong tepi (2 sisi pendek di rot 0, 4 sisi panjang di rot π/2) tepat mengelilingi bedeng 2,5 × 5 m.
  - Potongan sudut yang bertumpuk dihapus.
- Kanopi jendela di dinding barat ruang meeting (z −15 dan −10, plus sudutnya) dihapus, karena dinding itu sudah solid tanpa jendela (§51).

## 57. Pemindai kedip (pink) permanen + perbaikan kedip sudut plafon (2026-11-30)

### Alat uji: `frontend/src/office-new/dev/zscan.ts`
- Aktif di dev lokal, atau di server mana pun dengan **`?zscan`** di URL (mis. `https://office.musyan.my.id/office-new/?zscan`). `__r3f` ikut dibuka dalam mode itu.
- **Cara kerja:** scene digambar 6× dengan near/far kamera sedikit digeser. Piksel yang warnanya berubah antar-gambar = dua permukaan bertumpuk (z-fighting/kedip). Area itu diberi **lapisan pink** di atas layar.
- Perintah di console browser:
  - `await __zscan.scan()` → pindai tampilan sekarang; mengembalikan `{ hot, blocks }` dan menampilkan pink.
  - `__zscan.ident(10)` → 10 area terpanas: titik dunia, permukaan terdepan, permukaan sebidang (< 2 cm), dan jarak ke permukaan berikutnya.
  - `await __zscan.sweep()` → pindai **semua** tampilan: 10 preset kamera Overview, lalu Walk-in di 4 sudut tiap ruangan sambil menatap sudut plafon. Mengembalikan daftar tampilan yang berkedip beserta penyebabnya. Butuh ±20 dtk.
  - `__zscan.clear()` → hapus lapisan pink.
- Patokan "bersih": `blocks` 0. Sisa kecil berupa kaca bening/pintu kaca yang dilihat menembus (jarak ≥ 1 cm) bukan permukaan bertumpuk.

### Hasil pindai & perbaikan
Sebelum perbaikan: 27 dari 50 tampilan berkedip. Sesudah: 10 tampilan kecil (14–141 px), semuanya kaca bening dilihat menembus; tidak ada lagi di sudut plafon.
- **Sudut atas tiap ruangan** (keluhan utama): tutup parapet `Roof_Side_*` duduk tepat di y 3,0 (sama dengan plafon) dan menjorok 3 cm ke dalam ruangan.
  - Kini `CAP_Y = 3,012`.
  - Potongan sudut 8 mm lebih tinggi lagi, supaya puncaknya tidak sebidang dengan tutup di sampingnya.
- **Pertemuan dinding T** (`Office.tsx`, `trimFor`):
  - Dinding dalam dimundurkan 1,2 cm di ujung jalurnya, sehingga ujungnya tersembunyi di dalam tebal dinding yang ditemui.
  - Puncaknya dibuat sedikit lebih tinggi: dinding sepanjang z ×1,0005, sepanjang x ×1,001.
  - Keliling luar tidak diubah.
- **Karpet:** bidang tengah karpet Blender kini 3 mm lebih tebal dari pita tepinya (dulu selisih 0,5 mm). `Rug_04` di pantry dinaikkan di atas karpet lobi.
- **Pintu kaca:** daun pintu 2 mm di dalam kusen dan 6 mm di atas lantai.
- **Bayangan kontak:** tidak lagi dipasang pada instalasi gantung/dinding (ducting, pipa, tray, talang, lampu, papan nama, stopkontak, …).
- **Lain-lain:**
  - Air akuarium kini tidak transparan; akuarium digeser 5 cm dari dinding kaca.
  - Papan logo di atas whiteboard koridor dijauhkan 3 cm.

## 58. Lag di layar Retina/4K: lampu titik & MSAA (2026-11-30)

Keluhan: Office Baru tetap berat, juga di Mac mini. Hasil ukur (build produksi, kanvas 3840×2160 = layar 4K/Retina penuh pada High):

- **Bukan jumlah model Blender/segitiga.**
  - Sekitar 1 juta segitiga dan ±300 draw call sudah ringan untuk GPU.
  - three.js sudah melakukan frustum culling per mesh: mesh di luar pandangan kamera tidak digambar.
  - StaticBatch menggabungkan mesh per material. Akibatnya culling-nya kasar, tetapi biaya simpul (vertex) bukan masalahnya.
- **Penyebab utama: beban per piksel dari 19 lampu titik.** Semua lampu ruangan selalu menyala (§45). Shader bawaan menghitung BRDF penuh untuk setiap lampu di setiap piksel, termasuk lampu ruangan lain yang cahayanya di piksel itu 0.
  - Semua lampu titik disembunyikan: 30 → 60 fps.
  - Hanya 6 lampu: juga 60 fps.
- **Perbaikan 1 (`scene/lightCull.ts`, diimpor di `OfficeScene.tsx`):**
  - Tambalan `THREE.ShaderChunk.lights_fragment_begin`: `RE_Direct` lampu titik hanya dipanggil bila `directLight.visible`, yaitu bila warnanya bukan 0 (di dalam `distance` lampu).
  - Hasil gambar identik, karena yang dilewati hanya penjumlahan nol.
  - Bila three.js diperbarui dan chunk berubah, tambalan dilewati dengan peringatan di DEV.
  - Uji banding: tambahkan `?nolightcull` di URL.
- **Perbaikan 2 (`Post` di `OfficeScene.tsx`):**
  - MSAA dimatikan bila kanvas lebih dari 4,5 MP (`MSAA_MAX_PIXELS`), misalnya layar 4K/Retina penuh.
  - Di kepadatan piksel itu gerigi tidak terlihat, sedangkan MSAA 2× memakan ±10 fps.
  - Layar 1080p dan render video (`RENDER`) tetap memakai MSAA.
- **Hasil di 4K, High (fps per preset):**

  | Preset | Sebelum | Sesudah |
  |---|---|---|
  | Whole building | 23 | 52 |
  | Workspace | 19 | 50 |
  | Meeting | 26 | 60 |
  | Pantry | 24 | 60 |
  | Lounge | 20 | 49 |
  | Walk in | ±22 | 50 |

  Di 1080p tetap 60 fps.
- **Catatan ukur:**
  - Mode dev (Vite) punya jeda ±60 ms tiap 0,5–1 detik akibat React dev mode. Build produksi tidak punya jeda ini, jadi ukur performa selalu di build produksi (`vite build` + `vite preview`, `?source=demo&zscan`).
  - Bila lampu titik ditambah, tambalan `lightCull` sudah menanggung biayanya. Yang mahal adalah lampu dengan `distance` yang sangat besar, karena menjangkau banyak piksel.

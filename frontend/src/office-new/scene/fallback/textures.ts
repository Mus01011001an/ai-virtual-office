// Tekstur kanvas prosedural untuk kit CC0 (lantai kayu, batu poles, karpet bermotif, ubin, bata, papan tanda).
import * as THREE from 'three';

const cache = new Map<string, THREE.Texture>();

function canvasTex(key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat = 1) {
  const hit = cache.get(key);
  if (hit) return hit;
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d')!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(repeat, repeat);
  t.anisotropy = 8;
  cache.set(key, t);
  return t;
}

const shade = (hex: string, k: number) => {
  const c = new THREE.Color(hex);
  c.offsetHSL(0, 0, k);
  return `#${c.getHexString()}`;
};
let seed = 1;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

/**
 * Batu poles (marmer hangat) untuk lantai lobi & puncak meja: 1 tekstur = 2 × 2 ubin besar dengan urat halus dan nat
 * tipis di tepi (mulus saat diulang per potongan lantai 2,5 m). `grout` false = tanpa nat (puncak meja, meja kopi).
 */
export function marble(base: string, grout = true) {
  return canvasTex(`mb${base}${grout ? 'g' : ''}`, 1024, 1024, (g) => {
    seed = 11;
    for (let ty = 0; ty < 2; ty++) for (let tx = 0; tx < 2; tx++) {
      const x0 = tx * 512, y0 = ty * 512;
      g.fillStyle = shade(base, (rnd() - 0.5) * 0.025); g.fillRect(x0, y0, 512, 512);
      g.save(); g.beginPath(); g.rect(x0, y0, 512, 512); g.clip();
      // awan sangat halus (batu asli hampir rata warnanya)
      g.globalAlpha = 0.18;
      for (let i = 0; i < 10; i++) {
        const cx = x0 + rnd() * 512, cy = y0 + rnd() * 512, rr = 120 + rnd() * 220;
        const grd = g.createRadialGradient(cx, cy, 0, cx, cy, rr);
        grd.addColorStop(0, shade(base, (rnd() - 0.5) * 0.06)); grd.addColorStop(1, shade(base, 0));
        g.fillStyle = grd; g.fillRect(x0, y0, 512, 512);
      }
      // urat tipis memanjang
      for (let v = 0; v < 4; v++) {
        let x = x0 + rnd() * 512, y = y0 - 20;
        const dx = (rnd() - 0.5) * 2.4;
        g.strokeStyle = shade(base, -0.12 - rnd() * 0.08); g.globalAlpha = 0.12 + rnd() * 0.2; g.lineWidth = 0.5 + rnd() * 1.1;
        g.beginPath(); g.moveTo(x, y);
        while (y < y0 + 532) { x += dx * 8 + (rnd() - 0.5) * 18; y += 12 + rnd() * 20; g.lineTo(x, y); }
        g.stroke();
      }
      g.globalAlpha = 1; g.restore();
    }
    if (grout) { g.fillStyle = shade(base, -0.14); for (const k of [0, 512]) { g.fillRect(k, 0, 1.5, 1024); g.fillRect(0, k, 1024, 1.5); } }
  });
}

/**
 * Lukisan untuk bingkai di dinding (6 gaya, warna redup seperti cetakan galeri): pegunungan senja, bidang warna,
 * cakrawala laut, daun tropis, bukit berlapis, abstrak sapuan. Tekstur kuas halus di atasnya agar tidak tampak datar.
 */
export function artTexture(k: number) {
  return canvasTex(`art${k % 6}`, 512, 640, (g) => {
    seed = 101 + k * 17;
    const W = 512, H = 640;
    const grad = (stops: [number, string][], x0 = 0, y0 = 0, x1 = 0, y1 = H) => { const gr = g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, c]) => gr.addColorStop(o, c)); return gr; };
    const hills = (base: number, amp: number, col: string, f: number) => {
      g.fillStyle = col; g.beginPath(); g.moveTo(0, H);
      for (let x = 0; x <= W; x += 8) g.lineTo(x, base + Math.sin(x * f + k) * amp + Math.sin(x * f * 2.7 + k * 3) * amp * 0.35);
      g.lineTo(W, H); g.closePath(); g.fill();
    };
    switch (k % 6) {
      case 0: // pegunungan senja
        g.fillStyle = grad([[0, '#2b2f45'], [0.55, '#c9825a'], [1, '#e8c39a']]); g.fillRect(0, 0, W, H);
        g.fillStyle = 'rgba(255,226,180,0.85)'; g.beginPath(); g.arc(W * 0.62, H * 0.5, 46, 0, 7); g.fill();
        hills(H * 0.55, 40, '#5b4a58', 0.012); hills(H * 0.66, 30, '#3e3443', 0.018); hills(H * 0.78, 22, '#2a2430', 0.025);
        break;
      case 1: // bidang warna (gaya galeri)
        g.fillStyle = '#3a2f2a'; g.fillRect(0, 0, W, H);
        for (const [y, h, c] of [[40, 250, '#9c4a32'], [310, 70, '#c99a5a'], [400, 200, '#3f4a52']] as [number, number, string][]) { g.fillStyle = c; g.globalAlpha = 0.92; g.fillRect(36, y, W - 72, h); }
        g.globalAlpha = 1;
        break;
      case 2: // cakrawala laut
        g.fillStyle = grad([[0, '#a9b8bf'], [0.5, '#d9d2c2'], [0.52, '#5f7a82'], [1, '#2f4650']]); g.fillRect(0, 0, W, H);
        g.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = 0; i < 40; i++) g.fillRect(rnd() * W, H * 0.55 + rnd() * H * 0.4, 20 + rnd() * 60, 2);
        break;
      case 3: { // daun tropis
        g.fillStyle = '#d9cfbc'; g.fillRect(0, 0, W, H);
        for (let i = 0; i < 9; i++) {
          g.save(); g.translate(W * (0.2 + rnd() * 0.6), H * (0.2 + rnd() * 0.65)); g.rotate(rnd() * 6.28);
          g.fillStyle = ['#2f4a3a', '#3f5e44', '#5a7a4e', '#24382c'][i % 4]; g.beginPath(); g.ellipse(0, 0, 40 + rnd() * 40, 110 + rnd() * 60, 0, 0, 7); g.fill();
          g.strokeStyle = 'rgba(217,207,188,0.6)'; g.lineWidth = 3; g.beginPath(); g.moveTo(0, -150); g.lineTo(0, 150); g.stroke(); g.restore();
        }
        break;
      }
      case 4: // bukit berlapis (pagi)
        g.fillStyle = grad([[0, '#e9dcc4'], [1, '#cdb89a']]); g.fillRect(0, 0, W, H);
        hills(H * 0.42, 26, '#b9a68a', 0.01); hills(H * 0.52, 30, '#9c8a72', 0.014); hills(H * 0.64, 28, '#7a6b5a', 0.02); hills(H * 0.78, 24, '#56493f', 0.028);
        break;
      default: // abstrak sapuan
        g.fillStyle = '#e6ddcc'; g.fillRect(0, 0, W, H);
        for (let i = 0; i < 14; i++) { g.strokeStyle = ['#2f3a4a', '#9c4a32', '#c99a5a', '#3f5e44', '#1f1c1a'][i % 5]; g.globalAlpha = 0.55 + rnd() * 0.4; g.lineWidth = 8 + rnd() * 40; g.lineCap = 'round'; g.beginPath(); g.moveTo(rnd() * W, rnd() * H); g.quadraticCurveTo(rnd() * W, rnd() * H, rnd() * W, rnd() * H); g.stroke(); }
        g.globalAlpha = 1;
    }
    // tekstur kuas/kanvas halus
    for (let i = 0; i < 2600; i++) { g.fillStyle = rnd() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)'; g.fillRect(rnd() * W, rnd() * H, 2 + rnd() * 10, 1 + rnd() * 2); }
  });
}

/** Papan kayu lurus (lounge, game room). */
export function planks(base: string) {
  return canvasTex(`pl${base}`, 512, 512, (g) => {
    seed = 3;
    const n = 8;
    for (let i = 0; i < n; i++) {
      g.fillStyle = shade(base, (rnd() - 0.5) * 0.07);
      g.fillRect(0, (i * 512) / n, 512, 512 / n);
      g.fillStyle = shade(base, -0.13);
      g.fillRect(0, (i * 512) / n, 512, 2);
      const cut = rnd() * 512;
      g.fillRect(cut, (i * 512) / n, 2, 512 / n);
    }
  });
}

/** Karpet kantor bermotif kotak-kotak (workspace merah bata, ruang manager). */
/** Karpet kantor: serat halus + motif kotak kecil teratur yang samar (seperti karpet di video referensi). */
export function carpet(base: string) {
  return canvasTex(`cp2${base}`, 512, 512, (g) => {
    g.fillStyle = base; g.fillRect(0, 0, 512, 512);
    seed = 11;
    // serat: titik-titik kecil berkontras rendah
    for (let i = 0; i < 6000; i++) { g.fillStyle = shade(base, (rnd() - 0.5) * 0.09); g.fillRect(rnd() * 512, rnd() * 512, 2, 2); }
    // motif: kotak 10 px tiap 32 px, baris berselang digeser setengah
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
      g.fillStyle = shade(base, -0.05 - rnd() * 0.03);
      g.fillRect(x * 32 + (y % 2) * 16 + 11, y * 32 + 11, 10, 10);
    }
  });
}

export function tiles(base: string, n = 6) {
  return canvasTex(`tl${base}${n}`, 512, 512, (g) => {
    g.fillStyle = shade(base, -0.12); g.fillRect(0, 0, 512, 512);
    const s = 512 / n;
    seed = 5;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      g.fillStyle = shade(base, (rnd() - 0.5) * 0.04);
      g.fillRect(i * s + 2, j * s + 2, s - 4, s - 4);
    }
  });
}

export function brick(base: string) {
  return canvasTex(`br${base}`, 512, 512, (g) => {
    g.fillStyle = shade(base, 0.12); g.fillRect(0, 0, 512, 512);
    seed = 9;
    const bw = 64, bh = 24;
    for (let r = 0; r < 512 / bh; r++) for (let c = -1; c < 512 / bw + 1; c++) {
      g.fillStyle = shade(base, (rnd() - 0.5) * 0.1);
      g.fillRect(c * bw + (r % 2) * (bw / 2) + 2, r * bh + 2, bw - 4, bh - 4);
    }
  });
}

/** Papan nama/tanda: teks putih/hitam di atas warna. */
export function signTexture(text: string, bg: string, fg: string, w = 512, h = 128) {
  return canvasTex(`sg${text}${bg}${fg}${w}`, w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = fg;
    g.font = `800 ${Math.round(h * 0.42)}px Inter, system-ui, sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, w / 2, h / 2 + 2, w - 40);
  });
}

/** Layar monitor/TV: kode atau UI kecil. */
export function screenTexture(kind: number) {
  return canvasTex(`scr${kind}`, 256, 160, (g) => {
    g.fillStyle = ['#0f1a2c', '#13213a', '#1a1a24', '#0e2420'][kind % 4]; g.fillRect(0, 0, 256, 160);
    seed = 20 + kind;
    for (let i = 0; i < 14; i++) {
      g.fillStyle = ['#7c9cff', '#22c55e', '#f59e0b', '#e9edf5', '#ec4899'][Math.floor(rnd() * 5)];
      g.globalAlpha = 0.75;
      g.fillRect(12 + (i % 3) * 8, 12 + i * 10, 40 + rnd() * 150, 4);
    }
    g.globalAlpha = 1;
  });
}

/** Grafik di poster/papan presentasi. */
export function chartTexture(title: string) {
  return canvasTex(`ch${title}`, 256, 320, (g) => {
    g.fillStyle = '#f4efe4'; g.fillRect(0, 0, 256, 320);
    g.fillStyle = '#1f2a44'; g.font = '700 26px Inter, sans-serif'; g.fillText(title, 20, 40);
    g.strokeStyle = '#1f2a44'; g.lineWidth = 3; g.beginPath(); g.moveTo(30, 60); g.lineTo(30, 290); g.lineTo(240, 290); g.stroke();
    g.strokeStyle = '#d9473a'; g.lineWidth = 5; g.beginPath();
    [[40, 90], [80, 150], [120, 130], [160, 200], [200, 180], [235, 270]].forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
    g.stroke();
    g.strokeStyle = '#2f5fa8'; g.setLineDash([8, 8]); g.beginPath(); g.moveTo(40, 250); g.lineTo(235, 110); g.stroke();
  });
}

/** Bayangan kontak lembut (hitam → transparan) untuk dasar furnitur & karakter. */
export function blobTexture() {
  return canvasTex('blob', 128, 128, (g) => {
    const r = g.createRadialGradient(64, 64, 4, 64, 64, 62);
    r.addColorStop(0, 'rgba(0,0,0,0.85)');
    r.addColorStop(0.55, 'rgba(0,0,0,0.45)');
    r.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  });
}

const loader = new THREE.TextureLoader();
const pbr = new Map<string, THREE.Texture>();
/** Tekstur PBR CC0 (Poly Haven) yang sudah ada di repo: public/assets/textures (LICENSES.md). */
export function pbrTexture(file: string, srgb: boolean) {
  let t = pbr.get(file);
  if (!t) {
    t = loader.load(`/assets/textures/${file}`);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = 8;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    pbr.set(file, t);
  }
  return t;
}

/**
 * Peta warna Poly Haven yang dinetralkan ke abu-abu terang (pola/serat tetap, warna dibuang) supaya bisa diwarnai
 * bebas lewat material.color — kayu/kulit/dinding mengikuti palet office, tapi bertekstur asli.
 */
export function detailTexture(file: string) {
  const key = `detail:${file}`;
  let t = pbr.get(key);
  if (!t) {
    const tex = new THREE.Texture();
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.anisotropy = 8;
    tex.colorSpace = THREE.SRGBColorSpace;
    new THREE.ImageLoader().load(`/assets/textures/${file}`, (img) => {
      const c = document.createElement('canvas');
      c.width = img.width; c.height = img.height;
      const g = c.getContext('2d')!;
      g.drawImage(img, 0, 0);
      const d = g.getImageData(0, 0, c.width, c.height), px = d.data;
      let sum = 0;
      for (let i = 0; i < px.length; i += 4) sum += 0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2];
      const k = 232 / (sum / (px.length / 4) || 1);
      for (let i = 0; i < px.length; i += 4) px[i] = px[i + 1] = px[i + 2] = Math.min(255, (0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2]) * k);
      g.putImageData(d, 0, 0);
      tex.image = c;
      tex.needsUpdate = true;
    });
    pbr.set(key, (t = tex));
  }
  return t;
}

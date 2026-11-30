// Lampu ruangan tanpa beban per piksel yang sia-sia (2026-11-30). Semua ±19 lampu titik selalu menyala (keputusan
// pemilik), tetapi shader bawaan three.js menghitung BRDF penuh untuk SETIAP lampu di SETIAP piksel — termasuk lampu
// ruangan lain yang cahayanya di piksel itu tepat 0 (di luar `distance`, lihat getDistanceAttenuation). Di layar
// Retina/4K (Mac mini, dpr 2) ini menurunkan fps 60 → 30. Tambalan ini melewati RE_Direct bila lampu tidak memberi
// cahaya (directLight.visible = warna ≠ 0), jadi hasil gambar identik; piksel hanya membayar lampu yang menjangkaunya.
// Diimpor sekali sebelum shader pertama dikompilasi (OfficeScene). Uji banding: ?nolightcull mematikan tambalan.
import * as THREE from 'three';

const CALL = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
const chunk = THREE.ShaderChunk.lights_fragment_begin;
const start = chunk.indexOf('NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )');
const at = start < 0 ? -1 : chunk.indexOf(CALL, start);

if (at < 0) {
  if (import.meta.env.DEV) console.warn('[lightCull] lights_fragment_begin berubah (versi three baru?) — tambalan lampu dilewati');
} else if (!chunk.includes('/*lightCull*/') && !new URLSearchParams(location.search).has('nolightcull')) {
  THREE.ShaderChunk.lights_fragment_begin = chunk.slice(0, at) + '/*lightCull*/ if ( directLight.visible ) ' + chunk.slice(at);
}

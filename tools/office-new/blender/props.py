# Prop Office Baru dari Blender (bpy): lobi (meja resepsionis, sofa, kursi lounge, meja kopi, patung, lampu gantung),
# tanaman berdaun asli, perangkat meja (monitor, keyboard, mouse, PC), lemari arsip, kulkas, dispenser.
# Semua buatan sendiri (CC0 milik project). Dibangun lewat build.py.
import math

import bpy
import mathutils

from lib import box, cyl, leaf, model, prism, rng, rod, rounded_rect, screen, sphere, stadium, surface, torus


# ------------------------------------------------------------------ lobi
def reception_desk(W=3.6, D=1.0):
    """Konter tamu berbentuk stadion: bilah kayu vertikal, puncak batu, garis LED di bawah puncak & di kaki (melayang)."""
    p = []
    fd = 0.44
    y0 = -D / 2
    cy = y0 + fd / 2
    p.append(prism(stadium(W - 0.12, fd - 0.12, 0, cy), 0.0, 0.085, 'Metal', name='plinth'))
    p.append(prism(stadium(W - 0.09, fd - 0.09, 0, cy), 0.085, 0.097, 'Glow', name='glow_low'))
    p.append(prism(stadium(W, fd, 0, cy), 0.097, 1.03, 'WoodDark', bevel=0.004, name='body'))
    p.append(prism(stadium(W + 0.012, fd + 0.012, 0, cy), 1.03, 1.042, 'Glow', name='glow_top'))
    p.append(prism(stadium(W + 0.07, fd + 0.07, 0, cy, 14), 1.042, 1.09, 'Stone', bevel=0.008, seg=3, name='top'))
    r = fd / 2
    sw, sd, gap, sh = 0.032, 0.022, 0.07, 0.9
    x = -W / 2 + r + 0.035
    while x < W / 2 - r - 0.02:
        p.append(box((sw, sd, sh), (x, y0 - sd / 2 + 0.004, 0.565), 'Wood', 0.004, 1))
        x += gap
    for sx in (-1, 1):
        cx = sx * (W / 2 - r)
        n = int(math.pi * r / gap)
        rr = r + sd / 2 - 0.004
        for k in range(1, n):
            a = -math.pi / 2 + math.pi * k / n
            nx, ny = sx * math.cos(a), math.sin(a)
            p.append(box((sw, sd, sh), (cx + nx * rr, cy + ny * rr, 0.565), 'Wood', 0.004, 1, rot=(0, 0, math.atan2(-nx, ny))))
    # meja kerja resepsionis di belakang konter
    p.append(box((W - 0.5, 0.56, 0.03), (0, y0 + fd + 0.27, 0.735), 'Laminate', 0.004))
    for sx in (-1, 1):
        p.append(box((0.04, 0.54, 0.72), (sx * (W / 2 - 0.27), y0 + fd + 0.27, 0.36), 'WoodDark', 0.004))
    return model('reception_desk', p)


def sofa_3(W=2.25, D=0.92):
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.022, 0.13, (sx * (W / 2 - 0.12), sy * (D / 2 - 0.12), 0.065), 'Wood', 12, r2=0.016))
    p.append(box((W - 0.02, D - 0.04, 0.17), (0, 0, 0.215), 'Fabric', 0.03, 3))
    aw = 0.17
    for sx in (-1, 1):
        p.append(box((aw, D, 0.50), (sx * (W / 2 - aw / 2), 0, 0.38), 'Fabric', 0.055, 4))
    p.append(box((W - 0.04, 0.2, 0.56), (0, D / 2 - 0.1, 0.41), 'Fabric', 0.05, 4))
    inner = W - 2 * aw
    cw = inner / 3
    for i in range(3):
        x = -inner / 2 + cw / 2 + i * cw
        p.append(box((cw - 0.012, D - 0.26, 0.15), (x, -0.1, 0.375), 'Fabric', 0.05, 4))
        p.append(box((cw - 0.02, 0.2, 0.44), (x, D / 2 - 0.27, 0.66), 'Fabric', 0.07, 4, rot=(-0.2, 0, 0)))
    for sx in (-1, 1):
        p.append(box((0.42, 0.13, 0.40), (sx * (inner / 2 - 0.26), D / 2 - 0.42, 0.62), 'Fabric2', 0.06, 4, rot=(-0.25, 0, sx * 0.35)))
    return model('sofa_3', p)


def armchair(W=0.8, D=0.82):
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.02, 0.17, (sx * (W / 2 - 0.09), sy * (D / 2 - 0.09), 0.085), 'Wood', 12, r2=0.014, rot=(sy * 0.12, -sx * 0.12, 0)))
    p.append(box((W, D - 0.02, 0.16), (0, 0, 0.24), 'Fabric', 0.04, 3))
    for sx in (-1, 1):
        p.append(box((0.12, D - 0.04, 0.30), (sx * (W / 2 - 0.06), 0, 0.45), 'Fabric', 0.05, 4))
    p.append(box((W - 0.02, 0.16, 0.50), (0, D / 2 - 0.1, 0.55), 'Fabric', 0.06, 4, rot=(-0.18, 0, 0)))
    p.append(box((W - 0.26, D - 0.24, 0.13), (0, -0.07, 0.385), 'Fabric', 0.05, 4))
    return model('armchair', p)


def coffee_round(R=0.47, H=0.42):
    p = [cyl(R, 0.035, (0, 0, H - 0.0175), 'Stone', 48, bevel=0.01)]
    p.append(cyl(0.30, H - 0.035, (0, 0, (H - 0.035) / 2), 'Metal', 40, r2=0.26))
    return model('coffee_round', p)


def side_table(R=0.24, H=0.55):
    p = [cyl(R, 0.03, (0, 0, H - 0.015), 'Stone', 40, bevel=0.008)]
    p.append(cyl(0.018, H - 0.05, (0, 0, (H - 0.03) / 2 + 0.01), 'Brass', 16))
    p.append(cyl(0.17, 0.02, (0, 0, 0.01), 'Brass', 32, bevel=0.005))
    return model('side_table', p)


def sculpture_rings():
    p = []
    for k, (rx, ry) in enumerate([(0, 0), (math.pi / 2, 0.6), (0.9, -0.8)]):
        p.append(torus(0.26 - k * 0.03, 0.022, (0, 0, 0.34), 'Brass', rot=(rx, ry, k * 0.7)))
    p.append(cyl(0.05, 0.08, (0, 0, 0.04), 'Metal', 16))
    return model('sculpture_rings', p)


def pendant_ring(R=0.75, drop=0.55):
    """Cincin cahaya besar (pusat di plafon, menggantung ke -Z)."""
    p = []
    for k in range(3):
        a = k * 2 * math.pi / 3
        p.append(cyl(0.0025, drop, (math.cos(a) * R, math.sin(a) * R, -drop / 2), 'Metal', 4))
        p.append(cyl(0.03, 0.012, (math.cos(a) * R, math.sin(a) * R, -0.006), 'Brass', 12))
    p.append(torus(R, 0.035, (0, 0, -drop), 'Brass', seg=72, ring=10))
    p.append(torus(R, 0.016, (0, 0, -drop - 0.03), 'Glow', seg=72, ring=8))
    return model('pendant_ring', p)


def pendant_dome(R=0.2, drop=0.75):
    p = [cyl(0.003, drop, (0, 0, -drop / 2), 'Metal', 6)]
    p.append(cyl(0.05, 0.02, (0, 0, -0.01), 'Metal', 20))
    p.append(cyl(0.03, 0.05, (0, 0, -drop + 0.02), 'Brass', 16))
    p.append(cyl(R, 0.24, (0, 0, -drop - 0.12), 'Metal', 32, r2=0.06, bevel=0.004))
    p.append(cyl(R - 0.012, 0.004, (0, 0, -drop - 0.243), 'Glow', 32))
    return model('pendant_dome', p)


# ------------------------------------------------------------------ tanaman
def pot_round(rb, rt, h, mat='Pot'):
    return [cyl(rb, h, (0, 0, h / 2), mat, 32, r2=rt, bevel=0.008), torus(rt - 0.008, 0.012, (0, 0, h), mat, seg=32, ring=6),
            cyl(rt - 0.016, 0.01, (0, 0, h - 0.002), 'Soil', 24)]


def plant_tall(seed=3):
    """Fiddle leaf fig ±1,9 m: tiga batang, daun besar mengilap."""
    R = rng(seed)
    p = pot_round(0.22, 0.27, 0.5)
    tops = []
    for k in range(3):
        a = k * 2.1 + 0.3
        lean = 0.09 + 0.05 * k
        h = 1.0 + 0.22 * k
        tx, ty = math.cos(a) * lean, math.sin(a) * lean
        tilt = math.atan2(lean, h)
        p.append(cyl(0.02, h, (tx / 2, ty / 2, 0.5 + h / 2), 'Trunk', 8, rot=(-math.sin(a) * tilt, math.cos(a) * tilt, 0), r2=0.011))
        tops.append((tx, ty, 0.5 + h))
    for tx, ty, tz in tops:
        for i in range(17):
            f = R.uniform(0.35, 1.0)
            z = 0.5 + (tz - 0.5) * f
            L = R.uniform(0.2, 0.3)
            p.append(leaf(L, L * 0.66, 'Leaf' if R.random() > 0.2 else 'Leaf2', (tx * f, ty * f, z), R.uniform(0, 6.28),
                          R.uniform(-0.1, 0.8) + (0.5 if f > 0.95 else 0), R.uniform(-0.4, 0.4), bend=0.3, fold=0.14))
    return model('plant_tall', p)


def plant_snake(seed=5):
    """Sansevieria ±0,95 m di pot kotak."""
    R = rng(seed)
    p = [box((0.30, 0.30, 0.34), (0, 0, 0.17), 'Pot', 0.02, 2), box((0.26, 0.26, 0.012), (0, 0, 0.343), 'Soil')]
    for i in range(16):
        a = R.uniform(0, 2 * math.pi)
        rr = R.uniform(0, 0.08)
        L = R.uniform(0.42, 0.72)
        p.append(leaf(L, R.uniform(0.05, 0.075), 'Leaf' if i % 3 else 'Leaf2', (math.cos(a) * rr, math.sin(a) * rr, 0.34),
                      a + R.uniform(-0.6, 0.6), math.pi / 2 - R.uniform(0.04, 0.3), R.uniform(-0.3, 0.3), bend=0.04, fold=0.3, shape='blade'))
    return model('plant_snake', p)


def plant_bush(seed=7):
    """Tanaman daun rimbun ±0,85 m (pot bulat)."""
    R = rng(seed)
    p = pot_round(0.17, 0.2, 0.36)
    for i in range(72):
        a = R.uniform(0, 2 * math.pi)
        rr = R.uniform(0, 0.11)
        z = 0.36 + R.uniform(0.02, 0.42)
        L = R.uniform(0.13, 0.2)
        p.append(leaf(L, L * 0.55, 'Leaf' if i % 4 else 'Leaf2', (math.cos(a) * rr, math.sin(a) * rr, z), a,
                      R.uniform(-0.2, 0.9), R.uniform(-0.5, 0.5), bend=0.35, fold=0.12))
    return model('plant_bush', p)


def plant_desk(seed=9):
    R = rng(seed)
    p = pot_round(0.055, 0.065, 0.09)
    for i in range(18):
        a = i * 2.4 + R.uniform(-0.2, 0.2)
        L = R.uniform(0.06, 0.09)
        p.append(leaf(L, L * 0.7, 'Leaf' if i % 3 else 'Leaf2', (math.cos(a) * 0.015, math.sin(a) * 0.015, 0.093), a,
                      R.uniform(0.1, 0.9), 0, bend=0.3, fold=0.15))
    return model('plant_desk', p)


# ------------------------------------------------------------------ perangkat meja
def monitor():
    p = [prism(rounded_rect(0.22, 0.16, 0.03, 0, 0.02), 0.0, 0.012, 'Metal', bevel=0.004, name='base')]
    p.append(box((0.045, 0.018, 0.21), (0, 0.045, 0.115), 'Metal', 0.006, rot=(0.08, 0, 0)))
    p.append(box((0.556, 0.014, 0.33), (0, 0, 0.295), 'Plastic', 0.004))
    p.append(box((0.30, 0.03, 0.18), (0, 0.022, 0.28), 'Plastic', 0.012))
    p.append(screen(0.538, 0.302, (0, -0.010, 0.299)))
    return model('monitor', p)


def keyboard():
    tilt = 0.05
    p = [box((0.44, 0.14, 0.014), (0, 0, 0.009), 'Metal', 0.004, rot=(tilt, 0, 0))]
    for row in range(5):
        y = -0.048 + row * 0.024
        z = 0.0195 + y * tilt
        if row == 0:
            keys = [0.03, 0.03, 0.03, 0.15, 0.03, 0.03, 0.03, 0.03]
        else:
            keys = [0.022] * 16
        total = sum(keys) + 0.004 * (len(keys) - 1)
        x = -total / 2
        for kw in keys:
            p.append(box((kw, 0.019, 0.007), (x + kw / 2, y, z), 'Keys'))
            x += kw + 0.004
    return model('keyboard', p)


def mouse():
    return model('mouse', [sphere(0.5, (0, 0, 0.012), 'Plastic', scale=(0.062, 0.105, 0.036), segs=14, rings=7)])


def pc_tower():
    p = [box((0.2, 0.45, 0.45), (0, 0, 0.225), 'Plastic', 0.01, 2)]
    p.append(box((0.17, 0.006, 0.40), (0, -0.226, 0.225), 'Metal', 0.002))
    p.append(box((0.006, 0.004, 0.30), (0.07, -0.230, 0.225), 'GlowBlue'))
    return model('pc_tower', p)


# ------------------------------------------------------------------ lemari & dapur
def cabinet(h, drawers, name, W=0.45, D=0.6):
    p = [box((W, D, h), (0, 0, h / 2), 'Laminate', 0.006)]
    dh = (h - 0.06) / drawers
    for i in range(drawers):
        z = 0.04 + dh * i + dh / 2
        p.append(box((W - 0.03, 0.012, dh - 0.014), (0, -D / 2 - 0.004, z), 'Laminate', 0.003))
        p.append(box((0.14, 0.022, 0.014), (0, -D / 2 - 0.02, z + dh * 0.25), 'Metal', 0.004))
    return model(name, p)


def fridge(W=0.85, D=0.72, H=1.9):
    p = [box((W, D, H), (0, 0, H / 2), 'Steel', 0.015, 2)]
    p.append(box((W - 0.02, 0.02, 0.6), (0, -D / 2 - 0.006, 0.37), 'Steel', 0.006))
    for sx in (-1, 1):
        p.append(box((W / 2 - 0.014, 0.02, 1.17), (sx * (W / 4 + 0.002), -D / 2 - 0.006, 1.27), 'Steel', 0.006))
        p.append(cyl(0.012, 0.55, (sx * 0.035, -D / 2 - 0.05, 1.25), 'Metal', 12))
        for z in (0.98, 1.52):
            p.append(box((0.02, 0.05, 0.02), (sx * 0.035, -D / 2 - 0.03, z), 'Metal', 0.004))
    p.append(box((0.5, 0.05, 0.02), (0, -D / 2 - 0.035, 0.6), 'Metal', 0.006))
    return model('fridge', p)


def water_cooler():
    p = [box((0.32, 0.32, 1.0), (0, 0, 0.5), 'Laminate', 0.02, 2)]
    p.append(box((0.2, 0.02, 0.24), (0, -0.157, 0.82), 'Plastic', 0.006))
    for sx, c in ((-1, 'Metal'), (1, 'Metal')):
        p.append(cyl(0.012, 0.04, (sx * 0.05, -0.18, 0.82), c, 10, rot=(math.pi / 2, 0, 0)))
    p.append(box((0.18, 0.12, 0.012), (0, -0.2, 0.71), 'Plastic', 0.004))
    p.append(cyl(0.135, 0.36, (0, 0, 1.2), 'Glass', 24, bevel=0.03))
    p.append(cyl(0.045, 0.06, (0, 0, 1.03), 'Glass', 16))
    return model('water_cooler', p)



# ------------------------------------------------------------------ buku & akuarium
def books(name, x0, x1, hmax, seed, stack=False):
    """Deret buku di rak (punggung menghadap depan): tebal/tinggi acak, warna sampul redup, pita judul, satu bersandar."""
    R = rng(seed)
    p = []
    mats = ['Book1', 'Book2', 'Book3', 'Book4']
    if stack:
        z = 0.0
        while z < hmax - 0.03:
            th = R.uniform(0.025, 0.045)
            w, d = R.uniform(0.24, 0.3), R.uniform(0.17, 0.21)
            p.append(box((w, d, th), ((x0 + x1) / 2 + R.uniform(-0.02, 0.02), 0, z + th / 2), R.choice(mats), 0.002, 1, rot=(0, 0, R.uniform(-0.12, 0.12))))
            z += th
        return model(name, p)
    x = x0
    hmin = max(0.16, hmax * 0.68)
    while x < x1 - 0.03:
        th = R.uniform(0.022, 0.048)
        h = R.uniform(hmin, hmax)
        d = R.uniform(0.16, 0.22)
        m = R.choice(mats)
        if x + th > x1 - 0.06 and R.random() < 0.7:
            # buku terakhir bersandar ke kiri
            a = 0.32
            if x + th / 2 + 0.06 > x1:
                break
            p.append(box((th, d, h), (x + th / 2 + 0.05, -0.11 + d / 2, h / 2 * 0.95), m, 0.002, 1, rot=(0, a, 0)))
            break
        p.append(box((th, d, h), (x + th / 2, -0.11 + d / 2, h / 2), m, 0.002, 1))
        p.append(box((th + 0.001, 0.003, h * 0.08), (x + th / 2, -0.11 - 0.0005, h * 0.78), 'Pages'))
        x += th + R.uniform(0.0, 0.004)
    return model(name, p)


def aquarium(W=1.2, D=0.45):
    """Akuarium di atas kabinet: kaca, air, kerikil, batu, tanaman air, ikan kecil, tutup berlampu."""
    R = rng(21)
    p = [box((W, D, 0.72), (0, 0, 0.36), 'WoodDark', 0.006)]
    for sx in (-1, 1):
        p.append(box((W / 2 - 0.03, 0.01, 0.62), (sx * W / 4, -D / 2 - 0.004, 0.37), 'WoodDark', 0.003))
        p.append(box((0.012, 0.02, 0.12), (sx * 0.04, -D / 2 - 0.015, 0.45), 'Metal', 0.003))
    z0, H = 0.72, 0.5
    p.append(box((W, D, 0.03), (0, 0, z0 + 0.015), 'Metal', 0.004))
    p.append(box((W - 0.04, D - 0.04, 0.05), (0, 0, z0 + 0.055), 'Gravel', 0.01))
    p.append(box((W - 0.03, D - 0.03, H - 0.09), (0, 0, z0 + 0.03 + (H - 0.09) / 2), 'Water'))
    p.append(box((W, D, H), (0, 0, z0 + H / 2), 'Glass'))
    p.append(box((W + 0.01, D + 0.01, 0.04), (0, 0, z0 + H + 0.02), 'Plastic', 0.006))
    p.append(box((W - 0.1, 0.02, 0.008), (0, -D / 2 + 0.03, z0 + H - 0.005), 'Glow'))
    for k in range(3):
        p.append(sphere(0.07 - k * 0.012, (-0.35 + k * 0.32, 0.08 - k * 0.05, z0 + 0.09), 'Gravel', scale=(1.3, 1, 0.7), segs=10, rings=6))
    for i in range(22):
        x = R.uniform(-W / 2 + 0.08, W / 2 - 0.08)
        y = R.uniform(-0.05, D / 2 - 0.06)
        p.append(leaf(R.uniform(0.18, 0.36), R.uniform(0.02, 0.035), 'Leaf' if i % 3 else 'Leaf2', (x, y, z0 + 0.08),
                      R.uniform(0, 6.28), math.pi / 2 - R.uniform(0.05, 0.35), 0, bend=0.05, fold=0.2, shape='blade'))
    for i in range(6):
        x, y, z = R.uniform(-0.45, 0.45), R.uniform(-0.12, 0.1), z0 + R.uniform(0.16, 0.38)
        yaw = R.choice((0, math.pi))
        p.append(sphere(0.5, (x, y, z), 'Fish', scale=(0.045, 0.014, 0.022), segs=10, rings=6, rot=(0, 0, yaw)))
        p.append(box((0.002, 0.012, 0.02), (x + (0.025 if yaw == 0 else -0.025), y, z), 'Fish', rot=(0, 0, yaw)))
    return model('aquarium', p)


# ------------------------------------------------------------------ ruang server & toilet
def server_rack(W=0.62, D=1.0, H=2.0, seed=31):
    """Rak server 42U: rangka, pintu jaring berbingkai, unit server berlampu (hijau/biru) di balik jaring."""
    R = rng(seed)
    p = [box((W, D, H), (0, 0, H / 2), 'Metal', 0.008)]
    p.append(box((W - 0.04, 0.01, H - 0.12), (0, -D / 2 - 0.004, H / 2), 'Grille', 0.002))
    for z in (0.06, H - 0.06):
        p.append(box((W, 0.03, 0.06), (0, -D / 2 - 0.01, z), 'Metal', 0.004))
    for sx in (-1, 1):
        p.append(box((0.03, 0.03, H), (sx * (W / 2 - 0.015), -D / 2 - 0.01, H / 2), 'Metal', 0.004))
    p.append(box((0.012, 0.03, 0.18), (W / 2 - 0.06, -D / 2 - 0.03, 1.05), 'Chrome', 0.004))
    z = 0.16
    while z < H - 0.2:
        u = R.choice((0.045, 0.09, 0.09, 0.135))
        for k in range(R.randint(2, 6)):
            p.append(box((0.012, 0.004, 0.008), (-W / 2 + 0.07 + k * 0.022, -D / 2 - 0.0105, z + u / 2), 'GlowGreen' if R.random() < 0.7 else 'GlowBlue'))
        z += u + 0.006
    return model('server_rack', p)


def toilet():
    p = [cyl(0.14, 0.36, (0, 0.02, 0.18), 'Ceramic', 24, r2=0.11, bevel=0.01)]
    p.append(sphere(0.5, (0, -0.06, 0.36), 'Ceramic', scale=(0.36, 0.46, 0.14), segs=24, rings=10))
    p.append(torus(0.15, 0.022, (0, -0.06, 0.43), 'Ceramic', seg=32, ring=8))
    p[-1].scale = (1.0, 1.25, 1.0)
    p.append(box((0.38, 0.03, 0.42), (0, 0.17, 0.66), 'Ceramic', 0.02, 3, rot=(-0.25, 0, 0)))
    p.append(box((0.4, 0.17, 0.36), (0, 0.24, 0.62), 'Ceramic', 0.03, 3))
    p.append(cyl(0.025, 0.012, (0, 0.24, 0.805), 'Chrome', 16))
    return model('toilet', p)


def urinal():
    p = [box((0.36, 0.06, 0.7), (0, 0.03, 0.85), 'Ceramic', 0.03, 3)]
    p.append(sphere(0.5, (0, -0.1, 0.78), 'Ceramic', scale=(0.36, 0.3, 0.62), segs=20, rings=10))
    p.append(cyl(0.012, 0.12, (0, 0.02, 1.26), 'Chrome', 12))
    return model('urinal', p)


def sink_vanity(W=0.6, D=0.48):
    p = [box((W, D, 0.3), (0, 0, 0.66), 'WoodDark', 0.006)]
    p.append(box((W + 0.02, D + 0.02, 0.03), (0, 0, 0.825), 'Stone', 0.006))
    p.append(sphere(0.5, (0, -0.02, 0.84), 'Ceramic', scale=(0.42, 0.32, 0.12), segs=24, rings=8))
    p.append(cyl(0.016, 0.2, (0, 0.16, 0.94), 'Chrome', 12))
    p.append(box((0.02, 0.12, 0.018), (0, 0.1, 1.03), 'Chrome', 0.006))
    return model('sink_vanity', p)


# ------------------------------------------------------------------ ruang kerja, pintu, mesin minuman
CUBE_H = 1.65


def cubicle_wall(length, name, x0):
    """Sekat cubicle tinggi (menutupi orang duduk): panel kain abu dalam rangka aluminium, tutup atas membulat, kaki."""
    x1 = x0 + length
    cx = (x0 + x1) / 2
    p = [box((length - 0.02, 0.05, CUBE_H - 0.1), (cx, 0, 0.06 + (CUBE_H - 0.1) / 2), 'Fabric', 0.006)]
    p.append(box((length, 0.064, 0.05), (cx, 0, CUBE_H - 0.025), 'Frame', 0.02, 3))
    p.append(box((length, 0.06, 0.06), (cx, 0, 0.03), 'Frame', 0.006))
    p.append(box((length - 0.02, 0.054, 0.012), (cx, 0, 0.78), 'Frame', 0.003))
    for x in (x0 + 0.06, x1 - 0.06):
        p.append(box((0.08, 0.2, 0.02), (x, 0, 0.01), 'Metal', 0.004))
    return model(name, p)


def cubicle_post():
    return model('cubicle_post', [box((0.07, 0.07, CUBE_H + 0.02), (0, 0, (CUBE_H + 0.02) / 2), 'Frame', 0.012, 2)])


def desk_work(W=1.6, D=0.8):
    """Meja kerja cubicle: daun tebal bertepi bulat, rangka kaki panel, panel modesti, laci 3 susun berpegangan, talang kabel."""
    p = [box((W, D, 0.028), (0, 0, 0.736), 'Laminate', 0.006, 2)]
    for sx in (-1, 1):
        p.append(box((0.05, D - 0.1, 0.05), (sx * (W / 2 - 0.06), 0, 0.03), 'Metal', 0.006))
        p.append(box((0.05, 0.06, 0.68), (sx * (W / 2 - 0.06), 0, 0.37), 'Metal', 0.006))
        p.append(box((0.05, D - 0.14, 0.04), (sx * (W / 2 - 0.06), 0, 0.7), 'Metal', 0.006))
    p.append(box((W - 0.2, 0.018, 0.36), (0, D / 2 - 0.08, 0.5), 'Metal', 0.004))
    p.append(box((W - 0.4, 0.12, 0.06), (0, D / 2 - 0.16, 0.66), 'Metal', 0.004))
    px = W / 2 - 0.36
    p.append(box((0.42, D - 0.16, 0.6), (px, -0.02, 0.33), 'Laminate', 0.005))
    for k, (z, h) in enumerate(((0.56, 0.12), (0.41, 0.14), (0.18, 0.26))):
        p.append(box((0.4, 0.012, h - 0.012), (px, -D / 2 + 0.055, z), 'Laminate', 0.003))
        p.append(box((0.14, 0.02, 0.012), (px, -D / 2 + 0.045, z + h / 2 - 0.035), 'Chrome', 0.004))
    p.append(cyl(0.03, 0.006, (-W / 2 + 0.2, D / 2 - 0.12, 0.751), 'Plastic', 16))
    return model('desk_work', p)


def door_leaf(name, glass=False, W=1.058, H=2.176, T=0.045):
    """Daun pintu: slab bertepi bulat, (kaca intip), gagang tuas krom kedua sisi, 3 engsel, pelat tendang. Engsel di x=0."""
    p = []
    if glass:
        gx0, gx1, gz0, gz1 = 0.35, 0.75, 1.1, 1.9
        p.append(box((W, T, gz0), (W / 2, 0, gz0 / 2), 'Door', 0.004))
        p.append(box((W, T, H - gz1), (W / 2, 0, (gz1 + H) / 2), 'Door', 0.004))
        p.append(box((gx0, T, gz1 - gz0), (gx0 / 2, 0, (gz0 + gz1) / 2), 'Door', 0.004))
        p.append(box((W - gx1, T, gz1 - gz0), ((gx1 + W) / 2, 0, (gz0 + gz1) / 2), 'Door', 0.004))
        p.append(box((gx1 - gx0, 0.01, gz1 - gz0), ((gx0 + gx1) / 2, 0, (gz0 + gz1) / 2), 'Glass'))
        for side in (-1, 1):
            p.append(box((gx1 - gx0 + 0.04, 0.012, 0.02), ((gx0 + gx1) / 2, side * (T / 2 + 0.004), gz0 - 0.01), 'Frame', 0.003))
            p.append(box((gx1 - gx0 + 0.04, 0.012, 0.02), ((gx0 + gx1) / 2, side * (T / 2 + 0.004), gz1 + 0.01), 'Frame', 0.003))
    else:
        p.append(box((W, T, H - 0.004), (W / 2, 0, 0.004 + (H - 0.004) / 2), 'Door', 0.004))
        for side in (-1, 1):
            for z0, z1 in ((0.25, 0.97), (1.17, 1.98)):
                p.append(box((W - 0.3, 0.004, z1 - z0), (W / 2, side * (T / 2 + 0.001), (z0 + z1) / 2), 'Door', 0.002))
    for side in (-1, 1):
        y = side * (T / 2 + 0.012)
        p.append(cyl(0.028, 0.012, (W - 0.1, y, 1.0), 'Chrome', 16, rot=(1.5708, 0, 0)))
        p.append(box((0.13, 0.02, 0.02), (W - 0.15, side * (T / 2 + 0.04), 1.0), 'Chrome', 0.008))
        p.append(box((W - 0.06, 0.004, 0.2), (W / 2, side * (T / 2 + 0.002), 0.11), 'Steel', 0.002))
    for z in (0.25, 1.05, 1.9):
        p.append(cyl(0.012, 0.11, (0.0, 0, z), 'Chrome', 10))
    return model(name, p)


def vending(W=0.9, D=0.8, H=1.9, seed=41):
    """Mesin minuman: badan bertepi bulat, etalase kaca berlampu dengan rak & kaleng/botol, panel tombol, slot ambil, lampu merek."""
    R = rng(seed)
    p = [box((W, D, H), (0, 0, H / 2 + 0.04), 'Metal', 0.02, 3)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.025, 0.04, (sx * (W / 2 - 0.08), sy * (D / 2 - 0.08), 0.02), 'Plastic', 10))
    gx0, gx1 = -W / 2 + 0.05, W / 2 - 0.25
    p.append(box((gx1 - gx0, 0.02, 1.32), ((gx0 + gx1) / 2, -D / 2 + 0.06, 1.12), 'Glow'))
    for k in range(5):
        z = 0.56 + k * 0.26
        p.append(box((gx1 - gx0, 0.3, 0.012), ((gx0 + gx1) / 2, -D / 2 + 0.2, z), 'Steel', 0.002))
        x = gx0 + 0.05
        while x < gx1 - 0.05:
            can = R.random() < 0.6
            p.append(cyl(0.032 if can else 0.03, 0.12 if can else 0.2, (x, -D / 2 + 0.12, z + (0.06 if can else 0.1)), R.choice(('Can1', 'Can2', 'Can3', 'Book3')), 14))
            x += 0.085
    p.append(box((gx1 - gx0 + 0.02, 0.012, 1.34), ((gx0 + gx1) / 2, -D / 2 - 0.004, 1.12), 'Glass'))
    px = W / 2 - 0.13
    p.append(box((0.2, 0.012, 0.36), (px, -D / 2 - 0.004, 1.25), 'Plastic', 0.004))
    for r_ in range(4):
        for c_ in range(3):
            p.append(box((0.035, 0.01, 0.03), (px - 0.05 + c_ * 0.05, -D / 2 - 0.012, 1.15 + r_ * 0.055), 'Chrome', 0.003))
    p.append(box((0.12, 0.012, 0.05), (px, -D / 2 - 0.012, 1.41), 'GlowBlue'))
    p.append(box((0.04, 0.014, 0.1), (px, -D / 2 - 0.012, 0.95), 'Chrome', 0.003))
    p.append(box((W - 0.3, 0.03, 0.16), (-0.05, -D / 2 - 0.006, 0.28), 'Plastic', 0.01))
    p.append(box((W - 0.06, 0.012, 0.12), (0, -D / 2 - 0.004, H - 0.06), 'Glow'))
    return model('vending', p)


def door_casing(name, W=1.1, H=2.2, wall=0.15):
    """Kusen pintu berprofil: kusen dalam (jamb) menutup tebal dinding, list penahan daun, architrave membulat + bead
    di kedua muka dinding, kepala kusen menyambung siku. Pusat di tengah lubang (x), tengah tebal dinding (y), lantai (z)."""
    p = []
    a, at = 0.075, 0.018          # lebar & tebal architrave
    d = wall + 0.004              # jamb sedikit lebih tebal dari dinding
    for sx in (-1, 1):
        p.append(box((0.018, d, H), (sx * (W / 2 - 0.009), 0, H / 2), 'Casing', 0.002))
        p.append(box((0.012, 0.03, H - 0.01), (sx * (W / 2 - 0.024), 0.038, (H - 0.01) / 2), 'Casing', 0.002))
    p.append(box((W, d, 0.018), (0, 0, H - 0.009), 'Casing', 0.002))
    p.append(box((W - 0.03, 0.03, 0.012), (0, 0.038, H - 0.024), 'Casing', 0.002))
    for side in (-1, 1):
        y = side * (wall / 2 + at / 2)
        for sx in (-1, 1):
            p.append(box((a, at, H + a), (sx * (W / 2 + a / 2), y, (H + a) / 2), 'Casing', 0.007, 3))
            p.append(cyl(0.007, H, (sx * (W / 2 + 0.006), y + side * at * 0.4, H / 2), 'Casing', 8))
        p.append(box((W + 2 * a, at, a), (0, y, H + a / 2), 'Casing', 0.007, 3))
        p.append(cyl(0.007, W + 0.012, (0, y + side * at * 0.4, H + 0.006), 'Casing', 8, rot=(0, 1.5708, 0)))
        for sx in (-1, 1):  # plint kecil di kaki architrave
            p.append(box((a + 0.01, at + 0.008, 0.12), (sx * (W / 2 + a / 2), y + side * 0.003, 0.06), 'Casing', 0.004))
    return model(name, p)


def kitchen_counter(name, sink=False, W=1.0, D=0.62):
    """Konter dapur: kabinet 2 pintu bertepi, celah, pegangan bar krom, plint mundur, puncak batu ber-overhang (+ bak cuci & keran)."""
    p = [box((W - 0.004, D - 0.04, 0.1), (0, 0.02, 0.05), 'Metal', 0.004)]
    p.append(box((W - 0.004, D - 0.03, 0.74), (0, 0.015, 0.47), 'Laminate', 0.004))
    for sx in (-1, 1):
        p.append(box((W / 2 - 0.008, 0.018, 0.72), (sx * W / 4, -D / 2 + 0.012, 0.47), 'Laminate', 0.003))
        p.append(box((0.012, 0.025, 0.16), (sx * 0.04, -D / 2 - 0.006, 0.68), 'Chrome', 0.004))
    p.append(box((W + 0.004, D + 0.02, 0.04), (0, 0, 0.88), 'Stone', 0.006, 2))
    if sink:
        p.append(box((0.5, 0.36, 0.006), (0, 0.02, 0.9005), 'Steel', 0.002))
        p.append(box((0.46, 0.32, 0.004), (0, 0.02, 0.902), 'Metal'))
        p.append(cyl(0.015, 0.3, (0, 0.24, 1.05), 'Chrome', 12))
        p.append(box((0.025, 0.18, 0.025), (0, 0.16, 1.19), 'Chrome', 0.01))
    return model(name, p)


def wall_cabinet(W=1.0, D=0.35, H=0.7):
    p = [box((W - 0.004, D, H), (0, 0, H / 2), 'Laminate', 0.004)]
    for sx in (-1, 1):
        p.append(box((W / 2 - 0.008, 0.018, H - 0.01), (sx * W / 4, -D / 2 - 0.009, H / 2), 'Laminate', 0.003))
        p.append(box((0.012, 0.025, 0.14), (sx * 0.04, -D / 2 - 0.028, 0.1), 'Chrome', 0.004))
    return model('wall_cabinet', p)


def photocopier():
    p = [box((0.68, 0.62, 0.62), (0, 0, 0.31 + 0.06), 'Laminate', 0.012, 2)]
    for k in range(3):
        p.append(box((0.62, 0.012, 0.14), (0, -0.316, 0.16 + k * 0.17), 'Laminate', 0.004))
        p.append(box((0.2, 0.02, 0.02), (0, -0.33, 0.21 + k * 0.17), 'Metal', 0.006))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.025, 0.06, (sx * 0.28, sy * 0.25, 0.03), 'Plastic', 10))
    p.append(box((0.7, 0.6, 0.22), (0, 0.02, 0.79), 'Laminate', 0.015, 2))
    p.append(box((0.5, 0.36, 0.006), (0.04, 0.04, 0.903), 'Glass'))
    p.append(box((0.62, 0.46, 0.04), (0, 0.04, 0.92), 'Metal', 0.01, 2, rot=(0.0, 0, 0)))
    p.append(box((0.22, 0.12, 0.03), (-0.2, -0.29, 0.92), 'Plastic', 0.006, rot=(-0.4, 0, 0)))
    p.append(box((0.12, 0.004, 0.06), (-0.2, -0.335, 0.935), 'GlowBlue', rot=(-0.4, 0, 0)))
    p.append(box((0.3, 0.26, 0.012), (0.42, -0.02, 0.78), 'Metal', 0.004))
    return model('photocopier', p)


def art_frame(name, W, H):
    """Lukisan berbingkai: bingkai kayu bertepi bulat, passe-partout putih tulang, kanvas ber-UV (kit memasang gambar)."""
    f, d = 0.04, 0.035
    p = []
    for sx in (-1, 1):
        p.append(box((f, d, H + 2 * f), (sx * (W / 2 + f / 2), -d / 2, 0), 'Casing', 0.006, 2))
    for sz in (-1, 1):
        p.append(box((W + 2 * f, d, f), (0, -d / 2, sz * (H / 2 + f / 2)), 'Casing', 0.006, 2))
    p.append(box((W, 0.01, H), (0, -0.008, 0), 'Mat'))
    m = 0.07 if W > 0.7 else 0.055
    p.append(screen(W - 2 * m, H - 2 * m, (0, -0.017, 0), 'Art'))
    return model(name, p)


# ------------------------------------------------------------------ studio & jam dinding
def tripod_camera():
    """Tripod 3 kaki + kepala + kamera video (badan, lensa, jendela bidik). Depan kamera = -Y."""
    p = []
    top = (0, 0, 1.3)
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.3
        p.append(rod(top, (math.cos(a) * 0.42, math.sin(a) * 0.42, 0.0), 0.014, 'Metal', 8, r2=0.01))
    p.append(cyl(0.012, 0.5, (0, 0, 1.05), 'Metal', 8))
    p.append(cyl(0.05, 0.08, (0, 0, 1.34), 'Plastic', 16))
    p.append(box((0.12, 0.3, 0.16), (0, 0.02, 1.46), 'Plastic', 0.015, 2))
    p.append(cyl(0.05, 0.14, (0, -0.19, 1.47), 'Plastic', 20, rot=(math.pi / 2, 0, 0)))
    p.append(cyl(0.042, 0.004, (0, -0.262, 1.47), 'Glass', 20, rot=(math.pi / 2, 0, 0)))
    p.append(box((0.05, 0.1, 0.05), (0.06, 0.12, 1.56), 'Plastic', 0.008))
    p.append(rod((0, 0.15, 1.4), (0, 0.55, 1.2), 0.01, 'Metal', 8))
    return model('tripod_camera', p)


def softbox_light():
    p = []
    top = (0, 0, 1.6)
    for k in range(3):
        a = k * 2 * math.pi / 3
        p.append(rod((0, 0, 0.5), (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.0), 0.012, 'Metal', 8))
    p.append(cyl(0.014, 1.2, (0, 0, 1.1), 'Metal', 8))
    p.append(cyl(0.3, 0.32, (0, -0.1, 1.85), 'Plastic', 4, rot=(math.pi / 2, 0, math.pi / 4), r2=0.08))
    p.append(box((0.4, 0.006, 0.4), (0, -0.265, 1.85), 'Glow'))
    p.append(cyl(0.04, 0.12, top, 'Metal', 10))
    return model('softbox_light', p)


def wall_clock(R=0.17):
    """Jam dinding: bingkai bulat, muka terang, 12 penanda, jarum jam/menit/detik. Menempel ke dinding di +Y."""
    p = [torus(R, 0.018, (0, -0.02, 0), 'Metal', rot=(math.pi / 2, 0, 0), seg=40, ring=8)]
    p.append(cyl(R - 0.005, 0.02, (0, -0.012, 0), 'Mat', 40, rot=(math.pi / 2, 0, 0)))
    for k in range(12):
        a = k * math.pi / 6
        L = 0.03 if k % 3 == 0 else 0.016
        p.append(box((0.008, 0.004, L), (math.sin(a) * (R - 0.03), -0.024, math.cos(a) * (R - 0.03)), 'Plastic', rot=(0, -a, 0)))
    for L, w, a in ((0.085, 0.012, 1.9), (0.125, 0.008, -0.6)):
        p.append(box((w, 0.004, L), (math.sin(a) * L / 2, -0.028, math.cos(a) * L / 2), 'Plastic', rot=(0, -a, 0)))
    p.append(box((0.003, 0.003, 0.13), (math.sin(2.6) * 0.055, -0.031, math.cos(2.6) * 0.055), 'Can1', rot=(0, -2.6, 0)))
    p.append(cyl(0.008, 0.01, (0, -0.03, 0), 'Plastic', 10, rot=(math.pi / 2, 0, 0)))
    return model('wall_clock', p)


# ------------------------------------------------------------------ papan, flip chart, TV, APAR, tempat sampah
def whiteboard(name, mobile):
    """Papan tulis: bingkai aluminium, baki spidol; beroda (2 tiang, kaki T, roda) atau menempel dinding (pusat di 0)."""
    W, H = (1.56, 1.05) if mobile else (1.8, 1.1)
    zc = 1.325 if mobile else 0.0
    yb = 0.0 if mobile else -0.02
    p = [box((W, 0.02, H), (0, yb, zc), 'Board', 0.002)]
    for sz in (-1, 1):
        p.append(box((W + 0.03, 0.03, 0.022), (0, yb, zc + sz * (H / 2 + 0.008)), 'Frame', 0.006, 2))
    for sx in (-1, 1):
        p.append(box((0.022, 0.03, H + 0.03), (sx * (W / 2 + 0.008), yb, zc), 'Frame', 0.006, 2))
    p.append(box((W * 0.7, 0.07, 0.02), (0, yb - 0.04, zc - H / 2 - 0.02), 'Frame', 0.006))
    for k in range(3):
        p.append(cyl(0.008, 0.12, (-0.2 + k * 0.1, yb - 0.05, zc - H / 2 - 0.0), ('Can1', 'Can2', 'Plastic')[k], 8, rot=(0, math.pi / 2, 0)))
    if mobile:
        for sx in (-1, 1):
            x = sx * (W / 2 + 0.04)
            p.append(box((0.035, 0.035, 1.9), (x, 0, 0.98), 'Frame', 0.006))
            p.append(box((0.04, 0.55, 0.04), (x, 0, 0.07), 'Frame', 0.008))
            for sy in (-1, 1):
                p.append(cyl(0.03, 0.025, (x, sy * 0.25, 0.03), 'Plastic', 12, rot=(0, math.pi / 2, 0)))
    return model(name, p)


def flipchart():
    p = []
    for x, y in ((-0.32, -0.12), (0.32, -0.12), (0.0, 0.32)):
        p.append(rod((x * 0.8, y * 0.3, 1.75), (x, y, 0.0), 0.014, 'Wood', 8))
    p.append(box((0.78, 0.02, 1.0), (0, -0.07, 1.35), 'Board', 0.004, rot=(-0.12, 0, 0)))
    p.append(screen(0.7, 0.92, (0, -0.085, 1.35), 'Chart'))
    p[-1].rotation_euler = (1.5708 - 0.12, 0, 0)
    p.append(box((0.82, 0.03, 0.03), (0, -0.04, 1.86), 'Metal', 0.006, rot=(-0.12, 0, 0)))
    p.append(box((0.7, 0.06, 0.02), (0, -0.13, 0.84), 'Wood', 0.004))
    return model('flipchart', p)


def tv_panel(name, rolling):
    p = [box((1.22, 0.035, 0.71), (0, 0.0, 1.45 if rolling else 0.0), 'Plastic', 0.004)]
    zc = 1.45 if rolling else 0.0
    p.append(screen(1.19, 0.68, (0, -0.0185, zc)))
    p.append(box((0.4, 0.03, 0.25), (0, 0.03, zc), 'Metal', 0.01))
    if rolling:
        p.append(box((0.06, 0.04, 1.5), (0, 0.06, 0.82), 'Metal', 0.008))
        p.append(box((0.7, 0.5, 0.04), (0, 0.06, 0.07), 'Metal', 0.01))
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.append(cyl(0.03, 0.025, (sx * 0.3, 0.06 + sy * 0.2, 0.03), 'Plastic', 12, rot=(0, math.pi / 2, 0)))
    return model(name, p)


def fire_extinguisher():
    p = [cyl(0.075, 0.42, (0, 0, 0.23), 'Red', 24, bevel=0.01)]
    p.append(sphere(0.075, (0, 0, 0.44), 'Red', scale=(1, 1, 0.6), segs=20, rings=8))
    p.append(cyl(0.022, 0.06, (0, 0, 0.5), 'Metal', 12))
    p.append(box((0.03, 0.14, 0.015), (0, 0.04, 0.545), 'Metal', 0.004, rot=(0.25, 0, 0)))
    p.append(box((0.03, 0.12, 0.012), (0, 0.03, 0.525), 'Metal', 0.004))
    p.append(rod((0, -0.02, 0.52), (0.07, -0.09, 0.3), 0.009, 'Plastic', 8))
    p.append(box((0.09, 0.01, 0.12), (0, -0.075, 0.26), 'Mat', 0.002))
    p.append(cyl(0.078, 0.01, (0, 0, 0.02), 'Plastic', 24))
    return model('fire_extinguisher', p)


def waste_bin():
    p = [cyl(0.13, 0.4, (0, 0, 0.2), 'Metal', 24, r2=0.16, bevel=0.004)]
    p.append(torus(0.158, 0.008, (0, 0, 0.4), 'Metal', seg=32, ring=6))
    p.append(cyl(0.148, 0.004, (0, 0, 0.392), 'Plastic', 24))
    return model('waste_bin', p)


# ------------------------------------------------------------------ luar gedung
def clump(r, loc, mat, R, sub=2, jitter=0.16, scale=(1, 1, 1)):
    """Gumpalan daun: icosphere yang titiknya digeser acak (siluet tidak bulat sempurna), shading datar (low-poly rapi)."""
    import bpy as _b
    _b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = _b.context.active_object
    for v in o.data.vertices:
        k = 1 + R.uniform(-jitter, jitter)
        v.co = (v.co.x * k * scale[0], v.co.y * k * scale[1], v.co.z * k * scale[2])
    o.data.materials.append(__import__('lib').material(mat))
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    o.location = loc
    return o


def tree_round(seed=61):
    """Pohon peneduh ±4,2 m: batang meruncing bercabang, tajuk dari 11 gumpalan daun dua warna."""
    R = rng(seed)
    p = [cyl(0.16, 1.9, (0, 0, 0.95), 'Trunk', 10, r2=0.1)]
    tips = []
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        tip = (math.cos(a) * 0.75, math.sin(a) * 0.75, 2.7 + R.uniform(-0.2, 0.3))
        p.append(rod((0, 0, 1.7), tip, 0.07, 'Trunk', 8, r2=0.035))
        tips.append(tip)
    for k in range(18):
        bx, by, bz = tips[k % 4]
        c = (bx * R.uniform(0.2, 1.25), by * R.uniform(0.2, 1.25), bz + R.uniform(-0.15, 1.2))
        p.append(clump(R.uniform(0.45, 0.75), c, 'Leaf' if k % 3 else 'Leaf2', R))
    return model('tree_round', p)


def pine(seed=71):
    """Pinus ±4,3 m: batang + 6 tingkat kerucut bergerigi yang makin kecil ke atas (cabang terkulai)."""
    R = rng(seed)
    p = [cyl(0.14, 1.4, (0, 0, 0.7), 'Trunk', 8, r2=0.09)]
    z = 0.9
    for k in range(6):
        rb = 1.45 - k * 0.22
        h = 1.25 - k * 0.1
        bpy_cone = cyl(rb, h, (0, 0, z + h / 2), 'Leaf', 14, r2=0.05)
        for v in bpy_cone.data.vertices:
            if v.co.z < 0:
                f = 1 + R.uniform(-0.12, 0.12)
                v.co = (v.co.x * f, v.co.y * f, v.co.z - R.uniform(0, 0.12))
        bpy_cone.rotation_euler = (0, 0, R.uniform(0, 6.28))
        p.append(bpy_cone)
        z += h * 0.55
    return model('pine', p)


def lamp_post():
    """Lampu jalan: alas, tiang meruncing, lengan, kepala lentera dengan kaca & cahaya. Kepala menghadap -Y (depan)."""
    p = [cyl(0.16, 0.25, (0, 0, 0.125), 'Metal', 12, bevel=0.01), cyl(0.09, 0.15, (0, 0, 0.32), 'Metal', 12, r2=0.06)]
    p.append(cyl(0.055, 3.1, (0, 0, 1.95), 'Metal', 12, r2=0.04))
    p.append(rod((0, 0, 3.35), (0, -0.5, 3.5), 0.025, 'Metal', 8))
    p.append(rod((0, 0, 3.0), (0, -0.35, 3.45), 0.015, 'Metal', 8))
    p.append(cyl(0.2, 0.16, (0, -0.55, 3.48), 'Metal', 16, r2=0.06, bevel=0.005))
    p.append(cyl(0.12, 0.1, (0, -0.55, 3.35), 'Glass', 16, r2=0.17))
    p.append(cyl(0.11, 0.01, (0, -0.55, 3.3), 'Glow', 16))
    p.append(sphere(0.04, (0, 0, 3.53), 'Metal', segs=10, rings=6))
    return model('lamp_post', p)


def bench(W=1.6):
    """Bangku taman: 5 bilah dudukan + 3 bilah sandaran kayu, rangka samping besi cor dengan sandaran tangan."""
    p = []
    for k in range(5):
        p.append(box((W, 0.075, 0.03), (0, -0.2 + k * 0.085, 0.44), 'Wood', 0.008, 2))
    for k in range(3):
        p.append(box((W, 0.03, 0.08), (0, 0.24, 0.58 + k * 0.11), 'Wood', 0.008, 2, rot=(-0.18, 0, 0)))
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.08)
        p.append(rod((x, -0.22, 0.0), (x, -0.18, 0.43), 0.025, 'Metal', 8))
        p.append(rod((x, 0.22, 0.0), (x, 0.28, 0.9), 0.025, 'Metal', 8))
        p.append(box((0.04, 0.46, 0.04), (x, 0.0, 0.42), 'Metal', 0.01))
        p.append(box((0.05, 0.42, 0.04), (x, -0.02, 0.66), 'Metal', 0.015))
        p.append(rod((x, -0.22, 0.66), (x, -0.2, 0.44), 0.02, 'Metal', 8))
    return model('bench', p)


def hedge(L=2.4, seed=81):
    R = rng(seed)
    p = []
    n = 6
    for k in range(n):
        x = -L / 2 + (k + 0.5) * L / n
        p.append(clump(0.42, (x, R.uniform(-0.05, 0.05), 0.42), 'Leaf' if k % 2 else 'Leaf2', R, scale=(1.1, 0.85, 1.0)))
    return model('hedge', p)


def entrance_canopy(W=5.4, D=2.85):
    """Kanopi pintu masuk: pelat tebal bertepi fascia gelap, plafon bawah kayu bilah, 6 lampu sorot tanam bercahaya.
    Pusat sama dengan WeatherCover lama (x tengah, z −1,4…+1,45, tinggi 2,9–3,2)."""
    p = [box((W, D, 0.12), (0, -0.025, 3.14), 'Metal', 0.01, 2)]
    p.append(box((W + 0.04, D + 0.04, 0.2), (0, -0.025, 3.1), 'Metal', 0.02, 2))
    x = -W / 2 + 0.06
    while x < W / 2 - 0.05:
        p.append(box((0.06, D - 0.1, 0.03), (x, -0.025, 2.985), 'Wood', 0.006))
        x += 0.1
    for gx in (-1.6, 0, 1.6):
        for gy in (-0.6, 0.6):
            p.append(cyl(0.06, 0.012, (gx, gy - 0.025, 2.965), 'Glow', 16))
    return model('entrance_canopy', p)


def elevator_front(W=1.1, H=2.2, wall=0.15):
    """Muka lift: portal stainless kedua sisi, 2 daun pintu baja sikat dengan celah tengah & garis panel,
    tombol panggil + penunjuk lantai menyala (sisi depan -Y). Pusat: tengah lubang, tengah tebal dinding."""
    p = []
    for side in (-1, 1):
        y = side * (wall / 2 + 0.01)
        for sx in (-1, 1):
            p.append(box((0.1, 0.02, H + 0.1), (sx * (W / 2 + 0.05), y, (H + 0.1) / 2), 'Steel', 0.006, 2))
        p.append(box((W + 0.2, 0.02, 0.1), (0, y, H + 0.05), 'Steel', 0.006, 2))
    for sx in (-1, 1):
        p.append(box((0.012, wall + 0.01, H), (sx * (W / 2 - 0.006), 0, H / 2), 'Steel', 0.002))
    p.append(box((W, wall + 0.01, 0.012), (0, 0, H - 0.006), 'Steel', 0.002))
    for sx in (-1, 1):
        x = sx * (W / 4 + 0.002)
        p.append(box((W / 2 - 0.016, 0.03, H - 0.02), (x, -0.01, H / 2 - 0.005), 'Steel', 0.003))
        for z in (0.7, 1.5):
            p.append(box((W / 2 - 0.06, 0.002, 0.006), (x, -0.026, z), 'Metal'))
    p.append(box((0.09, 0.012, 0.2), (W / 2 + 0.2, -wall / 2 - 0.016, 1.1), 'Steel', 0.004))
    for z in (1.05, 1.15):
        p.append(cyl(0.016, 0.008, (W / 2 + 0.2, -wall / 2 - 0.024, z), 'GlowBlue' if z > 1.1 else 'Glow', 14, rot=(math.pi / 2, 0, 0)))
    p.append(box((0.3, 0.012, 0.08), (0, -wall / 2 - 0.022, H + 0.19), 'Plastic', 0.004))
    p.append(box((0.12, 0.004, 0.04), (0, -wall / 2 - 0.03, H + 0.19), 'Can1'))
    return model('elevator_front', p)


# ------------------------------------------------------------------ plafon, AC, bollard, papan gabus
def downlight():
    """Lampu sorot tanam bulat (pusat di plafon, menggantung ke -Z): cincin trim + reflektor + cahaya."""
    p = [cyl(0.11, 0.012, (0, 0, -0.006), 'Laminate', 32, bevel=0.003)]
    p.append(torus(0.1, 0.008, (0, 0, -0.012), 'Chrome', seg=32, ring=6))
    p.append(cyl(0.088, 0.003, (0, 0, -0.0145), 'Glow', 24))
    return model('downlight', p)


def panel_light(S=0.6):
    p = [box((S + 0.03, S + 0.03, 0.015), (0, 0, -0.0075), 'Frame', 0.004)]
    p.append(box((S - 0.02, S - 0.02, 0.004), (0, 0, -0.016), 'Glow'))
    return model('panel_light', p)


def ac_cassette(S=0.9):
    """AC kaset plafon: badan putih, kisi tengah, 4 lubang hembus berbilah di keempat sisi."""
    p = [box((S, S, 0.06), (0, 0, -0.03), 'Laminate', 0.012, 2)]
    p.append(box((0.42, 0.42, 0.006), (0, 0, -0.062), 'Grille', 0.002))
    for k in range(4):
        a = k * math.pi / 2
        cx, cy = math.cos(a) * 0.33, math.sin(a) * 0.33
        size = (0.5, 0.07, 0.006) if k % 2 else (0.07, 0.5, 0.006)
        p.append(box(size, (cx, cy, -0.062), 'Plastic', 0.002))
    return model('ac_cassette', p)


def ac_split(W=0.9):
    """AC dinding (split): badan membulat, celah hembus berbilah di bawah, lampu indikator."""
    p = [box((W, 0.22, 0.28), (0, 0.11, 0.14), 'Laminate', 0.04, 4)]
    p.append(box((W - 0.12, 0.02, 0.05), (0, -0.0, 0.05), 'Grille', 0.006))
    p.append(box((W - 0.14, 0.04, 0.012), (0, -0.01, 0.04), 'Laminate', 0.004, rot=(0.5, 0, 0)))
    p.append(cyl(0.006, 0.004, (W / 2 - 0.08, -0.002, 0.2), 'GlowBlue', 10, rot=(math.pi / 2, 0, 0)))
    return model('ac_split', p)


def bollard():
    p = [cyl(0.07, 0.85, (0, 0, 0.425), 'Steel', 20, bevel=0.004)]
    p.append(sphere(0.07, (0, 0, 0.85), 'Steel', scale=(1, 1, 0.45), segs=20, rings=8))
    p.append(cyl(0.072, 0.04, (0, 0, 0.7), 'Glow', 20))
    p.append(cyl(0.11, 0.02, (0, 0, 0.01), 'Metal', 20))
    return model('bollard', p)


def corkboard(W=1.26, H=0.86, seed=91):
    """Papan gabus: bingkai kayu bertepi bulat, gabus, kertas & catatan tertusuk paku warna."""
    R = rng(seed)
    p = []
    for sx in (-1, 1):
        p.append(box((0.03, 0.03, H), (sx * (W / 2 - 0.015), -0.015, H / 2 - 0.03), 'Wood', 0.006, 2))
    for z in (-0.03 + 0.015, H - 0.045):
        p.append(box((W, 0.03, 0.03), (0, -0.015, z), 'Wood', 0.006, 2))
    p.append(box((W - 0.06, 0.012, H - 0.06), (0, -0.01, H / 2 - 0.03), 'Cork'))
    for k in range(7):
        w, h = R.choice(((0.21, 0.29), (0.15, 0.1), (0.075, 0.075)))
        x, z = R.uniform(-W / 2 + 0.16, W / 2 - 0.16), R.uniform(0.15, H - 0.2)
        m = 'Note' if w < 0.1 else 'Paper'
        p.append(box((w, 0.002, h), (x, -0.018, z), m, rot=(0, R.uniform(-0.08, 0.08), 0)))
        p.append(sphere(0.008, (x, -0.022, z + h / 2 - 0.02), R.choice(('Can1', 'Can2', 'Can3')), segs=8, rings=4))
    return model('corkboard', p)


# ------------------------------------------------------------------ barang kecil meja & plafon
def desk_lamp():
    """Lampu meja berlengan: alas bulat, 2 lengan bersendi, kap kerucut dengan cahaya (menghadap depan-bawah)."""
    p = [cyl(0.075, 0.02, (0, 0, 0.01), 'Metal', 24, bevel=0.004)]
    a = (0, 0.02, 0.02); b = (0, -0.02, 0.27); c = (0, -0.2, 0.42)
    p.append(rod(a, b, 0.008, 'Metal', 8)); p.append(rod(b, c, 0.008, 'Metal', 8))
    p.append(sphere(0.014, b, 'Chrome', segs=10, rings=6))
    p.append(cyl(0.07, 0.11, (0, -0.24, 0.38), 'Metal', 20, r2=0.025, rot=(-0.6, 0, 0)))
    p.append(cyl(0.06, 0.004, (0, -0.268, 0.335), 'Glow', 16, rot=(-0.6, 0, 0)))
    return model('desk_lamp', p)


def desk_phone():
    p = [box((0.2, 0.2, 0.05), (0, 0, 0.03), 'Plastic', 0.012, 2, rot=(0.15, 0, 0))]
    p.append(box((0.05, 0.19, 0.035), (-0.06, 0.0, 0.07), 'Plastic', 0.015, 3, rot=(0.15, 0, 0)))
    for r_ in range(4):
        for c_ in range(3):
            p.append(box((0.018, 0.016, 0.006), (0.02 + c_ * 0.025, -0.05 + r_ * 0.025, 0.058 + r_ * 0.004), 'Keys'))
    p.append(box((0.06, 0.03, 0.004), (0.045, 0.06, 0.07), 'GlowBlue', rot=(0.15, 0, 0)))
    return model('desk_phone', p)


def headphones():
    p = [torus(0.085, 0.01, (0, 0, 0.1), 'Plastic', rot=(math.pi / 2, 0, 0), seg=24, ring=6)]
    for sx in (-1, 1):
        p.append(cyl(0.045, 0.035, (sx * 0.085, 0, 0.03), 'Plastic', 18, rot=(0, math.pi / 2, 0), bevel=0.008))
    return model('headphones', p)


def security_camera():
    """CCTV: pelat dinding, lengan, badan peluru dengan kap & lensa. Menempel di +Y, mengarah ke -Y bawah."""
    p = [box((0.08, 0.02, 0.12), (0, 0.01, 0), 'Laminate', 0.006)]
    p.append(rod((0, 0.0, 0), (0, -0.12, -0.03), 0.012, 'Laminate', 8))
    p.append(cyl(0.035, 0.2, (0, -0.2, -0.05), 'Laminate', 16, rot=(math.pi / 2 + 0.3, 0, 0), bevel=0.006))
    p.append(box((0.09, 0.22, 0.01), (0, -0.2, -0.008), 'Laminate', 0.004, rot=(0.3, 0, 0)))
    p.append(cyl(0.022, 0.006, (0, -0.296, -0.08), 'Glass', 14, rot=(math.pi / 2 + 0.3, 0, 0)))
    return model('security_camera', p)


def smoke_detector():
    p = [cyl(0.06, 0.03, (0, 0, -0.015), 'Laminate', 24, bevel=0.008)]
    p.append(cyl(0.004, 0.003, (0.03, 0, -0.031), 'Can1', 8))
    return model('smoke_detector', p)


def projector():
    p = [box((0.3, 0.24, 0.09), (0, 0, 0.045), 'Laminate', 0.02, 3)]
    p.append(cyl(0.035, 0.03, (0.08, -0.125, 0.045), 'Plastic', 18, rot=(math.pi / 2, 0, 0)))
    p.append(cyl(0.028, 0.004, (0.08, -0.141, 0.045), 'Glass', 18, rot=(math.pi / 2, 0, 0)))
    for k in range(6):
        p.append(box((0.004, 0.1, 0.05), (-0.06 + k * 0.016, -0.121, 0.045), 'Grille'))
    return model('projector', p)


# ------------------------------------------------------------------ kardus & barang kecil meja
def cardboard_box(name, W=0.45, D=0.38, H=0.32, open_=False):
    """Kardus: badan bertepi lembut, lakban di tengah tutup & sisi, garis lipatan tutup (atau tutup terbuka)."""
    p = [box((W, D, H), (0, 0, H / 2), 'Cardboard', 0.004)]
    if open_:
        for sy in (-1, 1):
            p.append(box((W - 0.01, D / 2, 0.004), (0, sy * (D / 2 + D / 4 * 0.9), H + 0.05), 'Cardboard', 0.001, rot=(sy * 0.9, 0, 0)))
    else:
        p.append(box((0.05, D + 0.004, 0.002), (0, 0, H + 0.001), 'Tape'))
        for sy in (-1, 1):
            p.append(box((0.05, 0.002, 0.08), (0, sy * (D / 2 + 0.001), H - 0.04), 'Tape'))
        p.append(box((W - 0.02, 0.002, 0.001), (0, 0, H + 0.0015), 'Metal'))
    return model(name, p)


def stapler():
    p = [box((0.04, 0.16, 0.02), (0, 0, 0.01), 'Plastic', 0.006, 2)]
    p.append(box((0.036, 0.15, 0.028), (0, -0.004, 0.034), 'Can1', 0.01, 3, rot=(0.06, 0, 0)))
    return model('stapler', p)


def calculator():
    p = [box((0.09, 0.15, 0.015), (0, 0, 0.0075), 'Plastic', 0.004, rot=(0.05, 0, 0))]
    p.append(box((0.07, 0.035, 0.002), (0, 0.045, 0.017), 'Screen'))
    for r_ in range(4):
        for c_ in range(4):
            p.append(box((0.014, 0.012, 0.004), (-0.025 + c_ * 0.017, -0.05 + r_ * 0.019, 0.016), 'Keys'))
    return model('calculator', p)


def router():
    p = [box((0.2, 0.14, 0.035), (0, 0, 0.0175), 'Plastic', 0.012, 3)]
    for sx in (-1, 1):
        p.append(cyl(0.005, 0.16, (sx * 0.08, 0.06, 0.11), 'Plastic', 8, rot=(sx * 0.2, 0, 0)))
    for k in range(4):
        p.append(cyl(0.003, 0.002, (-0.04 + k * 0.025, -0.071, 0.02), 'GlowGreen' if k else 'GlowBlue', 8, rot=(math.pi / 2, 0, 0)))
    return model('router', p)


def speaker():
    p = [box((0.11, 0.13, 0.2), (0, 0, 0.1), 'Plastic', 0.012, 3)]
    p.append(cyl(0.04, 0.006, (0, -0.066, 0.075), 'Grille', 20, rot=(math.pi / 2, 0, 0)))
    p.append(cyl(0.018, 0.006, (0, -0.066, 0.155), 'Grille', 16, rot=(math.pi / 2, 0, 0)))
    return model('speaker', p)


def pen_cup():
    R = rng(51)
    p = [cyl(0.04, 0.1, (0, 0, 0.05), 'Metal', 20, bevel=0.003)]
    for k in range(6):
        a = k * 1.05
        p.append(rod((math.cos(a) * 0.015, math.sin(a) * 0.015, 0.02), (math.cos(a) * 0.035, math.sin(a) * 0.035, 0.17 + R.uniform(-0.02, 0.02)), 0.004, R.choice(('Can1', 'Can2', 'Plastic', 'Can3')), 6))
    return model('pen_cup', p)


# ---- batch 2026-11-29: dapur kecil, gelas, laptop, toilet, dokumen, layar proyektor, panel listrik
def microwave():
    p = [box((0.5, 0.38, 0.29), (0, 0, 0.15), 'Metal', 0.012, 3)]
    p.append(box((0.34, 0.006, 0.21), (-0.065, -0.19, 0.15), 'Grille', 0.004))
    p.append(box((0.3, 0.004, 0.17), (-0.065, -0.1935, 0.15), 'Glass'))
    p.append(box((0.016, 0.02, 0.17), (0.125, -0.2, 0.15), 'Chrome', 0.006))
    p.append(box((0.1, 0.004, 0.25), (0.19, -0.191, 0.15), 'Plastic', 0.002))
    p.append(box((0.07, 0.003, 0.025), (0.19, -0.1935, 0.25), 'GlowBlue'))
    for r_ in range(3):
        for c_ in range(2):
            p.append(box((0.025, 0.004, 0.016), (0.175 + c_ * 0.03, -0.1935, 0.2 - r_ * 0.028), 'Keys', 0.002))
    p.append(cyl(0.02, 0.012, (0.19, -0.197, 0.075), 'Chrome', 16, rot=(math.pi / 2, 0, 0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.012, 0.008, (sx * 0.21, sy * 0.15, 0.004), 'Plastic', 8))
    return model('microwave', p)


def espresso():
    p = [box((0.26, 0.17, 0.36), (0, 0.065, 0.18), 'Metal', 0.012, 3)]
    p.append(box((0.26, 0.3, 0.07), (0, 0, 0.325), 'Metal', 0.012, 3))
    p.append(box((0.24, 0.13, 0.025), (0, -0.085, 0.0125), 'Chrome', 0.004))
    for k in range(6):
        p.append(box((0.2, 0.006, 0.002), (0, -0.135 + k * 0.018, 0.026), 'Grille'))
    p.append(cyl(0.032, 0.03, (0, -0.1, 0.275), 'Chrome', 20))
    p.append(cyl(0.03, 0.02, (0, -0.1, 0.25), 'Chrome', 20))
    p.append(rod((0, -0.12, 0.25), (0, -0.23, 0.235), 0.01, 'Plastic', 10))
    p.append(cyl(0.028, 0.055, (0, -0.1, 0.053), 'Ceramic', 20, bevel=0.003))
    p.append(rod((0.09, -0.12, 0.29), (0.1, -0.15, 0.12), 0.004, 'Chrome', 8))
    p.append(cyl(0.022, 0.006, (-0.07, -0.152, 0.325), 'Chrome', 20, rot=(math.pi / 2, 0, 0)))
    p.append(cyl(0.018, 0.002, (-0.07, -0.156, 0.325), 'Paper', 20, rot=(math.pi / 2, 0, 0)))
    p.append(box((0.022, 0.006, 0.012), (0.05, -0.152, 0.325), 'GlowGreen'))
    return model('espresso', p)


def coffee_drip():
    p = [box((0.2, 0.24, 0.03), (0, 0, 0.015), 'Plastic', 0.008, 3)]
    p.append(box((0.2, 0.09, 0.34), (0, 0.075, 0.17), 'Plastic', 0.01, 3))
    p.append(box((0.2, 0.24, 0.08), (0, 0, 0.3), 'Plastic', 0.012, 3))
    p.append(cyl(0.066, 0.13, (0, -0.04, 0.095), 'Glass', 24, r2=0.055))
    p.append(cyl(0.062, 0.06, (0, -0.04, 0.06), 'Coffee', 24, r2=0.06))
    p.append(cyl(0.058, 0.012, (0, -0.04, 0.165), 'Plastic', 24))
    p.append(box((0.015, 0.03, 0.09), (0.075, -0.04, 0.1), 'Plastic', 0.005))
    p.append(box((0.03, 0.004, 0.012), (0, -0.121, 0.3), 'Red'))
    return model('coffee_drip', p)


def kettle():
    p = [cyl(0.09, 0.022, (0, 0, 0.011), 'Plastic', 28, bevel=0.004)]
    p.append(cyl(0.078, 0.2, (0, 0, 0.122), 'Steel', 28, r2=0.06, bevel=0.006))
    p.append(cyl(0.06, 0.016, (0, 0, 0.228), 'Plastic', 24, bevel=0.004))
    p.append(cyl(0.012, 0.01, (0, 0, 0.24), 'Plastic', 12))
    for a, b_ in (((-0.07, 0, 0.06), (-0.115, 0, 0.08)), ((-0.115, 0, 0.08), (-0.11, 0, 0.2)), ((-0.11, 0, 0.2), (-0.055, 0, 0.22))):
        p.append(rod(a, b_, 0.013, 'Plastic', 10))
    p.append(rod((0.06, 0, 0.17), (0.105, 0, 0.215), 0.016, 'Steel', 12, r2=0.01))
    return model('kettle', p)


def toaster():
    p = [prism(rounded_rect(0.28, 0.16, 0.05), 0.012, 0.19, 'Steel', bevel=0.008, name='toaster')]
    p.append(prism(rounded_rect(0.29, 0.17, 0.05), 0, 0.014, 'Plastic', name='toasterbase'))
    for sy in (-0.035, 0.035):
        p.append(box((0.2, 0.026, 0.004), (0, sy, 0.19), 'Plastic', 0.002))
    p.append(box((0.03, 0.02, 0.016), (0.15, 0, 0.13), 'Plastic', 0.004))
    p.append(cyl(0.012, 0.01, (-0.06, -0.083, 0.06), 'Plastic', 12, rot=(math.pi / 2, 0, 0)))
    return model('toaster', p)


def blender_jar():
    p = [box((0.16, 0.16, 0.11), (0, 0, 0.055), 'Plastic', 0.025, 4)]
    p.append(cyl(0.058, 0.22, (0, 0, 0.22), 'Glass', 20, r2=0.075))
    p.append(cyl(0.078, 0.022, (0, 0, 0.34), 'Plastic', 20, bevel=0.004))
    p.append(cyl(0.018, 0.012, (0, -0.082, 0.055), 'Chrome', 16, rot=(math.pi / 2, 0, 0)))
    p.append(box((0.02, 0.05, 0.12), (0.085, 0, 0.21), 'Plastic', 0.006))
    return model('blender_jar', p)


def mug():
    p = [cyl(0.04, 0.095, (0, 0, 0.0475), 'Ceramic', 24, bevel=0.004)]
    p.append(cyl(0.035, 0.002, (0, 0, 0.0955), 'Coffee', 24))
    p.append(torus(0.026, 0.007, (0.045, 0, 0.05), 'Ceramic', rot=(math.pi / 2, 0, 0), seg=16, ring=8))
    return model('mug', p)


def cup_paper(name, open_=False):
    p = [cyl(0.032, 0.11, (0, 0, 0.055), 'Paper', 20, r2=0.045)]
    p.append(cyl(0.0395, 0.045, (0, 0, 0.06), 'Cardboard', 20, r2=0.0435))
    if open_:
        p.append(cyl(0.042, 0.002, (0, 0, 0.1), 'Coffee', 20))
    else:
        p.append(cyl(0.047, 0.012, (0, 0, 0.115), 'Shell', 20, r2=0.04))
        p.append(box((0.012, 0.006, 0.002), (0, -0.03, 0.121), 'Plastic'))
    return model(name, p)


def laptop():
    p = [prism(rounded_rect(0.33, 0.23, 0.012), 0, 0.015, 'Steel', bevel=0.003, name='lapbase')]
    p.append(box((0.28, 0.1, 0.002), (0, 0.02, 0.0155), 'Keys'))
    p.append(box((0.11, 0.065, 0.001), (0, -0.075, 0.0155), 'Grille'))
    hinge = mathutils.Vector((0, 0.112, 0.015))
    a = -0.32
    R = mathutils.Matrix.Rotation(a, 3, 'X')

    def lid(o, local, base_rot=0.0):
        o.location = hinge + R @ mathutils.Vector(local)
        o.rotation_euler = (base_rot + a, 0, 0)
        return o
    p.append(lid(box((0.33, 0.007, 0.225), (0, 0, 0), 'Steel', 0.003), (0, 0.0035, 0.1125)))
    p.append(lid(box((0.322, 0.002, 0.217), (0, 0, 0), 'Plastic'), (0, -0.0005, 0.1125)))
    p.append(lid(screen(0.3, 0.188, (0, 0, 0)), (0, -0.0018, 0.116), math.pi / 2))
    return model('laptop', p)


def paper_shredder():
    p = [prism(rounded_rect(0.36, 0.26, 0.03), 0, 0.45, 'Plastic', bevel=0.005, name='shbin')]
    p.append(box((0.22, 0.004, 0.2), (0, -0.131, 0.22), 'Glass'))
    p.append(prism(rounded_rect(0.38, 0.28, 0.03), 0.45, 0.56, 'Keys', bevel=0.006, name='shhead'))
    p.append(box((0.25, 0.008, 0.003), (0, 0, 0.5605), 'Grille'))
    p.append(cyl(0.01, 0.004, (0.14, -0.08, 0.561), 'GlowGreen', 10))
    p.append(box((0.08, 0.02, 0.012), (0, -0.14, 0.43), 'Keys', 0.004))
    return model('paper_shredder', p)


def hand_dryer():
    p = [prism(rounded_rect(0.28, 0.16, 0.055, 0, -0.08), 0, 0.3, 'Shell', bevel=0.012, seg=3, name='dryer')]
    p.append(cyl(0.028, 0.045, (0, -0.11, -0.015), 'Chrome', 16))
    p.append(box((0.04, 0.003, 0.012), (0, -0.161, 0.08), 'Grille'))
    p.append(box((0.2, 0.002, 0.004), (0, -0.161, 0.25), 'Steel'))
    return model('hand_dryer', p)


def paper_towel():
    p = [prism(rounded_rect(0.3, 0.12, 0.035, 0, -0.06), 0, 0.38, 'Shell', bevel=0.01, seg=3, name='towel')]
    p.append(box((0.12, 0.003, 0.03), (0, -0.1205, 0.28), 'Grille'))
    p.append(box((0.22, 0.006, 0.008), (0, -0.06, 0.002), 'Grille'))
    p.append(box((0.19, 0.002, 0.07), (0, -0.06, -0.035), 'Paper'))
    return model('paper_towel', p)


def soap_dispenser():
    p = [prism(rounded_rect(0.11, 0.09, 0.025, 0, -0.045), 0, 0.2, 'Shell', bevel=0.008, seg=3, name='soap')]
    p.append(box((0.05, 0.003, 0.08), (0, -0.0905, 0.12), 'Glass'))
    p.append(box((0.07, 0.02, 0.035), (0, -0.092, 0.035), 'Chrome', 0.006))
    p.append(cyl(0.006, 0.012, (0, -0.06, -0.004), 'Plastic', 8))
    return model('soap_dispenser', p)


def toilet_paper():
    p = [box((0.16, 0.012, 0.07), (0, -0.006, 0), 'Chrome', 0.004)]
    for sx in (-1, 1):
        p.append(rod((sx * 0.065, -0.01, 0), (sx * 0.065, -0.075, -0.02), 0.006, 'Chrome', 8))
    p.append(cyl(0.006, 0.14, (0, -0.075, -0.02), 'Chrome', 8, rot=(0, math.pi / 2, 0)))
    p.append(cyl(0.058, 0.11, (0, -0.075, -0.02), 'Paper', 28, rot=(0, math.pi / 2, 0)))
    p.append(cyl(0.02, 0.112, (0, -0.075, -0.02), 'Cardboard', 12, rot=(0, math.pi / 2, 0)))
    p.append(box((0.106, 0.002, 0.09), (0, -0.133, -0.065), 'Paper'))
    return model('toilet_paper', p)


def folder_tray():
    p = []
    for k, z in enumerate((0.005, 0.072, 0.139)):
        p.append(box((0.26, 0.34, 0.004), (0, 0, z), 'Metal'))
        for sx in (-1, 1):
            p.append(box((0.004, 0.34, 0.04), (sx * 0.128, 0, z + 0.02), 'Metal'))
        p.append(box((0.26, 0.004, 0.04), (0, 0.168, z + 0.02), 'Metal'))
        p.append(box((0.26, 0.004, 0.016), (0, -0.168, z + 0.008), 'Metal'))
        p.append(box((0.21, 0.297, 0.004 + 0.008 * (2 - k)), (0, 0.01, z + 0.005 + 0.004 * (2 - k)), 'Paper'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.004, 0.2, (sx * 0.12, sy * 0.155, 0.1), 'Chrome', 8))
    return model('folder_tray', p)


def folder_holder():
    pts = [(0, -0.12), (0.1, -0.12), (0.3, 0.12), (0, 0.12)]
    o = prism(pts, -0.045, 0.045, 'Plastic', bevel=0.003, name='magfile')
    o.rotation_euler = (0, -math.pi / 2, 0)
    p = [o]
    for k, (x, mat_) in enumerate(((-0.025, 'Book2'), (0, 'Note'), (0.025, 'Book1'))):
        p.append(box((0.012, 0.21, 0.27), (x, 0.005, 0.15 + k * 0.006), mat_, 0.002))
    return model('folder_holder', p)


def paper_pile():
    R = rng(77)
    p = [box((0.215, 0.3, 0.05), (0, 0, 0.025), 'Paper', 0.002)]
    p.append(box((0.225, 0.31, 0.004), (0.004, 0.003, 0.02), 'Note'))
    p.append(box((0.225, 0.31, 0.004), (-0.003, 0.002, 0.038), 'Book2'))
    for k in range(4):
        p.append(box((0.21, 0.297, 0.002), (R.uniform(-0.01, 0.01), R.uniform(-0.01, 0.01), 0.051 + k * 0.0025), 'Paper', rot=(0, 0, R.uniform(-0.12, 0.12))))
    return model('paper_pile', p)


def projector_screen(name, down=True):
    p = [cyl(0.045, 2.1, (0, -0.05, 0), 'Shell', 20, rot=(0, math.pi / 2, 0), bevel=0.004)]
    for sx in (-1, 1):
        p.append(box((0.03, 0.1, 0.1), (sx * 1.06, -0.05, 0), 'Plastic', 0.008))
    if down:
        p.append(box((1.95, 0.003, 0.25), (0, -0.05, -0.17), 'Plastic'))
        p.append(box((1.95, 0.003, 1.2), (0, -0.05, -0.895), 'Paper'))
        p.append(cyl(0.012, 1.97, (0, -0.05, -1.5), 'Plastic', 10, rot=(0, math.pi / 2, 0)))
        p.append(rod((0, -0.05, -1.5), (0, -0.05, -1.62), 0.003, 'Plastic', 6))
    return model(name, p)


def electric_panel():
    p = [box((0.6, 0.15, 0.8), (0, -0.075, 0.4), 'Laminate', 0.008, 3)]
    p.append(box((0.56, 0.004, 0.76), (0, -0.151, 0.4), 'Laminate', 0.002))
    p.append(box((0.018, 0.02, 0.1), (0.24, -0.162, 0.42), 'Chrome', 0.005))
    p.append(box((0.09, 0.002, 0.08), (0.14, -0.154, 0.66), 'Note'))
    p.append(box((0.03, 0.003, 0.03), (0.14, -0.1555, 0.665), 'Plastic'))
    for x in (-0.2, -0.08):
        p.append(cyl(0.022, 0.35, (x, -0.05, 0.975), 'Steel', 12))
    return model('electric_panel', p)


def bottle():
    p = [cyl(0.035, 0.17, (0, 0, 0.085), 'Glass', 20, bevel=0.006)]
    p.append(cyl(0.035, 0.05, (0, 0, 0.195), 'Glass', 20, r2=0.015))
    p.append(cyl(0.016, 0.022, (0, 0, 0.231), 'Can2', 14, bevel=0.002))
    p.append(cyl(0.0355, 0.06, (0, 0, 0.09), 'Paper', 20))
    p.append(cyl(0.033, 0.14, (0, 0, 0.075), 'Water', 18))
    return model('bottle', p)


def can():
    p = [cyl(0.033, 0.115, (0, 0, 0.0575), 'Can1', 24, bevel=0.004)]
    p.append(cyl(0.028, 0.006, (0, 0, 0.116), 'Steel', 24))
    p.append(cyl(0.028, 0.004, (0, 0, 0.002), 'Steel', 24))
    return model('can', p)


def coffee_tray():
    p = [box((0.25, 0.25, 0.03), (0, 0, 0.015), 'Cardboard', 0.006)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.06, sy * 0.06
            p.append(cyl(0.032, 0.11, (x, y, 0.07), 'Paper', 18, r2=0.044))
            p.append(cyl(0.0395, 0.04, (x, y, 0.08), 'Cardboard', 18, r2=0.0425))
            p.append(cyl(0.046, 0.012, (x, y, 0.131), 'Shell', 18, r2=0.04))
    return model('coffee_tray', p)


# ---- batch 2 2026-11-29: cermin, rak dinding, server, kulkas mini, CRT, troli, OHP, lampu TL, kantor & dapur kecil
def bathroom_mirror():
    p = [prism(rounded_rect(0.62, 0.82, 0.06), 0.0, 0.012, 'Steel', bevel=0.003, name='mframe')]
    p.append(prism(rounded_rect(0.58, 0.78, 0.045), 0.011, 0.016, 'Mirror', name='mglass'))
    o = model('bathroom_mirror', p)
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = (0, 0, 1.55)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def _plank(p, w, d, y, z):
    p.append(box((w, d, 0.025), (0, y, z - 0.0125), 'Wood', 0.004))


def shelf_wall(name, tiers, centered=False):
    p = []
    d = 0.26
    y = 0.0 if centered else -0.03 - d / 2
    for z in tiers:
        _plank(p, 0.9, d, y, z)
    if len(tiers) > 1:
        top, bot = max(tiers), min(tiers) - 0.025
        for sx in (-1, 1):
            p.append(box((0.02, d, top - bot), (sx * 0.44, y, (top + bot) / 2), 'Metal', 0.003))
    else:
        for sx in (-1, 1):
            p.append(box((0.02, 0.012, 0.16), (sx * 0.32, -0.006, -0.1), 'Metal', 0.002))
            p.append(rod((sx * 0.32, -0.01, -0.17), (sx * 0.32, -0.22, -0.03), 0.007, 'Metal', 8))
    return model(name, p)


def server_node():
    p = [box((0.45, 0.6, 0.088), (0, 0, 0.044), 'Metal', 0.004)]
    p.append(box((0.45, 0.012, 0.088), (0, -0.303, 0.044), 'Grille', 0.002))
    for k in range(10):
        p.append(box((0.012, 0.004, 0.06), (-0.17 + k * 0.026, -0.31, 0.044), 'Metal'))
    for k in range(3):
        p.append(box((0.008, 0.004, 0.006), (0.15 + k * 0.016, -0.311, 0.07), 'GlowGreen' if k else 'GlowBlue'))
    for sx in (-1, 1):
        p.append(box((0.02, 0.01, 0.07), (sx * 0.215, -0.312, 0.044), 'Chrome', 0.002))
    return model('server_node', p)


def mini_fridge():
    p = [box((0.5, 0.48, 0.85), (0, 0.01, 0.43), 'Metal', 0.015, 3)]
    p.append(box((0.48, 0.03, 0.82), (0, -0.24, 0.43), 'Metal', 0.012, 3))
    p.append(box((0.022, 0.025, 0.3), (0.2, -0.265, 0.6), 'Chrome', 0.008))
    p.append(box((0.08, 0.002, 0.02), (-0.15, -0.256, 0.8), 'Chrome'))
    for sx in (-1, 1):
        p.append(cyl(0.02, 0.01, (sx * 0.2, 0, 0.005), 'Plastic', 10))
    return model('mini_fridge', p)


def crt_monitor():
    p = [box((0.4, 0.06, 0.36), (0, -0.17, 0.21), 'Shell', 0.015, 3)]
    p.append(prism(rounded_rect(0.3, 0.28, 0.06, 0, 0.03), 0.06, 0.34, 'Shell', bevel=0.02, name='crtback'))
    p.append(box((0.22, 0.2, 0.03), (0, 0, 0.015), 'Shell', 0.01))
    p.append(screen(0.3, 0.24, (0, -0.2015, 0.22)))
    p.append(cyl(0.006, 0.003, (0.16, -0.201, 0.06), 'GlowGreen', 8, rot=(math.pi / 2, 0, 0)))
    return model('crt_monitor', p)


def utility_cart():
    p = []
    for z in (0.18, 0.5, 0.82):
        p.append(box((0.95, 0.5, 0.03), (0, 0, z), 'Plastic', 0.012))
        p.append(box((0.92, 0.47, 0.012), (0, 0, z + 0.018), 'Keys'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.016, 0.72, (sx * 0.45, sy * 0.22, 0.47), 'Chrome', 10))
            p.append(cyl(0.035, 0.03, (sx * 0.45, sy * 0.22, 0.04), 'Plastic', 14, rot=(0, math.pi / 2, 0)))
            p.append(box((0.04, 0.04, 0.05), (sx * 0.45, sy * 0.22, 0.09), 'Chrome'))
    p.append(rod((0.47, -0.2, 0.82), (0.55, -0.2, 0.95), 0.012, 'Chrome', 8))
    p.append(rod((0.47, 0.2, 0.82), (0.55, 0.2, 0.95), 0.012, 'Chrome', 8))
    p.append(cyl(0.014, 0.44, (0.55, 0, 0.95), 'Plastic', 10, rot=(math.pi / 2, 0, 0)))
    return model('utility_cart', p)


def ohp():
    p = [box((0.36, 0.36, 0.11), (0, 0, 0.055), 'Laminate', 0.012, 3)]
    p.append(box((0.3, 0.3, 0.004), (0, 0, 0.111), 'Glass'))
    p.append(box((0.04, 0.04, 0.38), (0, 0.2, 0.3), 'Plastic', 0.006))
    p.append(box((0.1, 0.12, 0.08), (0, 0.13, 0.5), 'Plastic', 0.015))
    p.append(cyl(0.035, 0.03, (0, 0.06, 0.5), 'Glass', 16, rot=(math.pi / 2, 0, 0)))
    return model('ohp', p)


def fluorescent():
    p = [box((1.22, 0.16, 0.05), (0, 0, -0.025), 'Laminate', 0.006)]
    p.append(box((1.18, 0.12, 0.012), (0, 0, -0.053), 'Glow', 0.004))
    for sx in (-1, 1):
        p.append(cyl(0.002, 0.25, (sx * 0.5, 0, 0.125), 'Steel', 6))
    return model('fluorescent', p)


def typewriter():
    p = [box((0.42, 0.34, 0.07), (0, 0.02, 0.035), 'Metal', 0.02, 3)]
    p.append(box((0.38, 0.12, 0.08), (0, 0.11, 0.1), 'Metal', 0.025, 3))
    p.append(cyl(0.022, 0.46, (0, 0.15, 0.15), 'Plastic', 16, rot=(0, math.pi / 2, 0)))
    p.append(box((0.21, 0.002, 0.16), (0, 0.17, 0.22), 'Paper', rot=(-0.25, 0, 0)))
    for r_ in range(4):
        for c_ in range(11):
            p.append(cyl(0.009, 0.006, (-0.15 + c_ * 0.03 + r_ * 0.008, -0.12 + r_ * 0.03, 0.073 + r_ * 0.008), 'Keys', 10))
    return model('typewriter', p)


def fax_machine():
    p = [box((0.36, 0.3, 0.1), (0, 0, 0.05), 'Laminate', 0.012, 3)]
    p.append(box((0.24, 0.12, 0.06), (0, 0.1, 0.12), 'Laminate', 0.01, rot=(0.4, 0, 0)))
    p.append(box((0.2, 0.08, 0.002), (0, -0.05, 0.101), 'Keys'))
    p.append(box((0.08, 0.03, 0.002), (0.1, -0.12, 0.101), 'Screen'))
    p.append(rod((-0.13, 0.03, 0.08), (-0.13, -0.1, 0.11), 0.016, 'Plastic', 10))
    p.append(box((0.04, 0.09, 0.05), (-0.13, 0.05, 0.12), 'Plastic', 0.01))
    p.append(box((0.03, 0.06, 0.05), (-0.13, -0.12, 0.12), 'Plastic', 0.01))
    return model('fax_machine', p)


def printer_3d():
    p = [box((0.42, 0.42, 0.06), (0, 0, 0.03), 'Metal', 0.008)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(box((0.025, 0.025, 0.42), (sx * 0.2, sy * 0.2, 0.27), 'Metal', 0.003))
    p.append(box((0.42, 0.42, 0.025), (0, 0, 0.47), 'Metal', 0.004))
    p.append(box((0.3, 0.3, 0.008), (0, 0, 0.12), 'Grille'))
    p.append(box((0.38, 0.02, 0.02), (0, 0, 0.32), 'Chrome'))
    p.append(box((0.06, 0.06, 0.06), (0.03, 0, 0.29), 'Can3', 0.006))
    p.append(cyl(0.035, 0.07, (0, 0, 0.16), 'Red', 16))
    p.append(box((0.07, 0.004, 0.04), (0.12, -0.211, 0.03), 'Screen'))
    return model('printer_3d', p)


def knife_block():
    p = [box((0.11, 0.17, 0.2), (0, 0.02, 0.1), 'Wood', 0.01, rot=(-0.25, 0, 0))]
    for k in range(4):
        p.append(cyl(0.011, 0.08, (-0.035 + k * 0.023, 0.06 - k * 0.012, 0.23), 'Plastic', 10, rot=(-0.25, 0, 0), bevel=0.003))
    return model('knife_block', p)


def pan():
    p = [cyl(0.13, 0.045, (0, 0, 0.0225), 'Metal', 28, r2=0.14)]
    p.append(cyl(0.12, 0.003, (0, 0, 0.007), 'Keys', 28))
    p.append(rod((0.13, 0, 0.035), (0.33, 0, 0.06), 0.012, 'Plastic', 10))
    return model('pan', p)


def chopping_board():
    p = [prism(rounded_rect(0.4, 0.26, 0.03), 0, 0.02, 'Wood', bevel=0.004, name='board')]
    p.append(cyl(0.015, 0.03, (0.16, 0, 0.01), 'Plastic', 12))
    p.append(sphere(0.035, (-0.05, 0.03, 0.04), 'Red', scale=(1, 1, 0.9)))
    p.append(cyl(0.03, 0.01, (0.05, -0.04, 0.025), 'Leaf2', 14))
    return model('chopping_board', p)


def milk_carton():
    p = [box((0.07, 0.07, 0.18), (0, 0, 0.09), 'Paper', 0.002)]
    p.append(prism([(-0.035, -0.035), (0.035, -0.035), (0.035, 0.035), (-0.035, 0.035)], 0.18, 0.181, 'Paper', name='mc'))
    p.append(box((0.07, 0.07, 0.04), (0, 0, 0.2), 'Paper', rot=(0.0, 0, 0)))
    p.append(box((0.072, 0.072, 0.05), (0, 0, 0.07), 'Can2'))
    p.append(cyl(0.012, 0.012, (0.015, -0.02, 0.226), 'Can2', 10))
    return model('milk_carton', p)


def laptop_stand():
    p = [box((0.26, 0.24, 0.006), (0, 0, 0.2), 'Steel', 0.002, rot=(0.12, 0, 0))]
    for sx in (-1, 1):
        p.append(box((0.012, 0.2, 0.012), (sx * 0.1, 0, 0.006), 'Steel', 0.003))
        p.append(rod((sx * 0.1, 0.06, 0.01), (sx * 0.1, -0.02, 0.19), 0.008, 'Steel', 8))
    return model('laptop_stand', p)


def desk_treadmill():
    p = [box((0.72, 1.5, 0.1), (0, 0, 0.05), 'Metal', 0.02, 3)]
    p.append(box((0.5, 1.36, 0.012), (0, 0, 0.106), 'Keys'))
    for sx in (-1, 1):
        p.append(box((0.05, 0.08, 0.94), (sx * 0.38, 0.1, 0.5), 'Metal', 0.01))
        p.append(box((0.08, 0.5, 0.03), (sx * 0.38, 0.1, 0.015), 'Metal', 0.008))
    p.append(box((1.0, 0.56, 0.03), (0, 0.1, 1.015), 'Laminate', 0.006))
    p.append(box((0.12, 0.004, 0.05), (0.3, -0.18, 0.985), 'Screen'))
    return model('desk_treadmill', p)


def fan_desk():
    p = [cyl(0.09, 0.025, (0, 0, 0.0125), 'Laminate', 24, bevel=0.006)]
    p.append(cyl(0.012, 0.2, (0, 0, 0.12), 'Chrome', 10))
    p.append(sphere(0.04, (0, 0.03, 0.24), 'Laminate', scale=(1, 1.3, 1)))
    p.append(torus(0.13, 0.004, (0, -0.02, 0.24), 'Chrome', rot=(math.pi / 2, 0, 0), seg=32, ring=6))
    p.append(torus(0.13, 0.004, (0, -0.07, 0.24), 'Chrome', rot=(math.pi / 2, 0, 0), seg=32, ring=6))
    for k in range(8):
        a = k * math.pi / 4
        p.append(rod((math.cos(a) * 0.13, -0.02, 0.24 + math.sin(a) * 0.13), (math.cos(a) * 0.12, -0.075, 0.24 + math.sin(a) * 0.12), 0.003, 'Chrome', 6))
    for k in range(3):
        a = k * 2 * math.pi / 3
        b_ = box((0.05, 0.004, 0.1), (math.cos(a) * 0.055, -0.045, 0.24 + math.sin(a) * 0.055), 'Plastic', rot=(0, -a + math.pi / 2, 0))
        p.append(b_)
    p.append(cyl(0.02, 0.02, (0, -0.05, 0.24), 'Laminate', 14, rot=(math.pi / 2, 0, 0)))
    return model('fan_desk', p)


def briefcase():
    p = [box((0.42, 0.11, 0.31), (0, 0, 0.155), 'Leather', 0.02, 3)]
    p.append(box((0.43, 0.115, 0.006), (0, 0, 0.24), 'Leather'))
    for sx in (-1, 1):
        p.append(box((0.03, 0.12, 0.025), (sx * 0.1, 0, 0.255), 'Brass', 0.003))
        p.append(rod((sx * 0.05, 0, 0.31), (sx * 0.06, 0, 0.35), 0.008, 'Leather', 8))
    p.append(cyl(0.008, 0.12, (0, 0, 0.355), 'Leather', 10, rot=(0, math.pi / 2, 0)))
    return model('briefcase', p)


def ups_cabinet():
    p = [box((0.6, 0.8, 1.1), (0, 0, 0.55), 'Metal', 0.01, 3)]
    p.append(box((0.56, 0.01, 1.04), (0, -0.4, 0.55), 'Grille', 0.003))
    p.append(box((0.14, 0.004, 0.08), (0, -0.407, 0.92), 'Screen'))
    for k in range(3):
        p.append(box((0.012, 0.004, 0.012), (-0.05 + k * 0.05, -0.407, 0.85), 'GlowGreen' if k < 2 else 'GlowBlue'))
    for k in range(8):
        p.append(box((0.44, 0.004, 0.01), (0, -0.407, 0.15 + k * 0.08), 'Metal'))
    return model('ups_cabinet', p)


# ---- batch 3 2026-11-29: rak buku sesuai SHELF_SPEC, meja gambar, gantungan jas, mic
SHELF_SPEC = {1: (1.05, [0.04, 0.45, 0.9, 1.36], 1.81), 2: (2.05, [0.36, 0.78, 1.19], 1.6), 3: (1.2, [0.03, 0.43, 0.93, 1.43], 1.93),
              4: (0.95, [0.27, 0.68], 1.09), 5: (1.2, [0.63, 0.93, 1.23], 1.52), 6: (1.25, [0.06, 0.34, 0.62], 0.89),
              7: (2.95, [0.04, 0.44, 0.85, 1.25], 1.67)}


def bookcase(n):
    w, levels, h = SHELF_SPEC[n]
    d = 0.38
    p = []
    for sx in (-1, 1):
        p.append(box((0.028, d, h), (sx * (w / 2 - 0.014), 0, h / 2), 'Wood', 0.003))
    p.append(box((w - 0.05, 0.012, h - 0.03), (0, d / 2 - 0.014, h / 2), 'WoodDark'))
    p.append(box((w, d, 0.03), (0, 0, h - 0.015), 'Wood', 0.004))
    for y in levels:
        if y > 0.1:
            p.append(box((w - 0.05, d - 0.03, 0.025), (0, -0.01, y - 0.0125), 'Wood', 0.002))
    base = levels[0]
    if base > 0.1:
        nd = 2 if w < 1.5 else 4
        dw = (w - 0.06) / nd
        for k in range(nd):
            x = -w / 2 + 0.03 + dw * (k + 0.5)
            p.append(box((dw - 0.006, 0.018, base - 0.08), (x, -d / 2 + 0.012, 0.06 + (base - 0.08) / 2), 'Wood', 0.003))
            hx = x + (dw / 2 - 0.04) * (1 if k % 2 == 0 else -1)
            p.append(box((0.012, 0.02, 0.1), (hx, -d / 2 - 0.005, base - 0.09), 'Chrome', 0.003))
    else:
        p.append(box((w - 0.05, d - 0.03, base), (0, -0.01, base / 2), 'Wood', 0.002))
    if base > 0.1:
        p.append(box((w - 0.05, d - 0.06, 0.05), (0, 0.005, 0.025), 'WoodDark'))
    if n == 7:
        for i in range(1, 6):
            p.append(box((0.022, d - 0.03, h - 0.08), (-w / 2 + i * w / 6, -0.01, h / 2), 'Wood', 0.002))
    return model(f'shelf_{n}', p)


def drafting_table():
    p = []
    top = box((1.2, 0.8, 0.025), (0, 0, 0), 'Laminate', 0.004)
    top.rotation_euler = (-0.3, 0, 0)
    top.location = (0, 0, 0.92)
    p.append(top)
    lip = box((1.1, 0.03, 0.03), (0, -0.39 * math.cos(0.3) - 0.005, 0.92 - 0.39 * math.sin(0.3) + 0.02), 'Metal', 0.004)
    p.append(lip)
    for sx in (-1, 1):
        p.append(rod((sx * 0.5, -0.3, 0.0), (sx * 0.45, 0.0, 0.85), 0.018, 'Metal', 10))
        p.append(rod((sx * 0.5, 0.3, 0.0), (sx * 0.45, 0.0, 0.85), 0.018, 'Metal', 10))
        p.append(box((0.05, 0.7, 0.03), (sx * 0.5, 0, 0.015), 'Metal', 0.006))
    p.append(rod((-0.47, 0, 0.45), (0.47, 0, 0.45), 0.012, 'Metal', 8))
    p.append(box((0.42, 0.3, 0.002), (0.1, 0.0, 0.935), 'Paper', rot=(-0.3, 0, 0.1)))
    return model('drafting_table', p)


def coat_rack():
    p = [cyl(0.022, 1.75, (0, 0, 0.875), 'WoodDark', 12, bevel=0.004)]
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p.append(rod((0, 0, 0.3), (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.0), 0.016, 'WoodDark', 8))
        p.append(rod((0, 0, 1.6), (math.cos(a) * 0.17, math.sin(a) * 0.17, 1.72), 0.01, 'WoodDark', 8))
        p.append(sphere(0.018, (math.cos(a) * 0.17, math.sin(a) * 0.17, 1.72), 'WoodDark', segs=8, rings=6))
    p.append(sphere(0.035, (0, 0, 1.77), 'WoodDark', segs=12, rings=8))
    return model('coat_rack', p)


def mic_stand():
    p = []
    for k in range(3):
        a = k * 2 * math.pi / 3
        p.append(rod((0, 0, 0.12), (math.cos(a) * 0.28, math.sin(a) * 0.28, 0.0), 0.009, 'Metal', 8))
    p.append(cyl(0.012, 1.3, (0, 0, 0.72), 'Metal', 10))
    p.append(cyl(0.02, 0.05, (0, 0, 1.36), 'Metal', 10))
    p.append(rod((0, 0, 1.38), (0, -0.25, 1.45), 0.008, 'Metal', 8))
    p.append(cyl(0.022, 0.1, (0, -0.31, 1.47), 'Grille', 14, rot=(math.pi / 2 - 0.3, 0, 0)))
    p.append(sphere(0.03, (0, -0.37, 1.49), 'Grille', segs=12, rings=8))
    return model('mic_stand', p)


def mic_desk():
    p = [cyl(0.07, 0.015, (0, 0, 0.0075), 'Metal', 20, bevel=0.003)]
    p.append(rod((0, 0, 0.01), (0, 0.04, 0.2), 0.007, 'Metal', 8))
    p.append(rod((0, 0.04, 0.2), (0, -0.14, 0.28), 0.007, 'Metal', 8))
    p.append(cyl(0.028, 0.13, (0, -0.18, 0.28), 'Grille', 16, rot=(0, 0, 0)))
    p.append(cyl(0.05, 0.004, (0, -0.24, 0.3), 'Grille', 18, rot=(math.pi / 2, 0, 0)))
    return model('mic_desk', p)


def pool_table():
    """Meja biliar 7 kaki: panjang sepanjang X (2.4 x 1.36), permukaan kain z 0.765, bola tersusun di titik kaki."""
    L, W, bed = 2.12, 1.08, 0.765
    p = [box((2.3, 1.26, 0.2), (0, 0, 0.655), 'WoodDark', 0.012)]
    p.append(box((L + 0.02, W + 0.02, 0.04), (0, 0, bed - 0.02), 'Felt'))
    # bantalan karet berlapis kain, putus di tiap lubang
    for sy in (-1, 1):
        for sx in (-1, 1):
            p.append(box((0.92, 0.05, 0.035), (sx * 0.52, sy * (W / 2 - 0.025), bed + 0.0175), 'Felt', 0.006))
    for sx in (-1, 1):
        p.append(box((0.05, 0.9, 0.035), (sx * (L / 2 - 0.025), 0, bed + 0.0175), 'Felt', 0.006))
    # rel kayu atas + titik intan
    for sy in (-1, 1):
        p.append(box((2.4, 0.14, 0.05), (0, sy * 0.61, 0.775), 'WoodDark', 0.012))
        for k in (-3, -2, -1, 1, 2, 3):
            p.append(cyl(0.008, 0.004, (k * L / 8, sy * 0.61, 0.801), 'Shell', 10))
    for sx in (-1, 1):
        p.append(box((0.14, 1.36, 0.05), (sx * 1.13, 0, 0.775), 'WoodDark', 0.012))
        for k in (-1, 1):
            p.append(cyl(0.008, 0.004, (sx * 1.13, k * W / 4, 0.801), 'Shell', 10))
    # 6 lubang: piringan hitam + kantong kulit di bawah rel
    for x, y in [(-1.06, -0.54), (-1.06, 0.54), (1.06, -0.54), (1.06, 0.54), (0, -0.565), (0, 0.565)]:
        p.append(cyl(0.062, 0.006, (x, y, 0.8), 'Plastic', 20))
        p.append(cyl(0.06, 0.03, (x, y, bed + 0.005), 'Plastic', 20))
        p.append(sphere(0.07, (x * 1.02, y * 1.04, 0.56), 'Leather', scale=(1, 1, 0.8), segs=12, rings=8))
    # kaki bubut + palang
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(cyl(0.065, 0.5, (sx * 0.95, sy * 0.47, 0.305), 'WoodDark', 10, r2=0.085, bevel=0.006))
            p.append(box((0.2, 0.2, 0.06), (sx * 0.95, sy * 0.47, 0.03), 'WoodDark', 0.012))
    # bola: rak segitiga di titik kaki, bola putih di titik kepala
    r = 0.0286
    cols = ['Can3', 'Can2', 'Red', 'Purple', 'Fish', 'Book3', 'Book1', 'Plastic', 'Can3', 'Can2', 'Red', 'Purple', 'Fish', 'Book3', 'Book1']
    order = [0, 9, 1, 10, 7, 2, 11, 3, 12, 4, 13, 5, 14, 6, 8]
    i = 0
    for row in range(5):
        for c in range(row + 1):
            p.append(sphere(r, (0.53 + row * r * 1.74, (c - row / 2) * r * 2.02, bed + r), cols[order[i]], segs=14, rings=8))
            i += 1
    p.append(sphere(r, (-0.62, 0.04, bed + r), 'Ceramic', segs=14, rings=8))
    # stik tergeletak menyerong di atas kain
    p.append(rod((-0.95, -0.38, bed + 0.012), (0.35, -0.2, bed + 0.008), 0.011, 'Wood', 10, r2=0.006))
    return model('pool_table', p)


def cue_rack():
    """Rak stik di dinding: belakang di y=0, menjorok ke -y."""
    p = [box((0.62, 0.025, 0.08), (0, -0.0125, 0.32), 'WoodDark', 0.006), box((0.62, 0.025, 0.1), (0, -0.0125, 1.45), 'WoodDark', 0.006)]
    p.append(box((0.62, 0.07, 0.04), (0, -0.035, 0.28), 'WoodDark', 0.006))
    p.append(box((0.62, 0.07, 0.03), (0, -0.035, 1.42), 'WoodDark', 0.006))
    for k in range(5):
        x = -0.24 + k * 0.12
        wood = 'WoodDark' if k % 2 else 'Wood'
        p.append(rod((x, -0.04, 0.3), (x, -0.04, 0.72), 0.014, 'Plastic', 10, r2=0.013))
        p.append(rod((x, -0.04, 0.72), (x, -0.04, 1.7), 0.013, wood, 10, r2=0.007))
        p.append(cyl(0.0072, 0.02, (x, -0.04, 1.71), 'Shell', 8))
    p.append(box((0.62, 0.06, 0.012), (0, -0.03, 0.86), 'WoodDark', 0.003))
    return model('cue_rack', p)


def pool_lamp():
    """Lampu gantung biliar: titik asal di plafon (z=0), menggantung ke bawah; bilah 1.5 m dengan 3 kap."""
    p = []
    for sx in (-1, 1):
        p.append(cyl(0.035, 0.015, (sx * 0.5, 0, -0.0075), 'Metal', 14))
        p.append(rod((sx * 0.5, 0, 0), (sx * 0.5, 0, -0.95), 0.003, 'Metal', 6))
    p.append(box((1.5, 0.08, 0.06), (0, 0, -0.98), 'WoodDark', 0.01))
    for k in (-1, 0, 1):
        x = k * 0.55
        p.append(cyl(0.012, 0.06, (x, 0, -1.04), 'Brass', 10))
        p.append(cyl(0.17, 0.12, (x, 0, -1.13), 'Felt', 24, r2=0.05, bevel=0.003))
        p.append(cyl(0.165, 0.004, (x, 0, -1.19), 'Glow', 24))
    return model('pool_lamp', p)


def communal_table(W=2.8, D=1.0):
    """Meja komunal lounge: daun kayu solid 4 cm, kaki sled baja hitam di dua ujung + palang tengah."""
    p = [box((W, D, 0.04), (0, 0, 0.73), 'Wood', 0.006, 2)]
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.22)
        for sy in (-1, 1):
            p.append(box((0.05, 0.05, 0.69), (x, sy * (D / 2 - 0.12), 0.355), 'Metal', 0.004))
        p.append(box((0.05, D - 0.19, 0.05), (x, 0, 0.025), 'Metal', 0.004))
        p.append(box((0.05, D - 0.19, 0.05), (x, 0, 0.685), 'Metal', 0.004))
    p.append(box((W - 0.49, 0.05, 0.05), (0, 0, 0.685), 'Metal', 0.004))
    # kotak stopkontak tanam di tengah daun meja
    p.append(box((0.32, 0.12, 0.006), (0, 0, 0.753), 'Plastic', 0.002))
    return model('communal_table', p)


# ================================================================== batch 5 (2026-11-29): sisa prop prosedural
# Konvensi jalur (duct/pipa/tray): membentang +X dari 0..L, terpusat di sumbu lintang; cabang ke ±Y Blender.
DUCT_PROF = {
    'dr': ('round', 0.14, -0.12, 'Steel'),     # Ducting_01: spiral bulat
    'ds': ('rect', 0.4, 0.0, 'Steel'),         # Ducting_02: persegi 0.4 × 0.45
    'pp': ('round', 0.07, -0.12, 'Metal'),     # Pipe_01
}


def _seg(prof, x0, x1, y=0.0, axis='x'):
    kind, r, zc, m = DUCT_PROF[prof]
    p = []
    if axis == 'x':
        a, b = (x0, y, zc), (x1, y, zc)
    else:
        a, b = (y, x0, zc), (y, x1, zc)
    if kind == 'round':
        p.append(rod(a, b, r, m, 24))
        L = abs(x1 - x0)
        n = max(1, int(L / 0.6))
        for i in range(n + 1):
            t = x0 + (x1 - x0) * i / n
            c = (t, y, zc) if axis == 'x' else (y, t, zc)
            rr = r + (0.006 if prof == 'dr' else 0.012)
            ax = (1, 0, 0) if axis == 'x' else (0, 1, 0)
            p.append(rod(tuple(c[k] - ax[k] * 0.012 for k in range(3)), tuple(c[k] + ax[k] * 0.012 for k in range(3)), rr, m, 24))
    else:
        L = abs(x1 - x0)
        cx = (x0 + x1) / 2
        if axis == 'x':
            p.append(box((L, r, 0.45), (cx, y, zc), m, 0.006))
            for t in (x0, x1):
                p.append(box((0.03, r + 0.04, 0.49), (t, y, zc), m, 0.004))
        else:
            p.append(box((r, L, 0.45), (y, cx, zc), m, 0.006))
            for t in (x0, x1):
                p.append(box((r + 0.04, 0.03, 0.49), (y, t, zc), m, 0.004))
    return p


def run(prof, name, L, branch=0, elbow=False, vent=False, cap=False, hung=True):
    """branch: 0 lurus, 1 tee (ke -Y), 2 silang (±Y). elbow: belok 90° ke -Y di ujung. vent: kisi di bawah/samping."""
    kind, r, zc, m = DUCT_PROF[prof]
    w = r * 2 if kind == 'round' else r
    p = []
    end = L - (w / 2 + 0.05 if elbow else 0)
    p += _seg(prof, 0, end)
    if elbow:
        if kind == 'round':
            p.append(sphere(r * 1.02, (end, 0, zc), m, segs=20, rings=10))
        else:
            p.append(box((w, w, 0.45), (end + w / 2 - 0.0, 0, zc), m, 0.006))
        p += _seg(prof, -0.0 - w / 2, -0.6, y=end + (0 if kind == 'round' else w / 2), axis='y')
    for k in ((-1,) if branch == 1 else (-1, 1) if branch == 2 else ()):
        p += _seg(prof, k * w / 2, k * 0.55, y=L / 2, axis='y')
    if vent:
        g = 'Grille'
        if kind == 'round':
            p.append(box((0.28, 0.2, 0.03), (L / 2, 0, zc - r - 0.01), g, 0.004))
            p.append(box((0.24, 0.16, 0.06), (L / 2, 0, zc - r + 0.03), m, 0.004))
        else:
            p.append(box((0.45, 0.03, 0.3), (L / 2, -w / 2 - 0.012, zc), g, 0.004))
    if cap:
        if kind == 'round':
            p.append(cyl(r + 0.01, 0.03, (0.0, 0, zc), m, 24, rot=(0, math.pi / 2, 0)))
        else:
            p.append(box((0.03, w + 0.04, 0.49), (0.0, 0, zc), m, 0.004))
    # gantungan/penyangga: duct bulat digantung batang ulir ke atas, persegi & pipa bertumpu kaki ke bawah
    for t in (0.3, L - 0.3) if L > 0.7 else (L / 2,):
        if prof == 'dr':
            if hung:
                p.append(rod((t, 0, zc + r), (t, 0, zc + 0.9), 0.005, 'Metal', 6))
            p.append(torus(r + 0.008, 0.006, (t, 0, zc), 'Metal', rot=(0, math.pi / 2, 0), seg=24, ring=6))
        else:
            bot = zc - (r if kind == 'round' else 0.225)
            p.append(box((0.05, w + 0.08, 0.04), (t, 0, bot - 0.02), 'Metal', 0.004))
            for s in (-1, 1):
                p.append(box((0.04, 0.04, 0.6), (t, s * (w / 2 + 0.03), bot - 0.32), 'Metal', 0.004))
    return model(name, p)


def cable_tray(name, L, branch=0, elbow=False, drop=False):
    """Tray tangga: rel samping + anak tangga + bundel kabel, digantung batang ulir ke plafon."""
    W, z = 0.3, -0.1
    p = []
    def straight(x0, x1, y=0.0, axis='x'):
        q = []
        cx = (x0 + x1) / 2
        Lx = abs(x1 - x0)
        for s in (-1, 1):
            if axis == 'x':
                q.append(box((Lx, 0.012, 0.07), (cx, y + s * W / 2, z), 'Steel', 0.002))
            else:
                q.append(box((0.012, Lx, 0.07), (y + s * W / 2, cx, z), 'Steel', 0.002))
        n = max(1, int(Lx / 0.25))
        for i in range(n + 1):
            t = min(x0, x1) + Lx * i / n
            q.append(box((0.025, W, 0.012), (t, y, z - 0.03), 'Steel', 0.002) if axis == 'x' else box((W, 0.025, 0.012), (y, t, z - 0.03), 'Steel', 0.002))
        for j, (dy, m) in enumerate(((-0.08, 'Plastic'), (-0.03, 'Can2'), (0.02, 'Plastic'), (0.07, 'Grille'), (-0.05, 'Plastic'))):
            hz = z - 0.012 + (0.02 if j > 2 else 0)
            if axis == 'x':
                q.append(rod((x0, y + dy, hz), (x1, y + dy, hz), 0.011, m, 8))
            else:
                q.append(rod((y + dy, x0, hz), (y + dy, x1, hz), 0.011, m, 8))
        return q
    end = L - (W / 2 if elbow else 0)
    p += straight(0, end)
    if elbow:
        p += straight(end - W / 2 + 0.0, end + W / 2, 0)  # pojok
        p += straight(-W / 2, -0.6, y=end, axis='y')
    for k in ((-1,) if branch == 1 else (-1, 1) if branch == 2 else ()):
        p += straight(k * W / 2, k * 0.6, y=L / 2, axis='y')
    for t in (0.15, L - 0.15) if L > 0.5 else (L / 2,):
        for s in (-1, 1):
            p.append(rod((t, s * (W / 2 + 0.01), z - 0.04), (t, s * (W / 2 + 0.01), 0.8), 0.005, 'Metal', 6))
        p.append(box((0.03, W + 0.06, 0.02), (t, 0, z - 0.045), 'Metal', 0.002))
    if drop:
        for j, (dy, m) in enumerate(((-0.06, 'Plastic'), (-0.02, 'Can2'), (0.02, 'Plastic'), (0.06, 'Grille'))):
            p.append(rod((L, dy, z - 0.012), (L + 0.12, dy, z - 0.1), 0.011, m, 8))
            p.append(rod((L + 0.12, dy, z - 0.1), (L + 0.14, dy, -2.3), 0.011, m, 8))
    return model(name, p)


def gas_cylinder():
    p = [cyl(0.15, 0.62, (0, 0, 0.36), 'Laminate', 24, bevel=0.01)]
    p.append(sphere(0.15, (0, 0, 0.67), 'Laminate', scale=(1, 1, 0.45), segs=24, rings=10))
    p.append(cyl(0.135, 0.05, (0, 0, 0.025), 'Laminate', 24))
    p.append(cyl(0.07, 0.12, (0, 0, 0.78), 'Laminate', 16, r2=0.06))
    for a in (0, math.pi):
        p.append(box((0.04, 0.012, 0.09), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.8), 'Laminate', 0.003, rot=(0, 0, a)))
    p.append(cyl(0.02, 0.06, (0, 0, 0.75), 'Brass', 10))
    p.append(box((0.03, 0.03, 0.025), (0.03, 0, 0.75), 'Brass', 0.003))
    p.append(cyl(0.152, 0.12, (0, 0, 0.4), 'Paper', 24))
    return model('gas_cylinder', p)


def bike_stand():
    p = []
    for i in range(4):
        x = -0.75 + i * 0.5
        a, b2 = (x, -0.35, 0.0), (x, 0.35, 0.0)
        p.append(rod((x, -0.35, -0.05), (x, -0.35, 0.62), 0.024, 'Steel', 12))
        p.append(rod((x, 0.35, -0.05), (x, 0.35, 0.62), 0.024, 'Steel', 12))
        p.append(torus(0.15, 0.024, (x, -0.2, 0.62), 'Steel', rot=(math.pi / 2, 0, math.pi / 2), seg=24, ring=8))
        p.append(torus(0.15, 0.024, (x, 0.2, 0.62), 'Steel', rot=(math.pi / 2, 0, math.pi / 2), seg=24, ring=8))
        p.append(rod((x, -0.2, 0.77), (x, 0.2, 0.77), 0.024, 'Steel', 12))
    for i in range(4):
        x = -0.75 + i * 0.5
        p.append(box((0.08, 0.95, 0.04), (x, 0, 0.62), 'Steel', 0.002)) if False else None
    return model('bike_stand', [o for o in p if o is not None])


def downpipe():
    p = [cyl(0.045, 3.1, (0, 0, 1.65), 'Grille', 16)]
    p.append(rod((0, 0, 0.2), (0.0, -0.12, 0.05), 0.045, 'Grille', 16))
    for z in (0.6, 1.4, 2.2, 2.95):
        p.append(torus(0.05, 0.008, (0, 0, z), 'Metal', seg=20, ring=6))
        p.append(box((0.02, 0.06, 0.02), (0, 0.07, z), 'Metal', 0.002))
    return model('downpipe', p)


def gutter_head():
    p = [box((0.24, 0.2, 0.22), (0, 0, 3.28), 'Grille', 0.01)]
    p.append(cyl(0.07, 0.12, (0, 0, 3.15), 'Grille', 16, r2=0.045))
    p.append(box((0.6, 0.14, 0.1), (0, 0.04, 3.42), 'Grille', 0.01))
    return model('gutter_head', p)


def green_screen():
    p = []
    for sx in (-1, 1):
        x = sx * 1.55
        p.append(cyl(0.018, 2.7, (x, 0, 1.4), 'Metal', 10))
        for k in range(3):
            a = k * 2 * math.pi / 3 + math.pi / 2
            p.append(rod((x, 0, 0.45), (x + math.cos(a) * 0.4, math.sin(a) * 0.4, 0.0), 0.011, 'Metal', 8))
        p.append(cyl(0.03, 0.06, (x, 0, 0.45), 'Metal', 10))
    p.append(rod((-1.6, 0, 2.62), (1.6, 0, 2.62), 0.016, 'Metal', 10))
    # kain: lipatan halus + sedikit melandai ke lantai (sweep)
    rows = []
    for i in range(14):
        t = i / 13
        z = 2.6 - t * 2.6
        y = 0.0 if z > 0.35 else -(0.35 - z) * 0.9
        z = max(z, 0.004)
        rows.append([(-1.5 + 3.0 * j / 16, y + 0.012 * math.sin(j * 1.7 + t * 2), z) for j in range(17)])
    p.append(surface('cloth', rows, 'Chroma', 0.004, 1))
    for j in range(6):
        p.append(cyl(0.022, 0.03, (-1.25 + j * 0.5, 0, 2.6), 'Plastic', 10, rot=(math.pi / 2, 0, 0)))
    return model('green_screen', p)


def guillotine():
    p = [box((0.46, 0.34, 0.025), (0, 0, 0.0125), 'Laminate', 0.004)]
    for i in range(1, 8):
        p.append(box((0.003, 0.32, 0.001), (-0.2 + i * 0.05, 0, 0.0255), 'Grille'))
    p.append(box((0.46, 0.02, 0.03), (0, -0.16, 0.035), 'Metal', 0.003))
    p.append(box((0.03, 0.34, 0.03), (0.215, 0, 0.035), 'Steel', 0.003))
    arm = box((0.03, 0.38, 0.015), (0, 0, 0), 'Steel', 0.003)
    arm.rotation_euler = (0.55, 0, 0)
    arm.location = (0.215, 0.02, 0.15)
    p.append(arm)
    p.append(cyl(0.018, 0.12, (0.215, -0.135, 0.26), 'Red', 12, rot=(0, math.pi / 2, 0)))
    return model('guillotine', p)


def trimmer():
    p = [box((0.42, 0.3, 0.025), (0, 0, 0.0125), 'Laminate', 0.004)]
    p.append(box((0.42, 0.035, 0.03), (0, -0.13, 0.04), 'Plastic', 0.004))
    p.append(box((0.07, 0.06, 0.05), (0.05, -0.13, 0.065), 'Red', 0.008))
    for i in range(1, 7):
        p.append(box((0.002, 0.24, 0.001), (-0.18 + i * 0.05, 0.02, 0.0255), 'Grille'))
    return model('trimmer', p)


def plinth():
    p = [box((1.2, 1.2, 0.05), (0, 0, 0.025), 'Metal', 0.004)]
    p.append(box((1.1, 1.1, 0.26), (0, 0, 0.18), 'Stone', 0.01, 3))
    return model('plinth', p)


def fruit_bowl():
    p = [cyl(0.15, 0.07, (0, 0, 0.035), 'Ceramic', 32, r2=0.17, bevel=0.01)]
    for x, y, m, r in ((-0.05, 0.02, 'Red', 0.04), (0.05, 0.04, 'Fish', 0.043), (0.01, -0.06, 'Leaf2', 0.038), (0.06, -0.03, 'Red', 0.039), (-0.06, -0.04, 'Fish', 0.041)):
        p.append(sphere(r, (x, y, 0.07 + r * 0.5), m, segs=14, rings=8))
    for i in range(3):
        a = 0.15 * i
        p.append(rod((-0.11, -0.02 + a * 0.1, 0.11 + i * 0.01), (0.0, 0.09 + a * 0.1, 0.13 + i * 0.01), 0.016, 'Note', 8, r2=0.012))
    return model('fruit_bowl', p)


def plates():
    p = []
    for i in range(4):
        z = i * 0.016
        p.append(cyl(0.12, 0.012, (0, 0, z + 0.006), 'Ceramic', 32, r2=0.13, bevel=0.002))
    return model('plates', p)


def wall_plate(name, w, h, d, mat, extras):
    """Pelat dinding: belakang sedikit di dalam dinding (y +0.03), menonjol ke -y."""
    p = [box((w, d + 0.03, h), (0, 0.015 - d / 2, 0), mat, 0.004)]
    p += extras(-d - 0.0)
    return model(name, p)


def card_reader():
    return wall_plate('card_reader', 0.08, 0.13, 0.025, 'Plastic', lambda f: [
        box((0.05, 0.004, 0.05), (0, f - 0.001, 0.02), 'Grille', 0.002),
        box((0.012, 0.004, 0.012), (0, f - 0.001, -0.045), 'GlowGreen')])


def keypad():
    def keys(f):
        q = [box((0.06, 0.004, 0.018), (0, f - 0.001, 0.045), 'Screen', 0.001)]
        for r_ in range(4):
            for c in range(3):
                q.append(box((0.017, 0.006, 0.014), (-0.022 + c * 0.022, f - 0.002, 0.018 - r_ * 0.02), 'Steel', 0.002))
        return q
    return wall_plate('keypad', 0.085, 0.14, 0.022, 'Metal', keys)


def alarm_pull():
    return wall_plate('alarm_pull', 0.11, 0.13, 0.035, 'Red', lambda f: [
        box((0.07, 0.006, 0.05), (0, f - 0.002, -0.01), 'Shell', 0.003),
        box((0.05, 0.02, 0.012), (0, f - 0.01, -0.04), 'Shell', 0.003)])


def lift_buttons():
    return wall_plate('lift_buttons', 0.1, 0.24, 0.012, 'Steel', lambda f: [
        cyl(0.018, 0.008, (0, f - 0.003, 0.045), 'Glow', 20, rot=(math.pi / 2, 0, 0)),
        cyl(0.018, 0.008, (0, f - 0.003, -0.045), 'Steel', 20, rot=(math.pi / 2, 0, 0))])


def socket_plate():
    return wall_plate('socket_plate', 0.15, 0.085, 0.012, 'Shell', lambda f: [
        cyl(0.022, 0.004, (sx * 0.037, f - 0.002, 0), 'Laminate', 20, rot=(math.pi / 2, 0, 0)) for sx in (-1, 1)])


def switch_plate():
    return wall_plate('switch_plate', 0.085, 0.085, 0.012, 'Shell', lambda f: [
        box((0.03, 0.008, 0.05), (0, f - 0.004, 0), 'Laminate', 0.003)])


def floor_box():
    p = [box((0.16, 0.16, 0.012), (0, 0, 0.006), 'Steel', 0.003)]
    p.append(box((0.13, 0.13, 0.002), (0, 0, 0.0125), 'Grille', 0.001))
    return model('floor_box', p)


def pen_tablet():
    p = [box((0.36, 0.24, 0.01), (0, 0, 0.005), 'Plastic', 0.004)]
    p.append(box((0.26, 0.17, 0.001), (0.03, 0, 0.0105), 'Grille'))
    for i in range(4):
        p.append(box((0.025, 0.02, 0.003), (-0.155, 0.07 - i * 0.045, 0.011), 'Keys', 0.002))
    return model('pen_tablet', p)


def pen_display():
    p = []
    panel = box((0.56, 0.34, 0.022), (0, 0, 0), 'Plastic', 0.006)
    scr = box((0.5, 0.29, 0.002), (0, 0, 0.012), 'Screen')
    for o in (panel, scr):
        o.rotation_euler = (math.radians(-20), 0, 0)
    panel.location = (0, 0.0, 0.08)
    scr.location = (0, -0.004 * 0, 0.08 + 0.011)
    p += [panel, scr]
    for sx in (-1, 1):
        p.append(box((0.05, 0.12, 0.08), (sx * 0.2, 0.08, 0.04), 'Metal', 0.006))
    return model('pen_display', p)


def stylus():
    return model('stylus', [rod((-0.075, 0, 0.006), (0.065, 0, 0.006), 0.0055, 'Plastic', 10), rod((0.065, 0, 0.006), (0.08, 0, 0.006), 0.0055, 'Grille', 10, r2=0.001)])


def stylus_stand():
    return model('stylus_stand', [cyl(0.03, 0.012, (0, 0, 0.006), 'Plastic', 20, bevel=0.002), cyl(0.012, 0.05, (0, 0, 0.035), 'Plastic', 14, r2=0.008)])


def whisky_bottle():
    p = [box((0.08, 0.08, 0.2), (0, 0, 0.1), 'Glass', 0.012, 3)]
    p.append(box((0.07, 0.07, 0.15), (0, 0, 0.08), 'Amber', 0.01, 3))
    p.append(cyl(0.016, 0.05, (0, 0, 0.225), 'Glass', 14))
    p.append(cyl(0.019, 0.025, (0, 0, 0.26), 'WoodDark', 14))
    p.append(box((0.06, 0.002, 0.06), (0, -0.041, 0.1), 'Paper'))
    return model('whisky_bottle', p)


def tumbler():
    p = [cyl(0.037, 0.085, (0, 0, 0.0425), 'Glass', 20)]
    p.append(cyl(0.034, 0.02, (0, 0, 0.022), 'Amber', 20))
    p.append(cyl(0.037, 0.012, (0, 0, 0.006), 'Glass', 20))
    return model('tumbler', p)


def divider(name, x0, x1, h=1.38):
    L = x1 - x0
    cx = (x0 + x1) / 2
    p = [box((L - 0.04, 0.045, h - 0.06), (cx, 0, h / 2 + 0.02), 'Fabric', 0.01, 3)]
    for x in (x0 + 0.015, x1 - 0.015):
        p.append(box((0.03, 0.055, h - 0.02), (x, 0, h / 2), 'Chrome', 0.004))
        p.append(box((0.05, 0.42, 0.025), (x if x < cx else x, 0, 0.0125), 'Chrome', 0.006))
    p.append(box((L, 0.055, 0.025), (cx, 0, h - 0.0125), 'Chrome', 0.004))
    return model(name, p)


def toilet_stalls():
    """2 bilik: lebar 2.1 m, dalam 1.46 m dari dinding belakang (pivot, y=0) ke -y; pintu sedikit terbuka."""
    p = []
    for x in (-1.05, 0, 1.05):
        p.append(box((0.025, 1.43, 1.85), (x, -0.72, 0.15 + 0.925), 'Laminate', 0.004))
        p.append(box((0.05, 0.05, 0.15), (x, -1.42, 0.075), 'Chrome', 0.004))
        for y in (-0.02, -0.7):
            p.append(box((0.04, 0.04, 0.05), (x, y - 0.2 if y < -0.1 else -0.1, 0.13), 'Chrome', 0.003))
    for x0 in (-1.05, 0):
        p.append(box((0.38, 0.025, 1.85), (x0 + 0.19, -1.445, 1.075), 'Laminate', 0.004))
        door = []
        door.append(box((0.64, 0.025, 1.8), (0.32, 0, 1.05), 'Laminate', 0.004))
        door.append(box((0.04, 0.03, 0.06), (0.58, -0.02, 1.03), 'Chrome', 0.004))
        door.append(box((0.03, 0.03, 0.08), (0.02, -0.01, 1.6), 'Chrome', 0.003))
        door.append(box((0.03, 0.03, 0.08), (0.02, -0.01, 0.4), 'Chrome', 0.003))
        for o in door:
            m = mathutils.Matrix.Translation((x0 + 0.39, -1.445, 0)) @ mathutils.Matrix.Rotation(0.45, 4, 'Z')
            o.matrix_world = m @ o.matrix_world
        p += door
    p.append(box((2.12, 0.04, 0.05), (0, -1.43, 2.025), 'Chrome', 0.004))
    return model('toilet_stalls', p)


def cable_coil():
    p = []
    for i in range(4):
        p.append(torus(0.16 + i * 0.012, 0.009, (0.0, 0.0, 0.01 + i * 0.012), 'Plastic', rot=(0.06 * i, 0.05, 0), seg=28, ring=6))
    p.append(rod((0.17, 0, 0.012), (0.6, 0.15, 0.009), 0.009, 'Plastic', 6))
    p.append(box((0.04, 0.05, 0.025), (0.62, 0.16, 0.013), 'Plastic', 0.004))
    return model('cable_coil', p)


def cable_run():
    p = [rod((-0.6, 0, 0.008), (0.0, 0.02, 0.008), 0.008, 'Plastic', 6), rod((0.0, 0.02, 0.008), (0.05, 0.02, 0.06), 0.008, 'Plastic', 6),
         rod((0.05, 0.02, 0.06), (0.05, 0.02, 0.3), 0.008, 'Plastic', 6), switch_plate_obj()]
    return model('cable_run', p)


def switch_plate_obj():
    return box((0.085, 0.02, 0.085), (0.05, 0.03, 0.32), 'Shell', 0.004)


def patch_cable():
    p = []
    for i in range(3):
        p.append(torus(0.06 + i * 0.006, 0.0035, (0, 0, 0.004 + i * 0.004), 'Can2', rot=(0.05 * i, 0.04, 0), seg=20, ring=5))
    for sx in (-1, 1):
        p.append(box((0.015, 0.03, 0.012), (sx * 0.08, 0.06, 0.006), 'Glass', 0.002))
    return model('patch_cable', p)


def flash_drive():
    return model('flash_drive', [box((0.045, 0.018, 0.008), (0, 0, 0.004), 'Plastic', 0.003), box((0.013, 0.012, 0.005), (0.029, 0, 0.004), 'Steel', 0.001)])


def hole_punch():
    p = [box((0.12, 0.1, 0.02), (0, 0, 0.01), 'Metal', 0.006)]
    lever = box((0.13, 0.08, 0.018), (0, 0, 0), 'Metal', 0.008)
    lever.rotation_euler = (0.18, 0, 0)
    lever.location = (0, 0.005, 0.055)
    p.append(lever)
    for sx in (-1, 1):
        p.append(cyl(0.008, 0.035, (sx * 0.04, -0.02, 0.035), 'Chrome', 10))
    return model('hole_punch', p)


def napkin_holder():
    p = [box((0.16, 0.06, 0.012), (0, 0, 0.006), 'Steel', 0.003)]
    for sy in (-1, 1):
        p.append(box((0.15, 0.004, 0.1), (0, sy * 0.028, 0.06), 'Steel', 0.002))
    p.append(box((0.14, 0.045, 0.11), (0, 0, 0.065), 'Paper', 0.004))
    return model('napkin_holder', p)


def towel_roll():
    p = [cyl(0.075, 0.018, (0, 0, 0.009), 'Steel', 24, bevel=0.003), cyl(0.008, 0.3, (0, 0, 0.16), 'Steel', 10)]
    p.append(cyl(0.06, 0.24, (0, 0, 0.14), 'Paper', 24, bevel=0.004))
    p.append(cyl(0.02, 0.242, (0, 0, 0.14), 'Cardboard', 14))
    return model('towel_roll', p)


def name_plate():
    p = [prism([(-0.035, 0.0), (0.035, 0.0), (0.0, 0.055)], -0.1, 0.1, 'WoodDark', 0.003)]
    p[0].rotation_euler = (math.pi / 2, 0, math.pi / 2)
    p[0].location = (0, 0, 0)
    p.append(box((0.17, 0.002, 0.03), (0, -0.0185, 0.026), 'Brass'))
    p[-1].rotation_euler = (-0.57, 0, 0)
    return model('name_plate', p)


def photo_frame():
    p = [box((0.18, 0.015, 0.22), (0, 0, 0.11), 'WoodDark', 0.004)]
    p.append(box((0.14, 0.002, 0.18), (0, -0.008, 0.11), 'Art'))
    leg = box((0.03, 0.006, 0.17), (0, 0, 0), 'WoodDark', 0.002)
    leg.rotation_euler = (-0.35, 0, 0)
    leg.location = (0, 0.04, 0.08)
    p.append(leg)
    for o in p:
        o.rotation_euler = (o.rotation_euler[0] - 0.12, 0, 0)
    return model('photo_frame', p)


def clipboard():
    p = [box((0.23, 0.32, 0.004), (0, 0, 0.002), 'Cork', 0.002)]
    p.append(box((0.21, 0.28, 0.002), (0, -0.01, 0.005), 'Paper'))
    p.append(box((0.1, 0.035, 0.012), (0, 0.14, 0.01), 'Steel', 0.003))
    return model('clipboard', p)


def folder():
    p = [box((0.235, 0.31, 0.003), (0, 0, 0.0015), 'Cardboard', 0.001)]
    p.append(box((0.225, 0.3, 0.008), (0.004, 0.003, 0.007), 'Paper'))
    p.append(box((0.235, 0.31, 0.003), (0.002, -0.002, 0.0125), 'Cardboard', 0.001))
    p.append(box((0.06, 0.012, 0.0032), (-0.06, 0.16, 0.0125), 'Cardboard', 0.001))
    return model('folder', p)


def magazine():
    p = [box((0.21, 0.28, 0.006), (0, 0, 0.003), 'Pages', 0.001)]
    p.append(box((0.212, 0.282, 0.001), (0, 0, 0.0065), 'Art'))
    return model('magazine', p)


def phone_book():
    p = [box((0.21, 0.28, 0.05), (0, 0, 0.025), 'Pages', 0.002)]
    p.append(box((0.215, 0.285, 0.003), (0, 0, 0.0515), 'Note', 0.001))
    p.append(box((0.215, 0.285, 0.003), (0, 0, 0.0015), 'Note', 0.001))
    p.append(box((0.006, 0.285, 0.053), (-0.107, 0, 0.0265), 'Note', 0.002))
    return model('phone_book', p)


def legal_pad():
    p = [box((0.21, 0.3, 0.008), (0, 0, 0.004), 'Note', 0.001)]
    p.append(box((0.21, 0.025, 0.01), (0, 0.15, 0.005), 'Red', 0.002))
    for i in range(10):
        p.append(box((0.19, 0.002, 0.0003), (0, 0.11 - i * 0.025, 0.0082), 'Book2'))
    return model('legal_pad', p)


def sticky_note():
    return model('sticky_note', [box((0.076, 0.076, 0.006), (0, 0, 0.003), 'Note', 0.001)])


def pen():
    p = [rod((-0.065, 0, 0.005), (0.06, 0, 0.005), 0.0045, 'Plastic', 10)]
    p.append(rod((0.06, 0, 0.005), (0.072, 0, 0.005), 0.0045, 'Chrome', 10, r2=0.001))
    p.append(box((0.04, 0.002, 0.003), (-0.04, 0.0045, 0.008), 'Chrome'))
    return model('pen', p)


def pencil():
    p = [rod((-0.08, 0, 0.004), (0.06, 0, 0.004), 0.0042, 'Note', 6)]
    p.append(rod((0.06, 0, 0.004), (0.08, 0, 0.004), 0.0042, 'Wood', 6, r2=0.0008))
    p.append(rod((-0.092, 0, 0.004), (-0.08, 0, 0.004), 0.0043, 'Red', 10))
    return model('pencil', p)


def cup_lid():
    return model('cup_lid', [cyl(0.045, 0.012, (0, 0, 0.006), 'Ceramic', 24, r2=0.04, bevel=0.002)])


def mousepad():
    return model('mousepad', [box((0.25, 0.21, 0.004), (0, 0, 0.002), 'Fabric', 0.002, 3)])


def paper_sheets():
    p = []
    for i, (dx, a) in enumerate(((0, 0), (0.01, 0.06), (-0.008, -0.04))):
        p.append(box((0.21, 0.297, 0.0008), (dx, 0, 0.0004 + i * 0.0009), 'Paper', rot=(0, 0, a)))
    return model('paper_sheets', p)


def pallet():
    """Palet kayu 1.2 × 1.0 × 0.144 m: 3 balok bawah, 9 balok kaki, papan atas."""
    p = []
    for y in (-0.45, 0, 0.45):
        p.append(box((1.2, 0.1, 0.022), (0, y, 0.011), 'Cardboard', 0.002))
        for x in (-0.55, 0, 0.55):
            p.append(box((0.1, 0.1, 0.078), (x, y, 0.061), 'Cardboard', 0.004))
    for x in (-0.55, 0, 0.55):
        p.append(box((0.1, 1.0, 0.022), (x, 0, 0.111), 'Cardboard', 0.002))
    for i in range(7):
        p.append(box((0.145 if i in (0, 6) else 0.1, 1.0, 0.022), (-0.5275 + i * 0.176, 0, 0.133), 'Cardboard', 0.003))
    return model('pallet', p)


def rug(name, w, d, band=0.1, fringe=False):
    """Karpet: alas tebal 12 mm bertepi membulat, pita tepi beda warna, rumbai di sisi pendek (opsional)."""
    p = [box((w, d, 0.012), (0, 0, 0.006), 'Fabric2', 0.005, 2)]
    p.append(box((w - 2 * band, d - 2 * band, 0.0125), (0, 0, 0.00625), 'Fabric', 0.003, 2))
    if fringe:
        for sx in (-1, 1):
            p.append(box((0.04, d - 0.04, 0.004), (sx * (w / 2 + 0.02), 0, 0.002), 'Pages'))
    return model(name, p)


def meeting_table_long(W=7.2, D=1.7):
    """Meja rapat panjang (sumbu X): daun kayu sudut membulat, dua kaki panel solid (tanpa tiang), balok tengah, kotak kabel."""
    p = [prism(rounded_rect(W, D, 0.25), 0.71, 0.755, 'Wood', 0.008, 2, name='mtop')]
    for sx in (-1, 1):
        x = sx * (W / 2 - 0.9)
        p.append(box((0.08, D - 0.5, 0.69), (x, 0, 0.365), 'Metal', 0.01))
        p.append(box((0.16, D - 0.42, 0.03), (x, 0, 0.015), 'Metal', 0.008))
    p.append(box((W - 1.9, 0.12, 0.08), (0, 0, 0.66), 'Metal', 0.008))
    for x in (-1.5, 1.5):
        p.append(box((0.36, 0.14, 0.008), (x, 0, 0.757), 'Grille', 0.002))
    return model('meeting_table_long', p)


def led_linear(L=3.0):
    """Lampu gantung linear LED modern: bilah aluminium hitam tipis, strip cahaya di bawah, 2 kabel ke plafon.
    Titik asal di plafon (z=0), menggantung ke bawah."""
    p = [box((L, 0.07, 0.05), (0, 0, -0.85), 'Metal', 0.006)]
    p.append(box((L - 0.04, 0.05, 0.006), (0, 0, -0.877), 'Glow'))
    for sx in (-1, 1):
        p.append(rod((sx * (L / 2 - 0.25), 0, 0), (sx * (L / 2 - 0.25), 0, -0.82), 0.0025, 'Metal', 6))
        p.append(cyl(0.03, 0.012, (sx * (L / 2 - 0.25), 0, -0.006), 'Metal', 14))
    return model('led_linear', p)


def chair_conference():
    """Kursi rapat eksekutif empuk (2026-11-30): sandaran kulit tebal berlapis busa (melengkung, bertepi membulat,
    jahitan kanal horizontal), dudukan bantal tebal bertepi air terjun, sandaran lengan berbantal, kaki bintang & tiang
    grafit gelap (tanpa chrome putih). Depan = −Y (glTF +Z)."""
    p = []
    p.append(cyl(0.055, 0.06, (0, 0, 0.1), 'Metal', 16, bevel=0.01))
    for k in range(5):
        a = k * 2 * math.pi / 5
        ex, ey = math.sin(a) * 0.33, -math.cos(a) * 0.33
        p.append(rod((math.sin(a) * 0.04, -math.cos(a) * 0.04, 0.1), (ex, ey, 0.075), 0.024, 'Metal', 10, r2=0.015))
        p.append(cyl(0.022, 0.03, (ex, ey, 0.065), 'Metal', 10))
        p.append(sphere(0.032, (ex, ey, 0.032), 'Plastic', scale=(1, 0.7, 1), segs=12, rings=8))
    p.append(cyl(0.04, 0.14, (0, 0, 0.18), 'Plastic', 16, r2=0.032))
    p.append(cyl(0.024, 0.16, (0, 0, 0.31), 'Metal', 14))
    p.append(box((0.22, 0.24, 0.05), (0, 0.01, 0.395), 'Metal', 0.012))
    # dudukan: cangkang + bantal tebal sangat membulat + bantal atas (dua lapis busa)
    p.append(box((0.5, 0.48, 0.03), (0, 0.0, 0.425), 'Plastic', 0.012))
    p.append(box((0.54, 0.52, 0.09), (0, -0.01, 0.478), 'Leather', 0.042, 5))
    p.append(box((0.46, 0.42, 0.03), (0, -0.02, 0.525), 'Leather', 0.014, 4))
    # sandaran empuk: permukaan melengkung tebal (busa) + bantal lumbar menonjol + jahitan kanal
    rows = []
    for i in range(9):
        t = i / 8
        z = 0.6 + t * 0.52
        y = 0.27 + t * 0.07
        hw = 0.25 - 0.03 * abs(t - 0.45) * 2
        rows.append([(-hw + 2 * hw * j / 10, y - 0.06 * (1 - (2 * j / 10 - 1) ** 2), z) for j in range(11)])
    p.append(surface('pad_back', rows, 'Leather', 0.075, 2))
    p.append(box((0.36, 0.05, 0.12), (0, 0.235, 0.72), 'Leather', 0.024, 4, rot=(0.12, 0, 0)))
    for k in range(3):
        z = 0.86 + k * 0.08
        t = (z - 0.6) / 0.52
        p.append(box((0.38, 0.006, 0.006), (0, 0.27 + t * 0.07 - 0.075 - 0.002, z), 'Grille', 0.002, rot=(0.13, 0, 0)))
    # rangka belakang & tulang punggung grafit
    p.append(rod((0, 0.13, 0.4), (0, 0.31, 0.6), 0.022, 'Metal', 10))
    p.append(box((0.08, 0.03, 0.4), (0, 0.345, 0.8), 'Metal', 0.01, rot=(0.12, 0, 0)))
    # sandaran lengan berbantal
    for s_ in (-1, 1):
        x = s_ * 0.285
        p.append(rod((s_ * 0.2, 0.08, 0.43), (x, 0.08, 0.47), 0.013, 'Metal', 8))
        p.append(rod((x, 0.08, 0.47), (x, 0.06, 0.65), 0.015, 'Metal', 8))
        p.append(box((0.08, 0.27, 0.045), (x, 0.0, 0.672), 'Leather', 0.02, 4))
    return model('chair_conference', p)

def meeting_table_walnut(W=7.2, D=1.7):
    """Meja rapat modern gelap: daun walnut 5 cm bertepi miring (tipis terlihat dari samping), list aluminium di tepi,
    dasar pedestal hitam pejal menjorok ke dalam (tempat cahaya hangat di bawah meja), 2 kotak kabel tanam."""
    p = []
    top = prism(rounded_rect(W, D, 0.12), 0.725, 0.758, 'WoodDark', 0.006, 2, name='mtop')
    p.append(top)
    # sisi bawah miring (knife edge): lapisan sedikit lebih kecil di bawah daun
    p.append(prism(rounded_rect(W - 0.08, D - 0.08, 0.1), 0.705, 0.726, 'WoodDark', 0.004, 2, name='mtop2'))
    # list aluminium tipis mengelilingi daun
    p.append(prism(rounded_rect(W + 0.006, D + 0.006, 0.123), 0.738, 0.744, 'Chrome', 0, 1, name='inlay'))
    # dasar pedestal pejal hitam (dua blok + balok penghubung), menjorok 45 cm dari tepi
    for sx in (-1, 1):
        p.append(box((1.6, D - 0.9, 0.68), (sx * (W / 2 - 1.55), 0, 0.37), 'Metal', 0.012))
        p.append(box((1.64, D - 0.86, 0.03), (sx * (W / 2 - 1.55), 0, 0.015), 'Metal', 0.006))
    p.append(box((W - 4.7, 0.3, 0.12), (0, 0, 0.64), 'Metal', 0.01))
    for x in (-1.5, 1.5):
        p.append(box((0.38, 0.14, 0.006), (x, 0, 0.759), 'Grille', 0.002))
        p.append(box((0.3, 0.004, 0.003), (x, 0.0, 0.7625), 'Chrome'))
    return model('meeting_table_walnut', p)


def build_batch5():
    chair_conference()
    meeting_table_walnut()
    meeting_table_long()
    led_linear()
    pallet()
    for n, (w, d) in enumerate([(3, 2), (2.4, 1.6), (2, 1.4), (3.2, 2.2), (2.6, 1.8)], 1):
        rug(f'rug_{n}', w, d, 0.12 if n != 3 else 0.06, fringe=n in (2, 4))
    rug('lobby_rug', 3.4, 2.8, 0.1)
    rug('door_mat', 2.4, 1.4, 0.05)
    for prof in ('dr', 'ds', 'pp'):
        run(prof, f'{prof}_long', 2.5)
        run(prof, f'{prof}_short', 1.25)
        run(prof, f'{prof}_tee', 1.25, branch=1)
        run(prof, f'{prof}_cross', 1.25, branch=2)
        run(prof, f'{prof}_elbow', 1.25, elbow=True)
        run(prof, f'{prof}_vent', 1.25, vent=True)
        run(prof, f'{prof}_cap', 0.3, cap=True)
    # duct bulat tergeletak di halaman (stok material): tanpa batang gantung
    run('dr', 'dr_tee_free', 1.25, branch=1, hung=False)
    run('dr', 'dr_cross_free', 1.25, branch=2, hung=False)
    run('dr', 'dr_elbow_free', 1.25, elbow=True, hung=False)
    cable_tray('tray_long', 2.5)
    cable_tray('tray_short', 1.25)
    cable_tray('tray_tee', 1.25, branch=1)
    cable_tray('tray_cross', 1.25, branch=2)
    cable_tray('tray_elbow', 1.25, elbow=True)
    cable_tray('tray_end', 1.25, drop=True)
    gas_cylinder(); bike_stand(); downpipe(); gutter_head(); green_screen(); guillotine(); trimmer(); plinth()
    fruit_bowl(); plates(); card_reader(); keypad(); alarm_pull(); lift_buttons(); socket_plate(); switch_plate(); floor_box()
    pen_tablet(); pen_display(); stylus(); stylus_stand(); whisky_bottle(); tumbler()
    divider('divider_2', -2.0, 0.0); divider('divider_1', 0.0, 1.0)
    toilet_stalls(); cable_coil(); cable_run(); patch_cable(); flash_drive(); hole_punch(); napkin_holder(); towel_roll()
    name_plate(); photo_frame(); clipboard(); folder(); magazine(); phone_book(); legal_pad(); sticky_note(); pen(); pencil()
    cup_lid(); mousepad(); paper_sheets()


def build():
    reception_desk()
    sofa_3()
    armchair()
    coffee_round()
    side_table()
    sculpture_rings()
    pendant_ring()
    pendant_dome()
    plant_tall()
    plant_snake()
    plant_bush()
    plant_desk()
    monitor()
    keyboard()
    mouse()
    pc_tower()
    cabinet(1.3, 4, 'cabinet_tall')
    cabinet(0.75, 2, 'cabinet_low')
    fridge()
    water_cooler()
    aquarium()
    # rentang & tinggi sama dengan isi rak di Furniture.tsx (BOOKS)
    books('books_01', -0.45, 0.45, 0.29, 1)
    books('books_02', -0.49, 0.49, 0.30, 2)
    books('books_03', -0.48, 0.48, 0.30, 3)
    books('books_05', -0.19, 0.19, 0.37, 5)
    books('books_06', -0.03, 0.21, 0.38, 6)
    books('books_07', -0.18, 0.18, 0.38, 7)
    books('books_04', -0.2, 0.2, 0.19, 4, stack=True)
    books('books_08', -0.2, 0.2, 0.17, 8, stack=True)
    server_rack()
    toilet()
    urinal()
    sink_vanity()
    cubicle_wall(2.0, 'cubicle_wall_2', -2.0)
    cubicle_wall(1.0, 'cubicle_wall_1', 0.0)
    cubicle_post()
    desk_work()
    door_leaf('door_leaf')
    door_leaf('door_leaf_glass', glass=True)
    vending()
    door_casing('door_casing')
    door_casing('door_casing_large', 1.9, 2.35)
    kitchen_counter('kitchen_counter')
    kitchen_counter('kitchen_counter_sink', sink=True)
    wall_cabinet()
    photocopier()
    art_frame('art_portrait', 0.6, 0.8)
    art_frame('art_landscape', 1.0, 0.7)
    tripod_camera()
    softbox_light()
    wall_clock()
    whiteboard('whiteboard_mobile', True)
    whiteboard('whiteboard_wall', False)
    flipchart()
    tv_panel('tv_wall', False)
    tv_panel('tv_rolling', True)
    fire_extinguisher()
    waste_bin()
    tree_round()
    pine()
    lamp_post()
    bench()
    hedge()
    entrance_canopy()
    elevator_front()
    downlight()
    panel_light()
    ac_cassette()
    ac_split()
    bollard()
    corkboard()
    desk_lamp()
    desk_phone()
    headphones()
    security_camera()
    smoke_detector()
    projector()
    cardboard_box('cardboard_box')
    cardboard_box('cardboard_open', open_=True)
    stapler()
    calculator()
    router()
    speaker()
    pen_cup()
    microwave()
    espresso()
    coffee_drip()
    kettle()
    toaster()
    blender_jar()
    mug()
    cup_paper('cup_paper')
    cup_paper('cup_paper_open', open_=True)
    laptop()
    paper_shredder()
    hand_dryer()
    paper_towel()
    soap_dispenser()
    toilet_paper()
    folder_tray()
    folder_holder()
    paper_pile()
    projector_screen('projector_screen')
    projector_screen('projector_screen_up', down=False)
    electric_panel()
    bottle()
    can()
    coffee_tray()
    bathroom_mirror()
    shelf_wall('shelf_wall_1', [0.0])
    shelf_wall('shelf_wall_3', [0.0, 0.33, 0.66])
    shelf_wall('shelf_wall_c', [0.04, 0.28, 0.53], centered=True)
    server_node()
    mini_fridge()
    crt_monitor()
    utility_cart()
    ohp()
    fluorescent()
    typewriter()
    fax_machine()
    printer_3d()
    knife_block()
    pan()
    chopping_board()
    milk_carton()
    laptop_stand()
    desk_treadmill()
    fan_desk()
    briefcase()
    ups_cabinet()
    for n in range(1, 8):
        bookcase(n)
    pool_table()
    cue_rack()
    pool_lamp()
    communal_table()
    build_batch5()
    drafting_table()
    coat_rack()
    mic_stand()
    mic_desk()

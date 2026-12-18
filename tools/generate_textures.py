"""Generates every texture in ../textures. Needs Python 3 with numpy and Pillow.

    python tools/generate_textures.py            all textures
    python tools/generate_textures.py molten     just one

Each texture is one die face, 256x256 (the size Dice So Nice draws), in up to four maps:
    <name>.webp         colour
    <name>-bump.webp    height, white = high
    <name>-finish.webp  green = roughness, blue = metalness
    <name>-glow.webp    emitted light (only for textures that glow)

Numbers sit in the middle of the face, so patterns are kept calm there.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "textures"
N = 512  # working size, halved on save
Y, X = np.mgrid[0:N, 0:N] / N
RADIUS = np.hypot(X - 0.5, Y - 0.55)


# --- building blocks ---------------------------------------------------------

def rgb(hex_color):
    return np.array([int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def norm(a):
    return (a - a.min()) / (a.max() - a.min())


def smooth(lo, hi, a):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def blur(a, radius):
    k = np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None, :] ** 2
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * radius) ** 2 * k)).real


def noise(seed, scale, octaves=5, gain=0.5):
    """Fractal noise in 0..1. `scale` is the number of features across the face."""
    rng = np.random.default_rng(seed)
    total = np.zeros((N, N))
    for o in range(octaves):
        cells = max(2, int(scale * 2 ** o))
        if cells > N:
            break
        grid = Image.fromarray(rng.random((cells + 3, cells + 3)).astype("f4"))
        total += gain ** o * np.asarray(grid.resize((N, N), Image.BICUBIC, box=(1, 1, cells + 2, cells + 2)))
    return norm(total)


def voronoi(seed, count, warp=0.0):
    """Distance to the nearest cell border, and a random value per cell."""
    rng = np.random.default_rng(seed)
    pts = rng.random((count, 2)) * 1.3 - 0.15
    for _ in range(3):  # spread the points out a little
        d = ((pts[:, None] - pts[None]) ** 2).sum(-1) + np.eye(count) * 9
        near = pts[d.argmin(1)]
        pts += (pts - near) * 0.15
    x = X + warp * (noise(seed + 1, 5) - 0.5)
    y = Y + warp * (noise(seed + 2, 5) - 0.5)
    d = (x[..., None] - pts[:, 0]) ** 2 + (y[..., None] - pts[:, 1]) ** 2
    order = np.argpartition(d, 1, axis=-1)[..., :2]
    a, b = pts[order[..., 0]], pts[order[..., 1]]
    da = np.take_along_axis(d, order[..., :1], -1)[..., 0]
    db = np.take_along_axis(d, order[..., 1:2], -1)[..., 0]
    border = np.abs(db - da) / (2 * np.sqrt(((a - b) ** 2).sum(-1)) + 1e-9)
    nearest = np.where(da <= db, order[..., 0], order[..., 1])
    return border, rng.random(count)[nearest]


def ramp(t, *stops):
    """Colour gradient: stops are (position, hex)."""
    pos = [p for p, _ in stops]
    cols = np.array([rgb(c) for _, c in stops])
    return np.stack([np.interp(t, pos, cols[:, i]) for i in range(3)], -1)


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def rune(draw, rng, cx, cy, rot, size, scale):
    """Draw one made-up rune: strokes between the points of a 3x4 grid."""
    stem = rng.choice([-1, 0, 1])
    strokes = [((stem, -1.5), (stem, 1.5))]
    for _ in range(rng.integers(2, 4)):
        p = (int(rng.integers(-1, 2)), rng.integers(0, 4) - 1.5)
        q = (stem, rng.integers(0, 4) - 1.5)
        strokes.append((p, q))
    for stroke in strokes:
        pts = [((cx + size * (u * 0.62 * np.cos(rot) - v * 0.8 * np.sin(rot))) * N * scale,
                (cy + size * (u * 0.62 * np.sin(rot) + v * 0.8 * np.cos(rot))) * N * scale) for u, v in stroke]
        draw.line(pts, fill=255, width=int(3.6 * scale))
        for x, y in pts:
            r = 1.8 * scale
            draw.ellipse((x - r, y - r, x + r, y + r), fill=255)


def save(name, arr):
    arr = np.broadcast_to(arr[..., None], (N, N, 3)) if arr.ndim == 2 else arr
    img = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype("u1")).resize((N // 2, N // 2), Image.LANCZOS)
    img.save(OUT / f"{name}.webp", quality=92, method=6)


def write(name, color, height, rough, metal, glow=None):
    save(name, color)
    save(f"{name}-bump", height)
    full = lambda v: np.broadcast_to(np.asarray(v, float), (N, N))
    save(f"{name}-finish", np.stack([full(1.0), full(rough), full(metal)], -1))
    if glow is not None:
        save(f"{name}-glow", glow)


# --- textures ----------------------------------------------------------------

def molten():
    """Cooling basalt crust with lava in the cracks."""
    border, cell = voronoi(11, 26, warp=0.16)
    fine, _ = voronoi(12, 90, warp=0.10)
    calm = smooth(0.10, 0.34, RADIUS)
    heat = smooth(0.35, 0.65, noise(13, 3)) * 0.6 + 0.4
    crack = np.exp(-(border / (0.005 + 0.006 * heat * calm)) ** 2) * (0.25 + 0.75 * calm)
    small = np.exp(-(fine / 0.005) ** 2) * 0.35 * calm * heat
    halo = np.exp(-border / 0.022) * 0.28 * calm * heat
    lava = np.clip(crack * (0.6 + 0.4 * heat) + small + halo, 0, 1)
    rock = ramp(noise(14, 9) * 0.65 + cell * 0.35, (0, "#120d0c"), (0.6, "#2a201d"), (1, "#43342e"))
    hot = ramp(lava, (0, "#000000"), (0.3, "#7a1200"), (0.65, "#e63c00"), (1, "#ff8a1c"))
    height = 1 - 0.55 * np.exp(-(border / 0.02) ** 2) - 0.2 * np.exp(-(fine / 0.008) ** 2) - 0.25 * noise(15, 16)
    write("molten", np.maximum(rock * (1 - crack[..., None]), hot), height, 0.85 - 0.25 * cell, 0.0, hot)


def kintsugi(name, base_a, base_b, seed):
    """Glazed ceramic, broken and mended with gold."""
    border, _ = voronoi(seed, 9, warp=0.10)
    width = 0.007 + 0.006 * noise(seed + 5, 7)
    seam = smooth(1.25, 0.75, border / width)
    for cx, cy in ((0.17, 0.80), (0.86, 0.70), (0.5, 0.09)):  # pooled drops of gold
        wobble = 0.018 * (0.7 + 0.6 * noise(seed + 9, 8))
        seam = np.maximum(seam, smooth(1.1, 0.9, np.hypot(X - cx, Y - cy) / wobble))
    glaze = mix(np.ones((N, N, 3)) * rgb(base_a), rgb(base_b), noise(seed + 3, 4))
    # fine crackle in the glaze
    craze, _ = voronoi(seed + 7, 130, warp=0.05)
    glaze = glaze * (1 - 0.10 * np.exp(-(craze / 0.0025) ** 2))[..., None]
    gold = ramp(noise(seed + 4, 14), (0, "#c98a1e"), (0.5, "#eebb4d"), (1, "#ffe08a"))
    height = np.clip(0.80 + 0.2 * blur(seam, 2.5), 0, 1)
    write(name, mix(glaze, gold, seam), height, 0.36 - 0.06 * seam, seam)


def scales(rows, cols, blunt, seed):
    """Overlapping scales: shade and height."""
    best = np.zeros((N, N))
    shade = np.ones((N, N)) * 0.15
    rng = np.random.default_rng(seed)
    # rows are drawn bottom to top so each one overlaps the row beneath it
    for r in range(rows + 2, -3, -1):
        for c in range(-1, cols + 2):
            cx = (c + 0.5 * (r % 2)) / cols
            cy = r / rows
            u = (X - cx) * cols
            v = (Y - cy) * rows
            # a shield: v runs from the root (-0.9) to the tip (1.1)
            t = (v + 0.9) / 2.0
            half = 0.56 * np.sqrt(np.clip(1 - np.clip((t - 0.35) / 0.65, 0, 1) ** blunt, 0, 1))
            inside = (t > 0) & (t < 1) & (np.abs(u) < half)
            edge = np.clip((half - np.abs(u)) / 0.22, 0, 1) * np.clip((1 - t) / 0.12, 0, 1)
            ridge = np.exp(-(u / 0.07) ** 2)
            tone = 0.42 + 0.42 * t + 0.16 * ridge + rng.uniform(-0.07, 0.07)
            val = tone * (0.45 + 0.55 * edge)
            hgt = 0.35 + 0.40 * t * smooth(0, 1, edge) + 0.25 * ridge * edge
            shade = np.where(inside, val, shade)
            best = np.where(inside, hgt, best)
    grain = 0.90 + 0.20 * (noise(22, 24) - 0.5)
    return np.clip(shade * grain * 1.18, 0, 1), best


def diamonds(across, down):
    """A lattice of diamonds: distance to the border (0..1, 1 = centre), offset from the centre, and checker."""
    p, q = (X - 0.5) * across + (Y - 0.55) * down, (X - 0.5) * across - (Y - 0.55) * down
    ip, iq = np.round(p), np.round(q)
    fp, fq = (p - ip) * 2, (q - iq) * 2
    return 1 - np.maximum(np.abs(fp), np.abs(fq)), fp, fq, ip, iq


def dragonhide():
    """Horned scales in grey, tinted by each skin's colour."""
    shade, height = scales(9, 7, 1.8, 21)
    write("dragonhide", shade, blur(height, 1.2) * 0.8 + 0.2, 0.46 - 0.16 * norm(height), 0.35)


def dragonplate():
    """Broad metal scales in grey, tinted by each skin's colour."""
    shade, height = scales(7, 5, 3.2, 23)
    shade = 0.30 + 0.70 * shade
    write("dragonplate", shade, blur(height, 1.2) * 0.6 + 0.4, 0.44 - 0.12 * norm(height), 0.55)


def dragongem():
    """Faceted crystal scales in grey, tinted by each skin's colour."""
    depth, fp, fq, ip, iq = diamonds(5, 3.6)
    up = np.abs(fp) > np.abs(fq)
    facet = np.where(up, np.where(fp > 0, 0.42, 0.95), np.where(fq > 0, 0.80, 0.60))
    rng = np.random.default_rng(24)
    vary = rng.uniform(-0.12, 0.12, 4096)[((ip * 31 + iq * 17).astype(int)) % 4096]
    table = smooth(0.44, 0.47, depth)
    streak = 0.12 * (noise(25, 5) - 0.5)
    shade = facet * (1 - table) + 0.74 * table + vary + streak
    line = np.exp(-(depth / 0.035) ** 2) + 0.6 * np.exp(-((depth - 0.455) / 0.025) ** 2)
    shade = np.clip(shade + 0.30 * line, 0, 1)
    write("dragongem", shade, 0.70 + 0.30 * np.minimum(depth / 0.45, 1), 0.34, 0.0)


def astral():
    """Deep space: nebula clouds and stars."""
    warp = noise(31, 3)
    cloud = norm(noise(32, 3, 6, 0.55) + 0.7 * warp)
    dust = noise(33, 4, 6, 0.6)
    sky = ramp(cloud, (0, "#05040f"), (0.40, "#120f3a"), (0.60, "#3b1c78"), (0.78, "#a12f9c"), (0.92, "#f08ac0"), (1, "#ffe1ee"))
    teal = ramp(dust, (0, "#000000"), (0.55, "#000000"), (0.8, "#0d6f8f"), (1, "#5fe0ea"))
    color = np.clip(sky + teal * 0.8, 0, 1) * (0.45 + 0.55 * smooth(0.05, 0.36, RADIUS))[..., None]
    rng = np.random.default_rng(34)
    stars = np.zeros((N, N))
    for i in range(170):
        x, y = rng.random(2) * N
        big = i < 12
        if big and np.hypot(x / N - 0.5, y / N - 0.55) < 0.22:
            continue
        size = rng.uniform(1.8, 2.8) if big else rng.uniform(0.7, 1.2)
        px, py = X * N - x, Y * N - y
        power = 1.0 if big else rng.uniform(0.25, 0.9)
        stars = np.maximum(stars, power * np.exp(-(px ** 2 + py ** 2) / (2 * size ** 2)))
        if big:
            spikes = np.exp(-np.abs(px) / 7) * np.exp(-(py / 1.0) ** 2) + np.exp(-np.abs(py) / 7) * np.exp(-(px / 1.0) ** 2)
            stars = np.maximum(stars, 0.9 * spikes)
    light = np.clip(stars, 0, 1)[..., None] * rgb("#e8f0ff")
    glow = np.clip(light + color * smooth(0.62, 0.95, cloud)[..., None] * 0.35, 0, 1)
    write("astral", np.maximum(color, light), np.ones((N, N)), 0.38, 0.0, glow)


def damascus():
    """Pattern-welded steel."""
    flow = noise(41, 2, 3, 0.4) * 3.2 + 3.0 * Y + noise(42, 7, 3) * 0.45
    tri = np.abs((flow * 2.6) % 1 - 0.5) * 2
    band = smooth(0.2, 0.8, tri)
    band = 1 - (1 - band) * (0.25 + 0.75 * smooth(0.10, 0.34, RADIUS))
    brushed = blur(np.random.default_rng(43).random((N, N)), 0.8)
    steel = ramp(band, (0, "#858c94"), (0.5, "#b4babf"), (1, "#e2e6e9"))
    color = steel * (0.94 + 0.12 * norm(brushed))[..., None]
    write("damascus", color, 0.90 + 0.10 * band, 0.52 - 0.14 * band, 0.85)


def malachite():
    """Banded green stone."""
    rng = np.random.default_rng(51)
    field = np.full((N, N), 9.0)
    warp_x, warp_y = noise(52, 4) - 0.5, noise(53, 4) - 0.5
    for _ in range(6):  # bands grow outward from a few centres
        cx, cy = rng.random(2) * 1.3 - 0.15
        field = np.minimum(field, np.hypot(X + 0.22 * warp_x - cx, Y + 0.22 * warp_y - cy) + rng.uniform(0, 0.08))
    rings = field * 13 + 0.6 * noise(54, 6)
    t = 0.5 + 0.5 * np.sin(rings * 2 * np.pi * 0.62 + 1.6 * np.sin(rings * 1.9))
    fine = 0.5 + 0.5 * np.sin(rings * 2 * np.pi * 3.1)
    t = np.clip(0.80 * t + 0.20 * fine, 0, 1)
    color = ramp(t, (0, "#02281c"), (0.35, "#06553a"), (0.65, "#128a5c"), (0.88, "#45bf86"), (1, "#8fe3b4"))
    color = color * (0.40 + 0.60 * smooth(0.10, 0.36, RADIUS))[..., None]
    write("malachite", color, np.ones((N, N)), 0.36, 0.0)


def frost():
    """Clear ice with trapped fractures and a frosted rim."""
    border, cell = voronoi(61, 14, warp=0.05)
    fine, _ = voronoi(62, 60, warp=0.04)
    calm = smooth(0.08, 0.32, RADIUS)
    depth = noise(63, 3, 5)
    color = ramp(depth * 0.7 + cell * 0.3, (0, "#2f86b8"), (0.45, "#6dbbdd"), (0.8, "#b4e2f2"), (1, "#e4f7fd"))
    sheet = np.exp(-border / 0.035) * 0.45 * (0.3 + 0.7 * cell)
    line = np.exp(-(border / 0.0045) ** 2) * 0.9 + np.exp(-(fine / 0.003) ** 2) * 0.30
    white = np.clip((sheet + line) * (0.25 + 0.75 * calm) + smooth(0.40, 0.62, RADIUS + 0.12 * (noise(64, 12) - 0.5)) * 0.6, 0, 1)
    height = 1 - 0.30 * np.exp(-(border / 0.006) ** 2) - 0.12 * noise(65, 20)
    write("frost", mix(color, rgb("#ffffff"), white), height, 0.34 + 0.25 * white, 0.0)


def eldritch():
    """Black stone carved with glowing sigils."""
    rng = np.random.default_rng(77)
    scale = 3
    img = Image.new("L", (N * scale, N * scale))
    draw = ImageDraw.Draw(img)
    # rings of runes around the number
    for ring, (radius, count, size) in enumerate(((0.27, 11, 0.030), (0.41, 16, 0.034), (0.55, 20, 0.036))):
        for i in range(count):
            a = 2 * np.pi * (i + 0.5 * (ring % 2)) / count
            cx, cy = 0.5 + radius * np.cos(a), 0.55 + radius * np.sin(a)
            rot = a + np.pi / 2
            rune(draw, rng, cx, cy, rot, size, scale)
    for radius in (0.205, 0.34, 0.48):
        r = radius * N * scale
        cx, cy = 0.5 * N * scale, 0.55 * N * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=255, width=int(2.4 * scale))
    carved = np.asarray(img.resize((N, N), Image.LANCZOS)) / 255
    halo = np.clip(blur(carved, 6) * 0.9, 0, 1)
    power = 0.65 + 0.35 * noise(72, 4)
    stone = ramp(noise(73, 8, 6, 0.6), (0, "#0a0d0f"), (0.6, "#1c2324"), (1, "#364142"))
    light = ramp(np.clip(carved * power + halo * 0.32, 0, 1), (0, "#000000"), (0.35, "#0a5a34"), (0.75, "#2bea84"), (1, "#c4ffd9"))
    height = 0.95 - 0.5 * carved - 0.18 * noise(74, 22)
    write("eldritch", np.maximum(stone * (1 - carved[..., None]), light), height, 0.78, 0.0, light)


def opal():
    """Milky opal with flashes of colour."""
    border, cell = voronoi(81, 48, warp=0.22)
    _, cell2 = voronoi(82, 110, warp=0.16)
    hue = (0.55 * noise(83, 3) + 0.30 * cell + 0.15 * cell2) % 1
    flash = ramp(hue, (0.0, "#f0608f"), (0.25, "#f2b070"), (0.42, "#8fdc90"), (0.58, "#4fc9c4"), (0.75, "#6a98ee"), (1.0, "#b77af0"))
    amount = (0.30 + 0.60 * smooth(0.3, 0.75, noise(84, 4))) * (0.35 + 0.65 * smooth(0.06, 0.34, RADIUS))
    color = mix(np.ones((N, N, 3)) * rgb("#cfc4d8"), flash, amount)
    write("opal", color, np.ones((N, N)), 0.34 + 0.06 * cell, 0.0)


def verdigris():
    """Old copper under a green patina."""
    patch = norm(noise(91, 4, 7, 0.62) + 0.35 * noise(92, 14))
    patina = smooth(0.44, 0.58, patch - 0.10 * (1 - smooth(0.08, 0.32, RADIUS)))
    copper = ramp(noise(93, 18), (0, "#c46a3a"), (0.5, "#ee9a66"), (1, "#ffc79c"))
    tarnish = smooth(0.30, 0.46, patch)
    copper = copper * (1 - 0.32 * tarnish * (1 - patina))[..., None]
    crust = ramp(noise(94, 12, 6, 0.65), (0, "#1d6b60"), (0.5, "#3fa08d"), (1, "#9adbc4"))
    height = 0.72 + 0.28 * patina * noise(95, 24) + 0.08 * (1 - patina)
    write("verdigris", mix(copper, crust, patina), height, 0.42 + 0.45 * patina, 0.8 * (1 - patina))


def fire():
    """Licking flames."""
    sway = 0.16 * (noise(141, 3) - 0.5) * (1.2 - Y)
    rng = np.random.default_rng(142)
    grid = Image.fromarray(rng.random((8, 15)).astype("f4")).resize((N, N), Image.BICUBIC)
    tongues = np.asarray(grid)
    fine = noise(143, 8, 5, 0.55)
    col = np.clip(((X + sway) * N).astype(int), 0, N - 1)
    row = np.clip(((Y + 0.10 * (fine - 0.5)) * N).astype(int), 0, N - 1)
    heat = norm(tongues[row, col]) * 0.75 + 0.35 * fine + 0.55 * (Y - 0.5)
    heat = norm(heat) * (0.62 + 0.38 * smooth(0.06, 0.32, RADIUS))
    flame = ramp(heat, (0, "#140302"), (0.30, "#4a0a02"), (0.50, "#b32400"), (0.66, "#f05a00"), (0.82, "#ffa01c"), (1, "#ffdc6a"))
    glow = flame * smooth(0.34, 0.80, heat)[..., None]
    write("fire", flame, 0.75 + 0.25 * blur(heat, 2), 0.55, 0.0, glow)


def cold():
    """Snow crystals growing over dark ice."""
    scale = 3
    img = Image.new("L", (N * scale, N * scale))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(151)

    def arm(x, y, angle, length, width, depth):
        x2, y2 = x + length * np.cos(angle), y + length * np.sin(angle)
        draw.line([(x * N * scale, y * N * scale), (x2 * N * scale, y2 * N * scale)], fill=255, width=max(2, int(width * scale)))
        if depth:
            for at in (0.35, 0.58, 0.80):
                bx, by = x + (x2 - x) * at, y + (y2 - y) * at
                for side in (-1, 1):
                    arm(bx, by, angle + side * np.pi / 3, length * 0.42 * (1.15 - at), width * 0.65, depth - 1)

    for cx, cy, size in ((0.10, 0.88, 0.27), (0.90, 0.84, 0.25), (0.50, 0.06, 0.23), (0.12, 0.28, 0.17), (0.88, 0.30, 0.18), (0.50, 0.99, 0.15)):
        turn = rng.uniform(0, np.pi / 3)
        for i in range(6):
            arm(cx, cy, turn + i * np.pi / 3, size, 3.0, 2)
    flake = np.asarray(img.resize((N, N), Image.LANCZOS)) / 255
    calm = 0.35 + 0.65 * smooth(0.14, 0.30, RADIUS)
    ice = ramp(0.55 * noise(152, 3) + 0.45 * smooth(0.1, 0.7, RADIUS), (0, "#06183a"), (0.5, "#0f4480"), (1, "#3f9bd0"))
    halo = np.clip(blur(flake, 5), 0, 1)
    color = mix(ice, rgb("#eefaff"), np.clip(flake * 0.95 + halo * 0.4, 0, 1) * calm)
    glow = ramp(np.clip(flake * 0.8 + halo * 0.35, 0, 1) * calm, (0, "#000000"), (0.5, "#1c6fb0"), (1, "#a8e4ff"))
    write("cold", color, 0.82 + 0.18 * flake, 0.36 + 0.2 * flake, 0.0, glow)


def lightning():
    """Forked bolts in a storm cloud."""
    scale = 2
    img = Image.new("L", (N * scale, N * scale))
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(163)

    def bolt(x, y, angle, length, width, depth):
        steps = max(3, int(length / 0.035))
        for i in range(steps):
            a = angle + rng.uniform(-0.75, 0.75)
            x2, y2 = x + 0.035 * np.cos(a), y + 0.035 * np.sin(a)
            w = width * (1 - 0.6 * i / steps)
            draw.line([(x * N * scale, y * N * scale), (x2 * N * scale, y2 * N * scale)], fill=255, width=max(2, int(w * scale)))
            x, y = x2, y2
            if depth and rng.random() < 0.28:
                bolt(x, y, angle + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0), length * 0.40, w * 0.6, depth - 1)

    bolt(0.12, -0.02, 1.45, 1.1, 5.5, 2)
    bolt(0.92, -0.02, 1.75, 1.1, 5.0, 2)
    bolt(0.50, 0.00, 0.35, 0.40, 3.0, 1)
    bolt(0.15, 0.95, -0.15, 0.75, 3.5, 1)
    core = np.asarray(img.resize((N, N), Image.LANCZOS)) / 255
    calm = 0.25 + 0.75 * smooth(0.14, 0.28, RADIUS)
    power = np.clip(core + 1.6 * blur(core, 5) + 1.2 * blur(core, 16), 0, 1) * calm
    cloud = ramp(noise(164, 4, 6, 0.55), (0, "#090b1c"), (0.6, "#1d2450"), (1, "#46549a"))
    light = ramp(power, (0, "#000000"), (0.30, "#1b2fa8"), (0.65, "#5d9bff"), (1, "#f2f8ff"))
    write("lightning", np.maximum(cloud, light), 0.85 + 0.15 * noise(164, 4, 6, 0.55), 0.50, 0.0, light)


def acid():
    """Bubbling acid."""
    liquid = noise(171, 4, 5)
    color = ramp(liquid, (0, "#2f4a02"), (0.5, "#6f9e06"), (1, "#b9dc1c"))
    height = np.full((N, N), 0.55)
    glow = ramp(liquid, (0, "#0c1400"), (1, "#3d5a04"))
    rng = np.random.default_rng(172)
    placed = []
    while len(placed) < 75:
        r = rng.choice([0.012, 0.02, 0.032, 0.05, 0.07], p=[0.4, 0.28, 0.17, 0.1, 0.05])
        x, y = rng.random(2)
        if np.hypot(x - 0.5, y - 0.55) < 0.17 + r or any(np.hypot(x - a, y - b) < r + c for a, b, c in placed):
            continue
        placed.append((x, y, r))
        d = np.hypot(X - x, Y - y) / r
        body = smooth(1.0, 0.92, d)
        rim = np.exp(-((d - 0.90) / 0.14) ** 2) * body
        shine = np.exp(-(((X - x) / r + 0.35) ** 2 + ((Y - y) / r + 0.40) ** 2) / 0.05)
        color = mix(color, rgb("#8fc40c"), body * 0.45)
        color = mix(color, rgb("#f0ff8a"), np.clip(rim * 0.75 + shine * 0.9, 0, 1))
        glow = np.maximum(glow, rgb("#c8f020") * (rim * 0.55 + shine * 0.5)[..., None])
        height = np.maximum(height, 0.55 + 0.45 * np.sqrt(np.clip(1 - d ** 2, 0, 1)))
    calm = 0.45 + 0.55 * smooth(0.10, 0.28, RADIUS)
    write("acid", color * calm[..., None], height, 0.34, 0.0, glow * calm[..., None])


def poison():
    """Venom curling through dark water."""
    fold = noise(181, 2, 4) * 3.2 + noise(182, 4, 4) * 1.4
    wisp = np.abs(np.sin(fold * np.pi * 1.5 + 2.2 * X))
    thread = np.exp(-(wisp / 0.16) ** 2)
    body = smooth(0.0, 0.9, 1 - wisp) * (0.6 + 0.4 * noise(183, 6))
    calm = 0.40 + 0.60 * smooth(0.10, 0.32, RADIUS)
    base = ramp(noise(184, 3, 5), (0, "#160a24"), (0.5, "#2c1245"), (1, "#4a1d63"))
    green = ramp(body, (0, "#0a2a12"), (0.5, "#1f7a2c"), (1, "#5fd43c"))
    color = mix(base, green, body * calm)
    glow = ramp(np.clip(thread * 0.30 + body * 0.42, 0, 1) * calm, (0, "#000000"), (0.4, "#14611c"), (1, "#8cff4a"))
    write("poison", np.maximum(color, glow), 0.80 + 0.20 * body, 0.38, 0.0, glow)


def necrotic():
    """Ashen flesh threaded with black veins."""
    border, cell = voronoi(191, 16, warp=0.24)
    fine, _ = voronoi(192, 70, warp=0.14)
    calm = 0.30 + 0.70 * smooth(0.10, 0.32, RADIUS)
    vein = np.clip(np.exp(-(border / 0.013) ** 2) + 0.65 * np.exp(-(fine / 0.0055) ** 2), 0, 1) * calm
    bruise = np.exp(-border / 0.05) * 0.8 * calm
    flesh = ramp(noise(193, 6, 6, 0.6), (0, "#2b2a30"), (0.5, "#4b4a50"), (1, "#75727a"))
    flesh = flesh * (0.55 + 0.45 * smooth(0.10, 0.34, RADIUS))[..., None]
    color = mix(mix(flesh, rgb("#33143f"), bruise), rgb("#070409"), vein)
    soul = np.clip(np.exp(-((border - 0.020) / 0.008) ** 2) * smooth(0.55, 0.80, noise(194, 4)), 0, 1) * calm
    glow = soul[..., None] * rgb("#7df0c8") * 0.8
    write("necrotic", np.maximum(color, glow), 0.78 + 0.22 * vein, 0.70 - 0.25 * vein, 0.0, glow)


def psychic():
    """Rippling thought waves."""
    field = noise(201, 2, 3, 0.4) * 7 + 5 * np.hypot(X - 0.5, Y - 0.55)
    line = np.exp(-(np.abs((field * 1.5) % 1 - 0.5) / 0.085) ** 2)
    calm = 0.25 + 0.75 * smooth(0.12, 0.32, RADIUS)
    hue = noise(202, 2, 3)
    base = ramp(hue, (0, "#2a0838"), (0.5, "#5c0f5e"), (1, "#8a1a68"))
    light = ramp(hue, (0, "#7d5bff"), (0.5, "#ff4fd0"), (1, "#ff8fb8"))
    soft = np.clip(blur(line, 5), 0, 1)
    glow = light * (np.clip(line * 0.85 + soft * 0.25, 0, 1) * calm)[..., None]
    write("psychic", np.maximum(base, glow), 0.82 + 0.18 * line, 0.36, 0.0, glow)


def radiant():
    """Sunburst in gold."""
    angle = np.arctan2(Y - 0.55, X - 0.5)
    rays = 0.5 + 0.5 * np.cos(angle * 16)
    thin = 0.5 + 0.5 * np.cos(angle * 32 + np.pi)
    ray = np.clip(smooth(0.45, 0.95, rays) + 0.45 * smooth(0.80, 1.0, thin), 0, 1)
    ring = np.exp(-((RADIUS - 0.205) / 0.006) ** 2) + 0.7 * np.exp(-((RADIUS - 0.225) / 0.003) ** 2)
    power = np.clip(ray * smooth(0.215, 0.26, RADIUS) * (1.15 - 0.9 * RADIUS) + ring, 0, 1)
    gold = ramp(0.6 * noise(211, 5) + 0.4 * smooth(0, 0.6, RADIUS), (0, "#7a4204"), (0.5, "#b86e0a"), (1, "#e39a1c"))
    light = ramp(power, (0, "#000000"), (0.4, "#b8740c"), (0.8, "#ffcf55"), (1, "#fff4c0"))
    write("radiant", np.maximum(gold, light), 0.80 + 0.20 * power, 0.42 - 0.1 * power, 0.35, light * 0.8)


def thunder():
    """Shock waves through heavy air."""
    d = RADIUS + 0.045 * (noise(221, 6) - 0.5)
    # rings burst outward from the number, sharp in front and trailing off behind
    phase = ((d - 0.20) * 10.5) % 1
    wave = np.exp(-phase / 0.30) * smooth(0, 0.07, phase) * smooth(0.19, 0.21, d)
    wave = norm(blur(wave, 1)) * (0.60 + 0.40 * noise(223, 7))
    air = ramp(noise(222, 5, 6, 0.6), (0, "#101a24"), (0.5, "#22384a"), (1, "#41627a"))
    light = ramp(wave, (0, "#000000"), (0.45, "#1d5c74"), (0.8, "#6cc4d8"), (1, "#e0f8ff"))
    write("thunder", np.maximum(air, light), 0.60 + 0.40 * wave, 0.50 - 0.1 * wave, 0.2, light * 0.75)


def force():
    """A shield of hexagonal energy cells."""
    size = 0.085
    # the borders between evenly packed points are hexagons
    best, second, cell = np.full((N, N), 9.0), np.full((N, N), 9.0), np.zeros((N, N))
    rng = np.random.default_rng(231)
    for r in range(-6, 7):
        for c in range(-6, 7):
            cx = 0.5 + (c + 0.5 * (r % 2)) * size * np.sqrt(3)
            d = np.hypot(X - cx, Y - 0.55 - r * size * 1.5)
            value = rng.random()
            nearer = d < best
            second = np.where(nearer, best, np.minimum(second, d))
            cell = np.where(nearer, value, cell)
            best = np.where(nearer, d, best)
    border = (second - best) / 2
    line = np.exp(-(border / 0.0045) ** 2)
    calm = 0.30 + 0.70 * smooth(0.12, 0.30, RADIUS)
    lit = smooth(0.62, 1.0, cell) * 0.55 * (0.4 + 0.6 * np.exp(-border / 0.02))
    power = np.clip(line * 0.85 + np.exp(-border / 0.014) * 0.28 + lit, 0, 1) * calm
    base = ramp(0.6 * cell + 0.4 * noise(232, 3), (0, "#12092e"), (0.5, "#24115a"), (1, "#3a1c86"))
    light = ramp(power, (0, "#000000"), (0.4, "#4a22c8"), (0.8, "#8f6bff"), (1, "#d6ccff"))
    write("force", np.maximum(base, light), 0.75 + 0.25 * smooth(0, 0.02, border), 0.36, 0.0, light)


def air():
    """Wind spiralling through a bright sky."""
    angle = np.arctan2(Y - 0.55, X - 0.5)
    twist = angle / (2 * np.pi) * 3 + np.log(RADIUS + 0.06) * 2.6 + 0.35 * (noise(241, 4) - 0.5)
    # sampling noise along the spiral turns it into long streaks
    lane = (twist % 1) * (N - 1)
    strip = noise(242, 16, 3)[N // 2]
    strip = strip * smooth(0, 60, np.arange(N)) * smooth(N, N - 60, np.arange(N))
    streak = np.interp(lane, np.arange(N), strip)
    streak = smooth(0.35, 0.85, blur(streak, 1.2)) * (0.55 + 0.45 * noise(243, 5))
    calm = 0.15 + 0.85 * smooth(0.14, 0.32, RADIUS)
    cloud = smooth(0.50, 0.85, noise(244, 3, 6, 0.55)) * 0.55
    sky = ramp(0.6 * noise(245, 2, 3) + 0.4 * Y, (0, "#5aa6d8"), (0.5, "#86c4e6"), (1, "#b4def0"))
    white = np.clip(streak * 0.9 + cloud, 0, 1) * calm
    write("air", mix(sky, rgb("#f6fcff"), white), 0.85 + 0.15 * white, 0.40 + 0.15 * white, 0.0)


def earth():
    """Layered rock and soil, with moss in the hollows."""
    layer = (Y + 0.14 * (noise(251, 3, 4) - 0.5) + 0.02 * (noise(252, 14) - 0.5)) * 8
    band, part = np.floor(layer).astype(int), layer % 1
    tone = np.random.default_rng(254).permutation(np.linspace(0.15, 0.90, 12))[band % 12]
    grain = noise(255, 24, 4, 0.7)
    color = ramp(np.clip(tone + 0.35 * (grain - 0.5), 0, 1), (0, "#3a2417"), (0.4, "#6b4527"), (0.7, "#96693c"), (1, "#c19a62"))
    seam = np.exp(-(np.minimum(part, 1 - part) / 0.07) ** 2)
    height = 0.70 + 0.22 * grain - 0.35 * seam
    border, cell = voronoi(256, 70, warp=0.03)
    stone = smooth(0.008, 0.016, border) * (cell > 0.80)
    color = mix(color, ramp(0.5 * cell + 0.5 * grain, (0, "#5d564e"), (1, "#b3a898")), stone)
    height = np.maximum(height, stone * (0.80 + 0.20 * smooth(0.008, 0.035, border)))
    color = color * (1 - 0.45 * seam * (1 - stone))[..., None]
    moss = smooth(0.58, 0.70, noise(257, 4, 6, 0.6) + 0.10 * seam) * smooth(0.12, 0.28, RADIUS)
    color = mix(color, ramp(noise(258, 30, 3), (0, "#26400f"), (1, "#7fa336")), moss)
    color = color * (0.62 + 0.38 * smooth(0.08, 0.32, RADIUS))[..., None]
    write("earth", color, np.clip(height + 0.12 * moss * grain, 0, 1), 0.88, 0.0)


def ice():
    """Glacier crystals crowding in from the edges."""
    rng = np.random.default_rng(261)
    depth = ramp(0.5 * noise(262, 3) + 0.8 * RADIUS, (0, "#04303f"), (0.5, "#0b5a70"), (1, "#1c8ba0"))
    color, height = depth, np.full((N, N), 0.45)
    rough = np.full((N, N), 0.34)
    # drawn from the back row to the front, each crystal a six sided spike lit from one side
    for reach, count, light in ((0.20, 17, 0.50), (0.27, 15, 0.72), (0.35, 13, 0.95)):
        for i in range(count):
            a = 2 * np.pi * (i + rng.uniform(-0.25, 0.25)) / count
            lean = a + rng.uniform(-0.28, 0.28)
            tip = reach + rng.uniform(-0.01, 0.07)
            tx, ty = 0.5 + tip * np.cos(a), 0.55 + tip * np.sin(a)
            along = (X - tx) * np.cos(lean) + (Y - ty) * np.sin(lean)
            across = -(X - tx) * np.sin(lean) + (Y - ty) * np.cos(lean)
            wide = np.minimum(np.clip(along, 0, 1) * 0.62, rng.uniform(0.038, 0.060))
            inside = smooth(0.0, 0.004, wide - np.abs(across)) * (along > 0)
            side = across / (wide + 1e-6)
            face = np.select([side < -0.35, side < 0.40], [0.95, 0.62], 0.30) + rng.uniform(-0.08, 0.08)
            face = face * light + 0.10 * noise(263, 7)
            edge = np.exp(-((np.abs(across) - wide) / 0.0035) ** 2) + 0.7 * np.exp(-((side + 0.35) / 0.05) ** 2)
            body = ramp(face, (0, "#0f6c88"), (0.4, "#3db0c9"), (0.75, "#9fe3ee"), (1, "#eefdff"))
            body = mix(body, rgb("#f4feff"), np.clip(edge, 0, 1) * 0.65)
            color = mix(color, body, inside)
            height = height * (1 - inside) + inside * (0.55 + 0.45 * light * (1 - 0.5 * np.clip(np.abs(side), 0, 1)))
    write("ice", color, height, rough, 0.0)


def water():
    """Rolling waves with foaming crests."""
    color, height = np.ones((N, N, 3)) * rgb("#0a6fa8"), np.full((N, N), 0.5)
    foam = np.zeros((N, N))
    ripple = noise(271, 7, 3) - 0.5
    bubbles = noise(272, 34, 3, 0.7)
    calm = 0.25 + 0.75 * smooth(0.14, 0.28, RADIUS)
    rows = 8
    for k in range(-1, rows + 1):  # far to near, each wave in front of the last
        phase = X * 3 + 0.5 * (k % 2) + 0.13 * k + 0.10 * ripple
        crest = (k + 0.35) / rows - 0.075 * (1 - np.abs(np.sin(np.pi * phase))) ** 1.3 + 0.012 * ripple
        below = (Y - crest) * rows
        inside = smooth(0, 0.03, below)
        body = ramp(np.clip(below / 1.5 + 0.25 * ripple, 0, 1), (0, "#35b6d6"), (0.35, "#0f7fb4"), (1, "#05386e"))
        line = np.exp(-((below - 0.07) / 0.065) ** 2)
        spray = smooth(0.50, 0.66, bubbles) * np.exp(-np.clip(below - 0.10, 0, 9) / 0.16) * 0.8
        white = np.clip(line + spray, 0, 1) * calm
        color = mix(color, mix(body, rgb("#f0fcff"), white), inside)
        foam = foam * (1 - inside) + white * inside
        height = height * (1 - inside) + inside * np.clip(0.95 - 0.35 * below, 0.5, 1)
    dim = 0.50 + 0.50 * smooth(0.10, 0.30, RADIUS)
    write("water", color * dim[..., None], height, 0.32 + 0.28 * foam, 0.0)


TEXTURES = {
    "molten": molten,
    "kintsugi-ivory": lambda: kintsugi("kintsugi-ivory", "#e6dccb", "#cdbfa9", 211),
    "kintsugi-onyx": lambda: kintsugi("kintsugi-onyx", "#0c0d12", "#1c1e28", 227),
    "dragonhide": dragonhide,
    "dragonplate": dragonplate,
    "dragongem": dragongem,
    "astral": astral,
    "damascus": damascus,
    "malachite": malachite,
    "frost": frost,
    "eldritch": eldritch,
    "opal": opal,
    "verdigris": verdigris,
    "acid": acid,
    "cold": cold,
    "fire": fire,
    "force": force,
    "lightning": lightning,
    "necrotic": necrotic,
    "poison": poison,
    "psychic": psychic,
    "radiant": radiant,
    "thunder": thunder,
    "air": air,
    "earth": earth,
    "ice": ice,
    "water": water,
}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for key in sys.argv[1:] or TEXTURES:
        TEXTURES[key]()
        print(key)

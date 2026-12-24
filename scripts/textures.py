"""
Procedurele, naadloos herhalende texturen op ware schaal (overgenomen uit het Ommerschans-project,
aangevuld met bosgrond voor Sterkamp).

Elke textuur dekt een vast aantal meters (TEGEL_M) zodat UV = wereldmeters / tegelmaat.
Uitvoer: data/texturen/<naam>.jpg (kleur) en <naam>_n.jpg (normal map, OpenGL/glTF-conventie).

Gebruik: .venv/bin/python scripts/textures.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "texturen"

# tegelmaat (breedte, hoogte) in meters per textuur
TEGEL_M = {
    "baksteen": (0.88, 1.00),    # kruisverband: 4 strekken / 8 koppen breed, 16 lagen van 62,5 mm
    "pannen": (0.84, 0.90),      # 4 Hollandse pannen (dekbreedte 0,21) x 3 rijen (latafstand 0,30)
    "pleister": (2.00, 2.00),
    "hout": (0.60, 2.00),        # 5 verticale planken van 0,12 m
    "balkhout": (0.50, 2.00),    # nerf zonder planknaden: balken, palen, rondhout (review punt 11)
    "teer": (1.00, 1.00),
    "gras": (2.00, 2.00),
    "beton": (2.00, 2.00),
    "grind": (1.00, 1.00),
    "keien": (1.00, 1.00),
    "bosgrond": (2.00, 2.00),   # dennennaalden, bruin blad en wat mos
}

RNG = np.random.default_rng(1933)


def periodic_noise(h, w, scale_px, rng=RNG):
    """Naadloze ruis via gefilterde witte ruis in het frequentiedomein; waarden ~N(0,1)."""
    n = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2)
    filt = np.exp(-(f * scale_px) ** 2 * 4.0)
    out = np.real(np.fft.ifft2(np.fft.fft2(n) * filt))
    return (out - out.mean()) / (out.std() + 1e-9)


def save_rgb(arr, name, quality=88):
    OUT.mkdir(parents=True, exist_ok=True)
    img = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8), "RGB")
    img.save(OUT / f"{name}.jpg", quality=quality, optimize=True)


def normal_from_height(hgt, strength):
    """Normal map (glTF: +Y omhoog in de textuur = +V) uit een periodiek hoogteveld."""
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) / 2
    dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) / 2
    # beeldrij neemt toe naar beneden, V naar boven -> teken van dy omdraaien
    nx, ny, nz = -dx * strength, dy * strength, np.ones_like(hgt)
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.stack([nx / L, ny / L, nz / L], -1) * 0.5 + 0.5


# --------------------------------------------------------------------------------------
def baksteen(px_w=896, px_h=1024):
    """Kruisverband: lagen wisselen strek/kop; strekkenlagen verspringen om de andere laag."""
    W, H = TEGEL_M["baksteen"]
    ppm_x, ppm_y = px_w / W, px_h / H
    course = 0.0625
    joint = 0.010
    col = np.zeros((px_h, px_w, 3))
    hgt = np.zeros((px_h, px_w))
    ys, xs = np.mgrid[0:px_h, 0:px_w]
    ym, xm = (px_h - 1 - ys) / ppm_y, xs / ppm_x          # meters, y omhoog
    lay = (ym // course).astype(int)
    yin = ym - lay * course
    mortar = np.array([0.72, 0.70, 0.66])
    base = np.array([0.56, 0.27, 0.19])
    noise_f = periodic_noise(px_h, px_w, 3)
    noise_c = periodic_noise(px_h, px_w, 40)
    for L in range(16):
        m = lay == L
        if L % 2 == 1:
            unit, off = 0.11, 0.0                       # koppenlaag
        else:
            unit, off = 0.22, 0.11 * ((L // 2) % 2)     # strekkenlaag, om en om verspringend
        xx = (xm[m] + off) % W
        bi = (xx // unit).astype(int)
        xin = xx - bi * unit
        is_mortar = (xin < joint) | (yin[m] < joint)
        # kleur per steen
        nb = int(np.ceil(W / unit)) + 1
        rnd = RNG.normal(0, 1, (nb, 3))
        bright = 1 + 0.10 * rnd[bi % nb, 0]
        hue = np.stack([1 + 0.05 * rnd[bi % nb, 1], 1 + 0.06 * rnd[bi % nb, 2], np.ones(len(bi))], -1)
        c = base[None, :] * bright[:, None] * hue
        c = np.where(is_mortar[:, None], mortar[None, :], c)
        col[m] = c
        # hoogte: steen 1, voeg terug liggend, afgeronde randen
        edge = np.minimum.reduce([xin, unit - xin, yin[m], course - yin[m]])
        hgt[m] = np.where(is_mortar, 0.0, np.clip((edge - joint) / 0.006, 0, 1))
    col *= (1 + 0.06 * noise_f[..., None] + 0.05 * noise_c[..., None])
    save_rgb(np.clip(col, 0, 1), "baksteen")
    save_rgb(normal_from_height(hgt + 0.05 * noise_f, 2.5), "baksteen_n", quality=92)


def pannen(px_w=896, px_h=960):
    """Hollandse (S-)pannen: kolommen in lijn, elke rij overlapt de rij eronder."""
    W, H = TEGEL_M["pannen"]
    ppm_x, ppm_y = px_w / W, px_h / H
    ys, xs = np.mgrid[0:px_h, 0:px_w]
    ym, xm = (px_h - 1 - ys) / ppm_y, xs / ppm_x
    pw, ph = 0.21, 0.30
    ci = (xm // pw).astype(int)
    ri = (ym // ph).astype(int)
    xin = (xm - ci * pw) / pw              # 0..1 over de pan
    yin = (ym - ri * ph) / ph              # 0 = onderkant (zichtbare neus), 1 = boven
    # S-profiel: holle kant (links) en bolle kant (rechts)
    prof = np.where(xin < 0.62, -np.sin(np.pi * xin / 0.62) * 0.6, np.sin(np.pi * (xin - 0.62) / 0.38) * 1.0)
    # de pan loopt omhoog naar de rij erboven; onderrand ligt hoger dan de rij eronder
    hgt = prof * 0.5 + 0.9 * (1 - yin) + 0.4
    ntile = (int(W / pw) + 1, int(H / ph) + 1)
    rnd = RNG.normal(0, 1, (ntile[0] * 3, ntile[1] * 3))
    var = rnd[ci % rnd.shape[0], ri % rnd.shape[1]]
    base = np.array([0.54, 0.27, 0.18])
    shade = 0.90 + 0.28 * prof                                   # holte donker, rol licht
    under = 1 - 0.45 * np.clip((yin - 0.80) / 0.20, 0, 1) ** 1.5  # schaduw onder de neus van de rij erboven
    nose = 1 + 0.12 * (yin < 0.03)                               # lichte neusrand
    col = base[None, None, :] * (1 + 0.08 * var[..., None]) * (shade * under * nose)[..., None]
    nz = periodic_noise(px_h, px_w, 4)
    dirt = np.clip(periodic_noise(px_h, px_w, 18), 0, 2)
    col *= (1 + 0.05 * nz[..., None])
    col = col * (1 - 0.08 * dirt[..., None]) + np.array([0.18, 0.20, 0.10]) * 0.04 * dirt[..., None]
    save_rgb(np.clip(col, 0, 1), "pannen")
    save_rgb(normal_from_height(hgt * 6.0 + 0.4 * nz * 0.05, 1.6), "pannen_n", quality=92)


def pleister(px=1024):
    a = periodic_noise(px, px, 2)
    b = periodic_noise(px, px, 25)
    c = periodic_noise(px, px, 150)
    base = np.array([0.93, 0.92, 0.88])
    col = base[None, None, :] * (1 + 0.015 * a[..., None] + 0.012 * b[..., None] + 0.015 * c[..., None])
    save_rgb(np.clip(col, 0, 1), "pleister")


def hout(px_w=512, px_h=1024):
    """Neutrale, lichte planken (kleur via baseColorFactor), verticale nerf."""
    W, H = TEGEL_M["hout"]
    ys, xs = np.mgrid[0:px_h, 0:px_w]
    xm = xs / (px_w / W)
    pi = (xm // 0.12).astype(int)
    xin = xm - pi * 0.12
    groove = (xin < 0.006) | (xin > 0.114)
    grain = np.sin((xs * 0.9 + periodic_noise(px_h, px_w, 30) * 8.0) * 0.35) * 0.5 + periodic_noise(px_h, px_w, 2) * 0.5
    rnd = RNG.normal(0, 1, 32)
    v = 0.85 + 0.06 * rnd[pi % 32] + 0.05 * grain
    v = np.where(groove, 0.45, v)
    col = np.stack([v, v * 0.97, v * 0.93], -1)
    save_rgb(np.clip(col, 0, 1), "hout")
    hgt = np.where(groove, 0.0, 1.0) + 0.05 * grain
    save_rgb(normal_from_height(hgt, 1.2), "hout_n", quality=92)


def balkhout(px_w=512, px_h=1024):
    """Geschaafd balkhout: alleen nerf in de lengterichting (v), geen plankvoegen; kleur via tint."""
    ys, xs = np.mgrid[0:px_h, 0:px_w]
    warp = periodic_noise(px_h, px_w, 60) * 10.0 + periodic_noise(px_h, px_w, 12) * 2.0
    jaar = np.sin((xs + warp) * (2 * np.pi / 23.0))                 # jaarringen als lange strepen
    fijn = periodic_noise(px_h, px_w, 1.5)
    vlek = periodic_noise(px_h, px_w, 80)
    v = 0.86 + 0.035 * jaar + 0.02 * fijn + 0.03 * vlek
    col = np.stack([v, v * 0.97, v * 0.93], -1)
    save_rgb(np.clip(col, 0, 1), "balkhout")
    # geen normal map (zie build_model: TANGENT-data op veel hoekpunten is te duur)


def teer(px=512):
    a = periodic_noise(px, px, 3)
    b = periodic_noise(px, px, 40)
    v = 0.16 * (1 + 0.06 * a + 0.05 * b)
    save_rgb(np.clip(np.stack([v, v, v * 0.98], -1), 0, 1), "teer")


def gras(px=1024):
    """Gras: vlekken (lichter/geler en donkerder) + fijne sprietjesstructuur, naadloos."""
    groot = periodic_noise(px, px, 120)
    mid = periodic_noise(px, px, 25)
    fijn = periodic_noise(px, px, 1.2)
    # korte sprietjes: anisotrope ruis (verticaal uitgerekt) via gefilterde ruis in frequentiedomein
    n = RNG.standard_normal((px, px))
    fy = np.fft.fftfreq(px)[:, None]
    fx = np.fft.fftfreq(px)[None, :]
    filt = np.exp(-((fx * 2.2) ** 2 + (fy * 7.0) ** 2) * 4.0 * 3.0 ** 2)
    spriet = np.real(np.fft.ifft2(np.fft.fft2(n) * filt))
    spriet = (spriet - spriet.mean()) / (spriet.std() + 1e-9)
    groen = np.array([0.30, 0.43, 0.17])
    geel = np.array([0.52, 0.52, 0.24])
    donker = np.array([0.17, 0.27, 0.10])
    t_geel = np.clip(0.5 + 0.35 * groot + 0.15 * mid, 0, 1)[..., None] * 0.45
    col = groen * (1 - t_geel) + geel * t_geel
    t_d = np.clip(-0.6 * mid - 0.4 * spriet, 0, 1)[..., None] * 0.5
    col = col * (1 - t_d) + donker * t_d
    col *= (1 + 0.10 * spriet[..., None] + 0.06 * fijn[..., None])
    save_rgb(np.clip(col, 0, 1), "gras")
    save_rgb(normal_from_height((spriet * 0.6 + fijn * 0.3)[::2, ::2], 1.2), "gras_n", quality=85)  # halve resolutie


def beton(px=1024):
    """Gestort beton: lichtgrijs, wolkerig, met fijne poriën en grind in het oppervlak."""
    a = periodic_noise(px, px, 60)
    b = periodic_noise(px, px, 8)
    c = periodic_noise(px, px, 1.0)
    porie = (periodic_noise(px, px, 0.8) < -2.3).astype(float)
    grind = np.clip(periodic_noise(px, px, 2.5) - 1.6, 0, 1)
    v = 0.60 * (1 + 0.05 * a + 0.04 * b + 0.04 * c) - 0.18 * porie + 0.06 * grind
    col = np.stack([v, v * 0.99, v * 0.96], -1)
    save_rgb(np.clip(col, 0, 1), "beton")
    save_rgb(normal_from_height((c * 0.3 + b * 0.3 - porie * 1.5)[::2, ::2], 0.8), "beton_n", quality=85)


def grind(px=1024, n=9000):
    """Grind: losse steentjes (5-15 mm) in grijs/beige/okertinten, naadloos (getekend met wrap-around)."""
    from PIL import ImageDraw
    rng = np.random.default_rng(42)
    base = periodic_noise(px, px, 6)
    v0 = 0.50 * (1 + 0.08 * base)
    col = Image.fromarray((np.clip(np.stack([v0, v0 * 0.96, v0 * 0.88], -1), 0, 1) * 255).astype(np.uint8))
    hgt = Image.new("L", (px, px), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    tinten = np.array([[0.72, 0.70, 0.66], [0.66, 0.60, 0.50], [0.58, 0.56, 0.54], [0.78, 0.74, 0.64],
                       [0.52, 0.48, 0.42], [0.70, 0.62, 0.48]])
    for _ in range(n):
        x, y = rng.uniform(0, px, 2)
        rx, ry = rng.uniform(3.0, 8.0), rng.uniform(2.5, 6.5)
        t = tinten[rng.integers(len(tinten))] * rng.uniform(0.85, 1.12)
        c = tuple(int(np.clip(v, 0, 1) * 255) for v in t)
        h = int(rng.uniform(120, 255))
        for ox in (-px, 0, px):
            for oy in (-px, 0, px):
                if -10 < x + ox < px + 10 and -10 < y + oy < px + 10:
                    box_ = [x + ox - rx, y + oy - ry, x + ox + rx, y + oy + ry]
                    dc.ellipse(box_, fill=c)
                    dh.ellipse(box_, fill=h)
    arr = np.asarray(col).astype(float) / 255
    hg = np.asarray(hgt).astype(float) / 255
    # schaduw tussen de steentjes
    arr *= (0.75 + 0.25 * hg)[..., None]
    save_rgb(np.clip(arr, 0, 1), "grind")
    save_rgb(normal_from_height(hg[::2, ::2], 3.0), "grind_n", quality=85)


def keien(px=1024):
    """Kinderkopjes (keien): bolle veldkeien ~0,13-0,18 m in rijen, met zandvoegen; naadloos."""
    from PIL import ImageDraw
    rng = np.random.default_rng(7)
    zand = periodic_noise(px, px, 5)
    v = 0.42 * (1 + 0.08 * zand)
    col = Image.fromarray((np.clip(np.stack([v, v * 0.93, v * 0.80], -1), 0, 1) * 255).astype(np.uint8))
    hgt = Image.new("L", (px, px), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    rijen, per_rij = 8, 7                       # ~0,125 m rijhoogte, ~0,143 m per kei
    ch, cw = px / rijen, px / per_rij
    tinten = np.array([[0.55, 0.54, 0.52], [0.50, 0.46, 0.42], [0.60, 0.57, 0.52], [0.47, 0.47, 0.48],
                       [0.58, 0.51, 0.45], [0.52, 0.51, 0.47], [0.44, 0.42, 0.40]])
    for r in range(rijen):
        for k in range(per_rij):
            cx = (k + 0.5 + rng.uniform(0.2, 0.8) * (r % 2)) * cw + rng.uniform(-0.15, 0.15) * cw
            cy = (r + 0.5) * ch + rng.uniform(-0.12, 0.12) * ch
            rx, ry = cw * rng.uniform(0.46, 0.56), ch * rng.uniform(0.46, 0.56)
            t = tinten[rng.integers(len(tinten))] * rng.uniform(0.85, 1.12)
            for ox in (-px, 0, px):
                for oy in (-px, 0, px):
                    x, y = cx + ox, cy + oy
                    if -cw < x < px + cw and -ch < y < px + ch:
                        for f in np.linspace(1.0, 0.2, 8):         # bol: lichter naar het midden
                            c = tuple(int(np.clip(vv * (0.80 + 0.30 * (1 - f)), 0, 1) * 255) for vv in t)
                            dc.ellipse([x - rx * f, y - ry * f, x + rx * f, y + ry * f], fill=c)
                            dh.ellipse([x - rx * f, y - ry * f, x + rx * f, y + ry * f], fill=int(255 * (1.1 - f)))
    arr = np.asarray(col).astype(float) / 255
    arr *= (1 + 0.05 * periodic_noise(px, px, 2))[..., None]
    save_rgb(np.clip(arr, 0, 1), "keien")
    save_rgb(normal_from_height((np.asarray(hgt).astype(float) / 255)[::2, ::2], 6.0), "keien_n", quality=85)


def bosgrond(px=1024):
    """Bosgrond onder dennen: roodbruine naalden, donkere plekken, wat mos (p5), naadloos."""
    groot = periodic_noise(px, px, 140)
    mid = periodic_noise(px, px, 30)
    n = RNG.standard_normal((px, px))
    fy = np.fft.fftfreq(px)[:, None]
    fx = np.fft.fftfreq(px)[None, :]
    naald = np.zeros((px, px))
    for hoek in (0.0, 0.8, 1.6, 2.4):          # korte naalden in vier richtingen
        c, s_ = np.cos(hoek), np.sin(hoek)
        u, v = fx * c + fy * s_, -fx * s_ + fy * c
        filt = np.exp(-((u * 1.5) ** 2 + (v * 9.0) ** 2) * 4.0 * 3.0 ** 2)
        naald += np.real(np.fft.ifft2(np.fft.fft2(RNG.standard_normal((px, px))) * filt))
    naald = (naald - naald.mean()) / (naald.std() + 1e-9)
    bruin = np.array([0.42, 0.28, 0.17])
    licht = np.array([0.58, 0.42, 0.26])
    donker = np.array([0.20, 0.14, 0.09])
    mos = np.array([0.30, 0.36, 0.16])
    t_l = np.clip(0.5 + 0.4 * naald, 0, 1)[..., None] * 0.6
    col = bruin * (1 - t_l) + licht * t_l
    t_d = np.clip(-0.7 * mid - 0.3 * naald, 0, 1)[..., None] * 0.6
    col = col * (1 - t_d) + donker * t_d
    t_m = np.clip(groot - 0.9, 0, 1)[..., None] * 0.8
    col = col * (1 - t_m) + mos * t_m
    save_rgb(np.clip(col, 0, 1), "bosgrond")
    save_rgb(normal_from_height((naald * 0.7 + mid * 0.2)[::2, ::2], 1.5), "bosgrond_n", quality=85)


if __name__ == "__main__":
    baksteen()
    pannen()
    pleister()
    hout()
    balkhout()
    teer()
    gras()
    beton()
    grind()
    keien()
    bosgrond()
    for f in sorted(OUT.glob("*.jpg")):
        print(f"{f.name:16s} {Image.open(f).size} {f.stat().st_size // 1024} kB")

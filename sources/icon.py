"""Dessine l'icône de l'appli dans le style du jeu (plateau de vallée isométrique low-poly,
nuage plat et goutte) en SVG, puis la rend en PNG avec Chromium.
Usage : python3 sources/icon.py   (écrit docs/icon.svg et docs/icon-*.png ; puis make icons pour Android)"""
import math, pathlib, random, subprocess, tempfile

here = pathlib.Path(__file__).parent
out = here.parent / "docs"

# la vallée, vue de dessus : u vers la droite-bas, v vers la gauche-bas
# s terre, g herbe, f champ, r rivière, t forêt, h maison, p prairie
MAP = ["sstrgp",
       "sttrgf",
       "tgrrff",
       "gprhhf",
       "ffrhgg",
       "ffrgpg"]
N = len(MAP)
CX, TOP, HW, HH, DEPTH = 256, 206, 198, 113, 44
COL = {"s": (201, 138, 85), "g": (140, 214, 92), "p": (164, 226, 104), "f": (240, 198, 74),
       "r": (80, 196, 240), "t": (96, 176, 80), "h": (214, 218, 226)}
ROOFS = [(255, 112, 150), (74, 160, 240), (255, 160, 60), (255, 112, 150)]

def P(u, v, z=0.0):
    return (CX + (u - v) * HW / N, TOP + (u + v) * HH / N - z)

def poly(pts, col, extra=""):
    s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    c = col if isinstance(col, str) else "rgb(%d,%d,%d)" % tuple(max(0, min(255, round(k))) for k in col)
    return f'<polygon points="{s}" fill="{c}" stroke="{c}" stroke-width="1" stroke-linejoin="round"{extra}/>'

def shade(c, k):
    return tuple(x * k for x in c)

def tiles(rnd):
    o = []
    for v in range(N):
        for u in range(N):
            c = COL[MAP[v][u]]
            a, b, cc, d = P(u, v), P(u + 1, v), P(u + 1, v + 1), P(u, v + 1)
            j = 0.94 + rnd.random() * 0.1
            # deux facettes par tuile, comme les triangles du terrain du jeu
            o.append(poly([a, b, d], shade(c, j * 1.03)))
            o.append(poly([b, cc, d], shade(c, j * 0.96)))
            if MAP[v][u] == "f":  # sillons des champs
                for k in (0.3, 0.55, 0.8):
                    p, q = P(u + k, v + 0.12), P(u + k, v + 0.88)
                    o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="rgb(214,168,52)" stroke-width="2.4" stroke-linecap="round"/>')
            if MAP[v][u] == "r":  # reflets
                p, q = P(u + 0.3, v + 0.45), P(u + 0.62, v + 0.45)
                o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="rgba(255,255,255,.75)" stroke-width="3" stroke-linecap="round"/>')
    return o

def sides():
    o = []
    L, B, R = P(0, N), P(N, N), P(N, 0)
    down = lambda p: (p[0], p[1] + DEPTH)
    o.append(poly([L, B, down(B), down(L)], (150, 96, 58)))
    o.append(poly([B, R, down(R), down(B)], (112, 70, 42)))
    # couches de terre
    for k, col in ((0.45, (132, 84, 50)), (0.75, (118, 74, 44))):
        y = DEPTH * k
        o.append(f'<polyline points="{L[0]:.1f},{L[1]+y:.1f} {B[0]:.1f},{B[1]+y:.1f}" stroke="rgb{col}" stroke-width="3" fill="none"/>')
    # la rivière se jette par le bord avant gauche : petite cascade
    u = MAP[N - 1].index("r")
    a, b = P(u, N), P(u + 1, N)
    o.append(poly([a, b, down(b), down(a)], (70, 170, 225)))
    for k in (0.3, 0.6):
        p, q = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), None
        o.append(f'<line x1="{p[0]:.1f}" y1="{p[1]+6:.1f}" x2="{p[0]:.1f}" y2="{p[1]+DEPTH-8:.1f}" stroke="rgba(255,255,255,.7)" stroke-width="3" stroke-linecap="round"/>')
    return o

def tree(u, v, s=1.0):
    x, y = P(u, v)
    o = [f'<ellipse cx="{x+3:.1f}" cy="{y+2:.1f}" rx="{11*s:.1f}" ry="{5*s:.1f}" fill="rgba(29,35,64,.18)"/>',
         poly([(x - 2.5 * s, y), (x + 2.5 * s, y), (x + 2.5 * s, y - 9 * s), (x - 2.5 * s, y - 9 * s)], (120, 78, 46))]
    for base, h, w in ((9, 24, 14), (24, 22, 11)):
        b, t = y - base * s, y - (base + h) * s
        o.append(poly([(x - w * s, b), (x, b + 3 * s), (x, t)], (70, 178, 82)))
        o.append(poly([(x, b + 3 * s), (x + w * s, b), (x, t)], (44, 140, 66)))
    return o

def house(u, v, roof):
    s = 0.36  # demi-taille au sol, en tuiles
    a, b, c, d = P(u - s, v - s), P(u + s, v - s), P(u + s, v + s), P(u - s, v + s)
    H = 17
    up = lambda p, z=H: (p[0], p[1] - z)
    o = [poly([d, c, up(c), up(d)], (238, 240, 246)), poly([c, b, up(b), up(c)], (196, 200, 214))]
    # toit à deux pans, faîtage dans le sens u
    m1, m2 = P(u - s, v), P(u + s, v)
    r1, r2 = up(m1, H + 12), up(m2, H + 12)
    o.append(poly([up(b), up(c), r2], shade(roof, 0.75)))
    o.append(poly([up(d), up(c), r2, r1], roof))
    o.append(poly([up(a), up(b), r2, r1], shade(roof, 0.88)))
    return o

def cloud(x, y, k):
    # nuage plat du jeu : dessus blanc en facettes, dessous gris
    pts = [(-70, 0), (-58, -22), (-30, -30), (-14, -52), (18, -58), (40, -36), (62, -32), (78, -10), (76, 0)]
    pts = [(x + a * k, y + b * k) for a, b in pts]
    o = [poly(pts + [(x + 76 * k, y + 12 * k), (x - 70 * k, y + 12 * k)], (205, 214, 228))]
    o.append(poly(pts, (255, 255, 255)))
    o.append(poly([(x - 14 * k, y - 52 * k), (x + 18 * k, y - 58 * k), (x + 40 * k, y - 36 * k), (x, y - 4 * k)], (240, 245, 252)))
    o.append(poly([(x + 40 * k, y - 36 * k), (x + 62 * k, y - 32 * k), (x + 78 * k, y - 10 * k), (x + 76 * k, y), (x, y - 4 * k)], (232, 238, 248)))
    return o

def drop(cx, cy, r):
    tip = (cx, cy - r * 1.55)
    pts = [tip]
    a0, a1, n = math.radians(-62), math.radians(242), 9
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    core = (cx - r * 0.14, cy - r * 0.25)
    o = []
    for k in range(len(pts)):
        p, q = pts[k], pts[(k + 1) % len(pts)]
        mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
        t = ((-mx * 0.6 - my * 0.8) / math.hypot(mx, my) + 1) / 2
        o.append(poly([core, p, q], tuple(a + (b - a) * t for a, b in zip((20, 98, 196), (124, 214, 255)))))
    o.append(poly([(cx - r * .48, cy - r * .1), (cx - r * .34, cy - r * .5), (cx - r * .16, cy - r * .3), (cx - r * .34, cy + r * .12)], "rgba(255,255,255,.8)"))
    return o

def scene():
    """La vallée, ses nuages et la goutte, sans le ciel (repère de 512 × 512) : sert aussi à la bannière."""
    rnd = random.Random(7)
    parts = []
    parts.append(f'<ellipse cx="{CX}" cy="{TOP + 2*HH + DEPTH + 10}" rx="{HW*0.82:.0f}" ry="16" fill="rgba(29,35,64,.16)"/>')
    parts += sides() + tiles(rnd)
    objs = []
    for v in range(N):
        for u in range(N):
            ch = MAP[v][u]
            if ch == "t":
                for du, dv, s in ((0.3, 0.3, 0.9), (0.75, 0.35, 1.0), (0.35, 0.78, 1.05), (0.78, 0.8, 0.85)):
                    objs.append((u + du + v + dv, tree(u + du, v + dv, s)))
            elif ch == "h":
                objs.append((u + v + 1, house(u + 0.5, v + 0.5, ROOFS[(u + v) % len(ROOFS)])))
    for _, o in sorted(objs, key=lambda e: e[0]):
        parts += o
    parts += cloud(408, 74, 0.55) + cloud(196, 104, 1.0)
    parts += drop(250, 152, 30)
    return parts

def svg(size=512):
    parts = scene()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6cc6ff"/><stop offset="1" stop-color="#d6f2ff"/></linearGradient></defs>
<rect width="512" height="512" fill="url(#s)"/>
{"".join(parts)}
</svg>'''

def render(name, size):
    with tempfile.TemporaryDirectory() as d:
        page = pathlib.Path(d) / "i.html"
        page.write_text(f'<html><body style="margin:0">{svg(size)}</body></html>', encoding="utf-8")
        subprocess.run(["chromium-browser", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={size},{size}", f"--screenshot={out / name}", page.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print("écrit :", out / name)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:  # aperçu : python3 sources/icon.py /chemin/apercu.png
        out = pathlib.Path(sys.argv[1]).parent
        render(pathlib.Path(sys.argv[1]).name, 512)
    else:
        (out / "icon.svg").write_text(svg(), encoding="utf-8")
        for name, size in [("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)]:
            render(name, size)

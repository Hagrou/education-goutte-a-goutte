"""Dessine l'icône de l'appli (goutte low-poly) en SVG, puis la rend en PNG avec Chromium.
Usage : python3 sources/proto/icon.py   (écrit proto/icon-*.png ; à relancer seulement si on change le dessin)"""
import math, pathlib, subprocess, tempfile

here = pathlib.Path(__file__).parent
out = here.parent.parent / "proto"

def svg(size=512):
    cx, cy, r, tip = 256, 300, 130, (256, 78)
    # contour : la pointe, puis l'arc du bas de la goutte
    pts = [tip]
    a0, a1 = math.radians(-62), math.radians(242)
    n = 11
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    core = (238, 268)  # sommet intérieur décalé vers la lumière (en haut à gauche)
    tris = []
    for k in range(len(pts)):
        p, q = pts[k], pts[(k + 1) % len(pts)]
        mx, my = (p[0] + q[0]) / 2 - cx, (p[1] + q[1]) / 2 - cy
        light = (-mx * 0.6 - my * 0.8) / math.hypot(mx, my)  # face tournée vers le haut-gauche = plus claire
        t = (light + 1) / 2
        col = tuple(round(a + (b - a) * t) for a, b in zip((20, 98, 196), (124, 214, 255)))
        tris.append(f'<polygon points="{core[0]},{core[1]} {p[0]:.1f},{p[1]:.1f} {q[0]:.1f},{q[1]:.1f}" fill="rgb{col}" stroke="rgb{col}" stroke-width="1.5" stroke-linejoin="round"/>')
    hills = ('<polygon points="0,430 90,385 170,410 260,372 350,402 430,380 512,410 512,512 0,512" fill="#2fc46b"/>'
             '<polygon points="0,465 120,440 230,458 340,436 450,452 512,445 512,512 0,512" fill="#1fa35a"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">
<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe9ff"/><stop offset="1" stop-color="#5cc3f5"/></linearGradient></defs>
<rect width="512" height="512" fill="url(#s)"/>{hills}
<ellipse cx="262" cy="446" rx="112" ry="16" fill="rgba(29,35,64,.22)"/>
{"".join(tris)}
<polygon points="196,250 214,214 236,236 214,286" fill="rgba(255,255,255,.75)"/>
</svg>'''

def render(name, size):
    with tempfile.TemporaryDirectory() as d:
        page = pathlib.Path(d) / "i.html"
        page.write_text(f'<html><body style="margin:0">{svg(size)}</body></html>', encoding="utf-8")
        subprocess.run(["chromium-browser", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={size},{size}", f"--screenshot={out / name}", page.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print("écrit :", out / name)

(out / "icon.svg").write_text(svg(), encoding="utf-8")
for name, size in [("icon-192.png", 192), ("icon-512.png", 512), ("apple-touch-icon.png", 180)]:
    render(name, size)

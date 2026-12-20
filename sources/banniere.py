"""Dessine la bannière des magasins d'applis (1024 × 500, la « feature graphic » du Play Store),
en français et en anglais : la vallée de l'icône (sources/icon.py), des nuages qui pleuvent,
le titre et la phrase du jeu en police Fredoka. Rendue en PNG avec Chromium, comme l'icône.

  python3 sources/banniere.py
  -> fastlane/metadata/android/fr-FR/images/featureGraphic.png et en-US/images/featureGraphic.png
"""
import base64, pathlib, subprocess, tempfile

import icon

here = pathlib.Path(__file__).parent
meta = here.parent / "fastlane" / "metadata" / "android"
W, H = 1024, 500

TEXT = {
    "fr-FR": ("Goutte à goutte", ["Une vallée, beaucoup trop de pluie,", "et toi au milieu"]),
    "en-US": ("Drop by Drop", ["A valley, way too much rain,", "and you in the middle"]),
}

def fonts():
    css = ""
    for sub in ("latin", "latin-ext"):
        data = base64.b64encode((here / "fonts" / f"fredoka-{sub}.woff2").read_bytes()).decode()
        css += ("@font-face{font-family:Fredoka;font-weight:400 700;"
                f"src:url(data:font/woff2;base64,{data}) format('woff2')}}\n")
    return css

def rain(x0, x1, y0, y1, n, seed):
    """Traits de pluie obliques, comme dans le jeu."""
    import random
    rnd, o = random.Random(seed), []
    for _ in range(n):
        x, y, l = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(14, 24)
        o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x - l * 0.25:.1f}" y2="{y + l:.1f}" '
                 'stroke="rgba(40,130,220,.55)" stroke-width="3" stroke-linecap="round"/>')
    return o

def svg():
    parts = []
    # nuages et pluie au-dessus du titre, à gauche
    parts += rain(150, 272, 104, 150, 12, 3) + icon.cloud(200, 84, 0.85)
    parts += rain(372, 444, 80, 118, 6, 5) + icon.cloud(402, 64, 0.55)
    # la vallée de l'icône, à droite (repère 512 × 512 ramené à 480 px)
    k = 480 / 512
    valley = "".join(icon.scene())
    parts.append(f'<g transform="translate({W - 480 - 34},{(H - 480) / 2 + 4}) scale({k})">{valley}</g>')
    return "".join(parts)

def page(lang):
    title, lines = TEXT[lang]
    tag = "<br>".join(lines)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fonts()}
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}
body{{background:linear-gradient(#6cc6ff,#d6f2ff);font-family:Fredoka,sans-serif;position:relative}}
svg{{position:absolute;left:0;top:0}}
.t{{position:absolute;left:56px;top:196px;white-space:nowrap}}
h1{{margin:0;font-size:66px;line-height:1;font-weight:700;color:#fff;letter-spacing:.5px;
   text-shadow:0 4px 0 #1d6fb8,0 8px 18px rgba(16,60,110,.35)}}
p{{margin:20px 0 0;font-size:28px;line-height:1.25;font-weight:500;color:#164a78}}
</style></head><body>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{svg()}</svg>
<div class="t"><h1>{title}</h1><p>{tag}</p></div>
</body></html>"""

def render(lang):
    dest = meta / lang / "images" / "featureGraphic.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "b.html"
        f.write_text(page(lang), encoding="utf-8")
        subprocess.run(["chromium-browser", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--virtual-time-budget=3000", f"--window-size={W},{H}", f"--screenshot={dest}", f.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print("écrit :", dest)

if __name__ == "__main__":
    for lang in TEXT:
        render(lang)

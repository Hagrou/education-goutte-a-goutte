"""Icônes et écran de démarrage de l'appli Android, tirés de proto/icon-512.png (dessinée par sources/proto/icon.py).
Usage : python3 app/icons.py   (ou make icons ; à relancer seulement si l'icône change)"""
import pathlib
from PIL import Image, ImageDraw

here = pathlib.Path(__file__).parent
res = here / "android" / "app" / "src" / "main" / "res"
src = Image.open(here.parent / "proto" / "icon-512.png").convert("RGBA")
SKY = "#8FD6FF"
DPI = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}

def sized(n):
    return src.resize((n, n), Image.LANCZOS)

def masked(img, radius):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), m)
    return out

for name, k in DPI.items():
    d = res / f"mipmap-{name}"
    n = round(48 * k)  # ancienne icône (Android < 8) : carré arrondi et rond
    masked(sized(n), n // 6).save(d / "ic_launcher.png")
    masked(sized(n), n // 2).save(d / "ic_launcher_round.png")
    # icône adaptative (Android 8+) : 108 dp dont seuls ~72 dp au centre sont visibles selon la forme du lanceur.
    # Avant-plan : l'icône entière dans ces 72 dp ; arrière-plan : la même icône à pleine taille,
    # pour que les coins découverts gardent le ciel en haut et les collines en bas.
    f = round(108 * k)
    fg = Image.new("RGBA", (f, f), (0, 0, 0, 0))
    inner = round(72 * k)
    fg.paste(sized(inner), ((f - inner) // 2,) * 2)
    fg.save(d / "ic_launcher_foreground.png")
    sized(f).save(d / "ic_launcher_background.png")

(res / "mipmap-anydpi-v26").mkdir(exist_ok=True)
for xml in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (res / "mipmap-anydpi-v26" / xml).write_text('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@mipmap/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
''', encoding="utf-8")
(res / "values" / "ic_launcher_background.xml").write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">{SKY}</color>
</resources>
''', encoding="utf-8")

# écran de démarrage (Android < 12 ; au-delà, Android montre l'icône sur fond ciel) : on garde la taille de chaque image
for p in res.glob("drawable*/splash.png"):
    w, h = Image.open(p).size
    img = Image.new("RGBA", (w, h), SKY)
    n = min(w, h) * 2 // 5
    img.paste(masked(sized(n), n // 6), ((w - n) // 2, (h - n) // 2), masked(sized(n), n // 6))
    img.convert("RGB").save(p)
print("icônes et écrans de démarrage écrits dans", res)

"""Assemble sim.js et template.html en un seul fichier autonome, pour chaque langue :
- version française : sources/sim.js + sources/template.html  -> ../index.html
- version anglaise  : sources/en/sim.js + sources/en/template.html -> ../en/index.html
- prototype ados    : sources/sim.js + sources/proto/template.html -> ../proto/index.html
  C'est aussi une appli installable (PWA) : manifeste, service worker pour jouer hors ligne,
  police Fredoka embarquée (licence OFL, sources/fonts/OFL.txt). Les icônes viennent de sources/proto/icon.py.
"""
import base64, hashlib, json, pathlib

here = pathlib.Path(__file__).parent
root = here.parent

HEAD = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{extra}<style>html{{color-scheme:light}}body{{margin:0;font:14px system-ui,sans-serif}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
</head>
<body>
"""

APP_HEAD = """<meta name="theme-color" content="#8fd6ff">
<meta name="description" content="Une vallée, beaucoup trop de pluie, et toi au milieu : un jeu sur le chemin de l'eau.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Goutte à goutte">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
"""

MANIFEST = {
    "name": "Goutte à goutte",
    "short_name": "Goutte à goutte",
    "description": "Une vallée, beaucoup trop de pluie, et toi au milieu : un jeu sur le chemin de l'eau.",
    "lang": "fr",
    "start_url": "./",
    "scope": "./",
    "id": "./",
    "display": "standalone",
    "display_override": ["fullscreen", "standalone"],
    "orientation": "landscape",
    "background_color": "#8fd6ff",
    "theme_color": "#8fd6ff",
    "categories": ["education", "games"],
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
    ],
}

# Service worker : la page vient du réseau quand il y en a (pour recevoir les mises à jour),
# sinon de la copie gardée. Le nom du cache change à chaque version du jeu.
SW = """const CACHE="gag-{version}";
const FILES=["./","index.html","manifest.webmanifest","icon.svg","icon-192.png","icon-512.png","apple-touch-icon.png"];
self.addEventListener("install",e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener("fetch",e=>{{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
  if(r.mode==="navigate"){{e.respondWith(fetch(r).then(res=>{{const c=res.clone();caches.open(CACHE).then(k=>k.put("index.html",c));return res}}).catch(()=>caches.match("index.html")));return}}
  e.respondWith(caches.match(r,{{ignoreSearch:true}}).then(m=>m||fetch(r)))}});
"""

def fonts_css():
    """@font-face de Fredoka (variable 400-700) en base64, pour un fichier qui marche sans réseau."""
    ranges = {
        "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF",
        "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
    }
    css = ""
    for sub, rng in ranges.items():
        data = base64.b64encode((here / "fonts" / f"fredoka-{sub}.woff2").read_bytes()).decode()
        css += ("@font-face{font-family:Fredoka;font-style:normal;font-weight:400 700;font-display:swap;"
                f"src:url(data:font/woff2;base64,{data}) format('woff2');unicode-range:{rng}}}\n")
    return css

def build(src_dir, out_path, lang, sim_dir=None, app=False):
    template = (src_dir / "template.html").read_text(encoding="utf-8")
    sim = ((sim_dir or src_dir) / "sim.js").read_text(encoding="utf-8")
    assert template.count("/*SIM*/") == 1, f"le repère /*SIM*/ doit apparaître une fois dans {src_dir / 'template.html'}"
    if "/*FONTS*/" in template:
        template = template.replace("/*FONTS*/", fonts_css())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    html = HEAD.format(lang=lang, extra=APP_HEAD if app else "") + template.replace("/*SIM*/", sim) + "\n</body>\n</html>\n"
    out_path.write_text(html, encoding="utf-8")
    print("écrit :", out_path, len(html), "caractères")
    if app:
        d = out_path.parent
        (d / "manifest.webmanifest").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        version = hashlib.sha256((html + json.dumps(MANIFEST)).encode()).hexdigest()[:12]
        (d / "sw.js").write_text(SW.format(version=version), encoding="utf-8")
        print("écrit :", d / "manifest.webmanifest", "et", d / "sw.js", "(cache gag-" + version + ")")

build(here, root / "index.html", "fr")
build(here / "en", root / "en" / "index.html", "en")
build(here / "proto", root / "proto" / "index.html", "fr", sim_dir=here, app=True)

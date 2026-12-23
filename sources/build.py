"""Assemble le jeu en un seul fichier autonome par langue, dans docs/ (le dossier publié par GitHub Pages) :
- français : sources/sim.js + sources/template.html -> docs/index.html
- anglais  : les mêmes fichiers, textes remplacés par sources/en.json -> docs/en/index.html
  (voir sources/i18n.py ; un texte pas encore traduit reste en français).
Les fiches enseignants (Markdown, fiches/) y sont intégrées par sources/fiches.py,
les textes des missions (Markdown, missions/) par sources/missions.py.
C'est aussi une appli installable (PWA) : manifeste, service worker pour jouer hors ligne,
police Fredoka embarquée (licence OFL, sources/fonts/OFL.txt). Les icônes viennent de sources/icon.py.
La politique de confidentialité (demandée par les magasins d'applis) vient de sources/confidentialite/<langue>.md
-> docs/confidentialite.html et docs/en/confidentialite.html.

  python3 sources/build.py      (ou make web)
"""
import base64, hashlib, json, pathlib

here = pathlib.Path(__file__).parent
out = here.parent / "docs"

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
<meta name="description" content="{desc}">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="icon" href="{root}icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{root}apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{name}">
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

APP_TEXT = {
    "fr": {"desc": "Une vallée, beaucoup trop de pluie, et toi au milieu : un jeu sur le chemin de l'eau.", "name": "Goutte à goutte"},
    "en": {"desc": "A valley, way too much rain, and you in the middle: a game about the path of water.", "name": "Drop by Drop"},
}

# Service worker : chaque page (française, anglaise) vient du réseau quand il y en a (pour recevoir
# les mises à jour), sinon de sa copie gardée. Le nom du cache change à chaque version du jeu.
SW = """const CACHE="gag-{version}";
const FILES=["./","index.html","en/index.html","manifest.webmanifest","icon.svg","icon-192.png","icon-512.png","apple-touch-icon.png"];
self.addEventListener("install",e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))}});
self.addEventListener("fetch",e=>{{const r=e.request;if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
  if(r.mode==="navigate"){{const u=new URL(r.url),key=u.pathname.endsWith("/")?u.pathname+"index.html":u.pathname;
    e.respondWith(fetch(r).then(res=>{{const c=res.clone();if(res.ok)caches.open(CACHE).then(k=>k.put(key,c));return res}}).catch(()=>caches.match(key).then(m=>m||caches.match("index.html"))));return}}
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

def build(out_path, lang, root_rel=""):
    template = (here / "template.html").read_text(encoding="utf-8")
    sim = (here / "sim.js").read_text(encoding="utf-8")
    assert template.count("/*SIM*/") == 1, "le repère /*SIM*/ doit apparaître une fois dans sources/template.html"
    template = template.replace("/*FONTS*/", fonts_css())
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if lang != "fr":   # version traduite
        import i18n
        template, missing = i18n.translate(template)
        assert template.count('const LANG="fr"') == 1, "le repère const LANG=\"fr\" doit apparaître une fois"
        template = template.replace('const LANG="fr"', f'const LANG="{lang}"')
        if missing:
            print(f"  {len(missing)} texte(s) pas encore traduit(s), laissés en français (python3 sources/i18n.py todo)")
    import fiches   # fiches enseignants (fiches/), après la traduction
    template = fiches.inject(template, lang)
    import missions   # textes des missions (missions/), après la traduction eux aussi
    template = missions.inject(template, lang)
    extra = APP_HEAD.format(root=root_rel, **APP_TEXT[lang])
    html = HEAD.format(lang=lang, extra=extra) + template.replace("/*SIM*/", sim) + "\n</body>\n</html>\n"
    out_path.write_text(html, encoding="utf-8")
    print("écrit :", out_path, len(html), "caractères")
    if lang == "fr":
        d = out_path.parent
        (d / "manifest.webmanifest").write_text(json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        en = d / "en" / "index.html"
        version = hashlib.sha256((html + (en.read_text(encoding="utf-8") if en.exists() else "") + json.dumps(MANIFEST)).encode()).hexdigest()[:12]
        (d / "sw.js").write_text(SW.format(version=version), encoding="utf-8")
        print("écrit :", d / "manifest.webmanifest", "et", d / "sw.js", "(cache gag-" + version + ")")

PRIVACY_CSS = """<title>{title}</title>
<link rel="icon" href="{root}icon.svg" type="image/svg+xml">
<style>html body{{max-width:44em;margin:0 auto;padding:1.5em 1.2em 3em;font:16px/1.55 system-ui,sans-serif;color:#1d3b4f;background:#f4fbff}}
h1{{font-size:1.6em;line-height:1.25;color:#0b6fa4}}h2{{font-size:1.15em;margin-top:1.6em;color:#0b6fa4}}a{{color:#0b6fa4}}li{{margin:.3em 0}}</style>
"""

def privacy(lang, out_path, root_rel=""):
    """Politique de confidentialité : une page à part, à donner en lien aux magasins d'applis."""
    import fiches
    text = (here / "confidentialite" / f"{lang}.md").read_text(encoding="utf-8")
    title = text.split("\n", 1)[0].lstrip("# ").strip()
    body = fiches.md(text).replace('href="./" target="_blank" rel="noopener"', 'href="./"')   # « retour au jeu » : même onglet
    html = HEAD.format(lang=lang, extra=PRIVACY_CSS.format(title=title, root=root_rel)) + body + "\n</body>\n</html>\n"
    out_path.write_text(html, encoding="utf-8")
    print("écrit :", out_path)

import sys; sys.path.insert(0, str(here))
build(out / "en" / "index.html", "en", root_rel="../")   # l'anglais d'abord : le cache du service worker dépend des deux pages
build(out / "index.html", "fr")
privacy("fr", out / "confidentialite.html")
privacy("en", out / "en" / "confidentialite.html", root_rel="../")

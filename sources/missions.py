"""Textes des missions : un fichier Markdown par mission dans missions/<langue>/ (racine du dépôt), intégrés au jeu par build.py.

Le fichier donne le titre de la mission, et les textes de l'écran de présentation (alerte, histoire, mission),
de l'écran de fin (à retenir), des coups de pouce et de la solution. Le reste (outils, objectifs, répliques
des habitants…) est dans sources/template.html. La mission est désignée par la ligne « cle: » de l'en-tête
(m1… m10, chaos, rush, kevin) ; le nom du fichier ne sert qu'à l'ordre. Une mission absente en anglais est
reprise du français. Voir missions/LISEZMOI.md pour la façon de les écrire.

  python3 sources/missions.py      vérifie les fichiers et dit ce que chaque mission contient
"""
import html, json, pathlib, re

here = pathlib.Path(__file__).resolve().parents[1] / "missions"   # dossier missions/ à la racine du dépôt
NAME = re.compile(r"^\d\d-.*\.md$")

# titre de section -> champ de la mission ; liste = une suite de « - … », sinon des paragraphes
SECTIONS = {
    "alerte": ("alert", "un"), "alert": ("alert", "un"),
    "histoire": ("story", "paragraphes"), "story": ("story", "paragraphes"),
    "ta mission": ("mission", "un"), "your mission": ("mission", "un"),
    "à retenir": ("learn", "liste"), "remember": ("learn", "liste"),
    "coups de pouce": ("hints", "liste"), "hints": ("hints", "liste"),
    "solution": ("solMsg", "un"),
}

def inline(s):
    """**gras** ; une ligne qui commence par « > » est une remarque en petit. Le HTML écrit à la main est affiché tel quel."""
    small = s.startswith(">")
    if small:
        s = s[1:].strip()
    s = s.replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return f"<small>{s}</small>" if small else s

def blocks(text):
    """Les paragraphes d'une section : séparés par une ligne vide, les lignes d'un même paragraphe mises bout à bout."""
    out = []
    for b in re.split(r"\n\s*\n", text.strip()):
        lines = [l.strip() for l in b.split("\n") if l.strip()]
        if lines:
            out.append(" ".join(l.removeprefix("> ") if i else l for i, l in enumerate(lines)))
    return out

def items(text, path, title):
    """Les éléments d'une liste « - … » ; une ligne qui ne commence pas par « - » continue l'élément d'avant."""
    out = []
    for l in text.strip().split("\n"):
        if not l.strip():
            continue
        if m := re.match(r"^\s*[-*]\s+(.*)", l):
            out.append(m[1].strip())
        else:
            assert out, f"{path} : la section « {title} » doit être une liste (lignes qui commencent par « - »)"
            out[-1] += " " + l.strip()
    return out

def parse(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        head, _, text = text[4:].partition("\n---\n")
        for l in head.split("\n"):
            if ":" in l:
                k, _, v = l.partition(":"); meta[k.strip()] = v.strip()
    assert meta.get("cle"), f"{path} : il manque « cle: » dans l'en-tête"
    m = {"title": inline(meta["titre"])} if meta.get("titre") else {}
    parts = re.split(r"^##\s+(.*)$", text, flags=re.M)
    assert not parts[0].strip(), f"{path} : du texte avant la première section ## : {parts[0].strip()[:60]!r}"
    for title, body in zip(parts[1::2], parts[2::2]):
        t = title.strip()
        assert t.lower() in SECTIONS, f"{path} : section inconnue « {t} » (connues : {', '.join(sorted(SECTIONS))})"
        field, kind = SECTIONS[t.lower()]
        if kind == "liste":
            m[field] = [inline(x) for x in items(body, path, t)]
        else:
            ps = [inline(x) for x in blocks(body)]
            assert kind == "paragraphes" or len(ps) == 1, f"{path} : la section « {t} » doit tenir en un seul paragraphe"
            m[field] = ps if kind == "paragraphes" else ps[0]
    return meta["cle"], m

def load(lang):
    """{clé de mission: {title, alert, story, mission, learn, hints, solMsg}} ; une mission absente en anglais reste en français."""
    def read(l):
        out = {}
        for p in sorted((here / l).glob("*.md")):
            if NAME.match(p.name):
                k, m = parse(p)
                assert k not in out, f"{p} : la mission {k} est déjà décrite dans un autre fichier"
                out[k] = m
        return out
    fr = read("fr")
    if lang != "fr":
        tr = read(lang)
        assert set(tr) <= set(fr), f"missions/{lang}/ : mission(s) inconnue(s) en français : {', '.join(set(tr) - set(fr))}"
        fr.update(tr)
    return fr

def inject(template, lang):
    """Remplace le repère /*MISSIONS*/{} du gabarit par les textes des missions de la langue."""
    data = load(lang)
    keys = re.findall(r'\{key:"(\w+)"', template)
    missing = [k for k in keys if k not in data]
    assert not missing, f"missions/ : pas de fichier pour {', '.join(missing)}"
    extra = [k for k in data if k not in keys]
    assert not extra, f"missions/ : mission(s) inconnue(s) du jeu : {', '.join(extra)} (ligne « cle: »)"
    assert template.count("/*MISSIONS*/{}") == 1, "le repère /*MISSIONS*/{} doit apparaître une fois"
    return template.replace("/*MISSIONS*/{}", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))

if __name__ == "__main__":
    for lang in ("fr", "en"):
        for k, m in load(lang).items():
            print(lang, k, ":", m.get("title", "(sans titre)"), "·",
                  ", ".join(f"{f} {len(v)}" if isinstance(v, list) else f for f, v in m.items() if f != "title"))

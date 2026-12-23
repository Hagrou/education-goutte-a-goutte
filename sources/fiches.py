"""Fiches enseignants : des fichiers Markdown dans fiches/<langue>/<niveau>/ (racine du dépôt), intégrés au jeu par build.py.

Un dossier par niveau de classe (cycle3, cycle4, seconde, premiere-terminale), dans l'ordre de NIVEAUX.
Seuls les fichiers dont le nom commence par deux chiffres (00-guide.md, 01-deluge.md…) deviennent des
fiches, dans l'ordre de ces chiffres. Le guide (00-guide.md) donne au niveau son nom, par la ligne
« niveau: » de son en-tête. Une fiche absente en anglais est reprise du français.
Voir fiches/LISEZMOI.md pour la façon de les écrire.

  python3 sources/fiches.py        vérifie les fiches et dit combien il y en a par langue
"""
import html, json, pathlib, re

here = pathlib.Path(__file__).resolve().parents[1] / "fiches"   # dossier fiches/ à la racine du dépôt
NAME = re.compile(r"^\d\d-.*\.md$")

SAFE_URL = re.compile(r"^(https?:|mailto:|#|[^:]*$)", re.I)   # pas de javascript:, data:…

def link(m):
    """Un lien [texte](adresse) ; une adresse refusée laisse le texte seul (le texte est déjà échappé)."""
    url = m[2]
    if not SAFE_URL.match(url):
        return m[1]
    return f'<a href="{url.replace(chr(34), "&quot;")}" target="_blank" rel="noopener">{m[1]}</a>'

def inline(s):
    """Gras, italique, liens et exposants d'une ligne de texte (le HTML écrit à la main est affiché tel quel)."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"\^(\w+)\^", r"<sup>\1</sup>", s)
    return s

def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    head, body = cells[0], [r for r in cells[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
    out = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
    for r in body:
        out += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
    return out + "</tbody></table>"

def md(text):
    """Le Markdown courant : titres #, paragraphes, listes - et 1., tableaux |, encadrés >, trait ---, lignes à remplir ___."""
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
        elif m := re.match(r"^(#{1,4})\s+(.*)", l):
            n = len(m[1]); out.append(f"<h{n}>{inline(m[2])}</h{n}>"); i += 1
        elif re.fullmatch(r"\s*(-{3,}|\*{3,})\s*", l):
            out.append("<hr>"); i += 1
        elif re.fullmatch(r"\s*_{3,}\s*", l):
            out.append('<div class="lines"></div>'); i += 1
        elif l.lstrip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            out.append(table(lines[i:j])); i = j
        elif l.startswith(">"):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            out.append('<div class="box">' + md("\n".join(x[1:].removeprefix(" ") for x in lines[i:j])) + "</div>"); i = j
        elif m := re.match(r"^(\s*)([-*]|\d+[.)])\s+", l):
            tag = "ol" if m[2][0].isdigit() else "ul"
            items, j = [], i
            while j < len(lines) and (it := re.match(r"^\s*(?:[-*]|\d+[.)])\s+(.*)", lines[j])):
                items.append(it[1]); j += 1
                while j < len(lines) and lines[j].startswith("  ") and lines[j].strip() and not re.match(r"^\s*(?:[-*]|\d+[.)])\s", lines[j]):
                    items[-1] += " " + lines[j].strip(); j += 1   # suite d'un élément sur la ligne d'après
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); i = j
        else:
            j = i
            while j < len(lines) and lines[j].strip() and not re.match(r"^(#{1,4}\s|>|\s*\||\s*([-*]|\d+[.)])\s|\s*(-{3,}|_{3,})\s*$)", lines[j]):
                j += 1
            j = max(j, i + 1)
            out.append("<p>" + "<br>".join(inline(x.strip()) for x in lines[i:j]) + "</p>"); i = j
    return "\n".join(out)

def parse(path):
    """En-tête entre deux lignes --- (titre, mission, emoji, resume), puis le texte de la fiche."""
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        head, _, text = text[4:].partition("\n---\n")
        for l in head.split("\n"):
            if ":" in l:
                k, _, v = l.partition(":"); meta[k.strip()] = v.strip()
    assert meta.get("titre"), f"{path} : il manque « titre: » dans l'en-tête"
    return {"id": path.stem, "titre": meta["titre"], "emoji": meta.get("emoji", "📄"), "mission": meta.get("mission", ""),
            "resume": meta.get("resume", ""), "niveau": meta.get("niveau", ""), "html": md(text)}

NIVEAUX = ["cycle3", "cycle4", "seconde", "premiere-terminale"]   # l'ordre des onglets ; un autre dossier vient après

def levels():
    """Les dossiers de niveau de fiches/fr/, dans l'ordre de NIVEAUX."""
    found = [d.name for d in (here / "fr").iterdir() if d.is_dir()]
    return [n for n in NIVEAUX if n in found] + sorted(n for n in found if n not in NIVEAUX)

def load(lang):
    """Les niveaux et leurs fiches : [{"id", "label", "fiches": [...]}]."""
    out = []
    for lvl in levels():
        fr = {p.name: p for p in sorted((here / "fr" / lvl).glob("*.md")) if NAME.match(p.name)}
        tr = {p.name: p for p in sorted((here / lang / lvl).glob("*.md")) if NAME.match(p.name)} if lang != "fr" else {}
        fs = [parse(tr.get(n, p)) for n, p in sorted(fr.items())]
        if not fs:
            continue
        for f in fs:
            f["id"] = lvl + "/" + f["id"]
        label = next((f["niveau"] for f in fs if f["niveau"]), lvl)
        out.append({"id": lvl, "label": label, "fiches": fs})
    return out

def inject(template, lang):
    """Remplace le repère /*FICHES*/[] du gabarit par les niveaux et les fiches de la langue."""
    data = json.dumps(load(lang), ensure_ascii=False).replace("</", "<\\/")
    assert template.count("/*FICHES*/[]") == 1, "le repère /*FICHES*/[] doit apparaître une fois"
    return template.replace("/*FICHES*/[]", data)

if __name__ == "__main__":
    for lang in ("fr", "en"):
        for lvl in load(lang):
            print(lang, lvl["id"], f"({lvl['label']})", ":", len(lvl["fiches"]), "fiche(s) :", ", ".join(f["id"].split("/")[1] for f in lvl["fiches"]))

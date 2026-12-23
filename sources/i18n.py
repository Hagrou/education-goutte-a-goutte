"""Traduction anglaise du jeu : le français de template.html reste la seule source.
(Les textes des missions n'y sont pas : ils ont leurs propres fichiers anglais, missions/en/, voir missions.py.)

Chaque texte (texte entre balises HTML, attributs title/alt, chaîne JavaScript) est repéré par un
identifiant tiré de son contenu ; sources/en.json donne sa version anglaise.

  python3 sources/i18n.py          met en.json à jour : ajoute les nouveaux textes (en: null),
                                          retire ceux qui ont disparu, et dit ce qui reste à traduire
  python3 sources/i18n.py todo     affiche les textes à traduire (identifiant et français)

Dans en.json, "en" est écrit tel qu'il ira dans le code source : dans une chaîne JavaScript entre
guillemets droits, un guillemet du même type doit être échappé (\\"). Un texte à garder tel quel
(code, nom de police…) a "en" égal au français. build.py se sert de translate() pour la version
anglaise ; un texte pas encore traduit y reste en français.
"""
import hashlib, json, pathlib, re, sys

here = pathlib.Path(__file__).parent
EN = here / "en.json"

LETTERS = re.compile(r"[A-Za-zÀ-ÿŒœ]{2}")
ATTRS = ("title", "alt", "placeholder", "aria-label")
# chaînes qui sont du code (sélecteurs, styles, polices, identifiants…) : jamais à traduire
CODE = re.compile(r"""^(\s*[-\w.#:>~+*\[\]=()"',%/ ]*\s*)$""")

def tid(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]

CLASSES = set()   # classes et identifiants CSS du gabarit, remplis par segments()
ACCENT = re.compile(r"[À-ÖØ-öø-ÿŒœ]")

def looks_textual(s):
    """Un texte affiché plutôt que du code : un accent, ou des mots qui ne sont pas des classes CSS."""
    if s == "use strict":
        return False
    t = re.sub(r"<[^>]*>", " ", s)   # morceau de HTML : seul compte le texte hors balises
    if ACCENT.search(t) or re.search(r"[«»…’]", t):
        return True
    if not LETTERS.search(t) or not re.search(r"[ ']", t):
        return False
    # du code avec des espaces : propriétés CSS, polices, transformations
    if re.search(r"\d(px|em|deg|ms|s)\b|rgba?\(|\b(translate|rotate|scale|solid|inset|linear-gradient)\b|Fredoka|sans-serif|system-ui", t):
        return False
    words = t.split()
    if words and all(re.fullmatch(r"[\w-]+", w) and w in CLASSES for w in words):
        return False   # « btn big », « panel end »… : une liste de classes
    return True

# ---------- repérage ----------

REGEX_BEFORE = set("(,=:[!&|?{};+-*%<>~^") | {""}
REGEX_KEYWORDS = {"return", "typeof", "case", "in", "of", "new", "delete", "void", "throw", "else", "do", "yield", "await"}

def js_segments(src, start, end, out):
    """Chaînes d'un bout de JavaScript : (début, fin du contenu, délimiteur)."""
    i, prev = start, ""   # prev : dernier élément significatif, pour distinguer division et regex
    stack = []            # profondeur des ${ } des gabarits imbriqués
    while i < end:
        c = src[i]
        if c in " \t\r\n":
            i += 1; continue
        if src.startswith("//", i):
            i = src.index("\n", i) if "\n" in src[i:end] else end; continue
        if src.startswith("/*", i):
            i = src.index("*/", i) + 2; continue
        if c in "\"'`":
            j = i + 1
            while True:
                d = src[j]
                if d == "\\":
                    j += 2; continue
                if d == c:
                    break
                if c == "`" and src.startswith("${", j):
                    # gabarit avec expressions : pris en entier, expressions comprises
                    depth, j = 1, j + 2
                    while depth:
                        if src[j] in "\"'":
                            q = src[j]; j += 1
                            while src[j] != q:
                                j += 2 if src[j] == "\\" else 1
                        elif src[j] == "{": depth += 1
                        elif src[j] == "}": depth -= 1
                        j += 1
                    continue
                if c != "`" and d == "\n":
                    raise SyntaxError(f"chaîne non fermée vers {src[i:i+60]!r}")
                j += 1
            out.append((i + 1, j, c))
            i, prev = j + 1, "str"; continue
        if c == "/":
            if prev in REGEX_BEFORE or prev in REGEX_KEYWORDS:
                j, cls = i + 1, False
                while True:
                    d = src[j]
                    if d == "\\": j += 2; continue
                    if d == "[": cls = True
                    elif d == "]": cls = False
                    elif d == "/" and not cls: break
                    j += 1
                j += 1
                while j < end and src[j].isalpha(): j += 1
                i, prev = j, "re"; continue
            i, prev = i + 1, "/"; continue
        m = re.compile(r"[A-Za-z_$][\w$]*|\d[\w.]*").match(src, i)
        if m:
            i, prev = m.end(), m.group(); continue
        prev = c if c in REGEX_BEFORE else ")"
        if c in ")]":
            prev = ")"
        i += 1

def html_segments(src, start, end, out):
    """Textes entre balises et attributs title/alt d'un bout de HTML."""
    for m in re.finditer(r">([^<]+)<", src[start - 1:end + 1]):
        a, b = start - 1 + m.start(1), start - 1 + m.end(1)
        t = src[a:b]
        l, r = len(t) - len(t.lstrip()), len(t.rstrip())
        if l < r:
            out.append((a + l, a + r, ">"))
    for m in re.finditer(r'\b(%s)="([^"]*)"' % "|".join(ATTRS), src[start:end]):
        out.append((start + m.start(2), start + m.end(2), "="))

def segments(src):
    """Tous les textes candidats du gabarit, dans l'ordre, avec leur genre."""
    out = []
    pos = 0
    CLASSES.update(re.findall(r"[.#]([A-Za-z][\w-]*)", "".join(re.findall(r"<style[^>]*>(.*?)</style>", src, re.S))))
    for m in re.finditer(r'\b(?:class|id)="([^"]*)"', src):
        CLASSES.update(m.group(1).split())
    for m in re.finditer(r"<(script|style)[^>]*>(.*?)</\1>", src, re.S):
        html_segments(src, pos, m.start(), out)
        if m.group(1) == "script":
            js_segments(src, m.start(2), m.end(2), out)
        pos = m.end()
    html_segments(src, pos, len(src), out)
    out.sort()
    return [(a, b, k) for a, b, k in out if shown(src[a:b], k)]

API = {"Filesystem", "Share", "OK"}                  # noms d'objets ou de plugins, pas du texte
WORDS = {"argent", "or", "gratuit", "rembourse", "hiver"}     # mots affichés tout en minuscules et sans accent

def shown(s, k):
    if k == ">":            # texte entre deux balises HTML : toujours affiché
        return bool(LETTERS.search(s) or ACCENT.search(s))
    if re.fullmatch(r"[A-ZÀ-Ý][a-zà-ÿ]+", s):   # un mot seul avec majuscule : un nom ou un bouton
        return s not in API
    return s in WORDS or looks_textual(s)

# ---------- traduction ----------

def load():
    return json.loads(EN.read_text(encoding="utf-8")) if EN.exists() else []

def translate(src):
    """Le gabarit en anglais, et la liste des textes encore en français."""
    tr = {e["id"]: e["en"] for e in load() if e.get("en") is not None}
    parts, last, missing = [], 0, []
    for a, b, k in segments(src):
        fr = src[a:b]
        en = tr.get(tid(fr))
        if en is None:
            missing.append(fr); continue
        if k in "\"'" and (re.search(r"(?<!\\)(\\\\)*" + re.escape(k), en) or "\n" in en):
            raise ValueError(f"traduction {tid(fr)} : {k} non échappé ou retour à la ligne dans {en!r}")
        parts += [src[last:a], en]; last = b
    parts.append(src[last:])
    return "".join(parts), missing

def update(src):
    old = {e["id"]: e for e in load()}
    seen, entries = set(), []
    for a, b, k in segments(src):
        fr = src[a:b]; i = tid(fr)
        if i in seen: continue
        seen.add(i)
        entries.append({"id": i, "fr": fr, "en": old[i]["en"] if i in old else None})
    gone = len(set(old) - seen)
    EN.write_text("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in entries) + "\n]\n", encoding="utf-8")
    todo = sum(e["en"] is None for e in entries)
    print(f"{EN} : {len(entries)} textes, {todo} à traduire, {gone} retirés")
    return entries

if __name__ == "__main__":
    src = (here / "template.html").read_text(encoding="utf-8")
    entries = update(src)
    if sys.argv[1:] == ["todo"]:
        for e in entries:
            if e["en"] is None:
                print(e["id"], e["fr"])

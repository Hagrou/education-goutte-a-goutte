"""Assemble sim.js et template.html en un seul fichier autonome, pour chaque langue :
- version française : sources/sim.js + sources/template.html  -> ../index.html
- version anglaise  : sources/en/sim.js + sources/en/template.html -> ../en/index.html
- prototype ados    : sources/sim.js + sources/proto/template.html -> ../proto/index.html
"""
import pathlib

here = pathlib.Path(__file__).parent
root = here.parent

HEAD = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>html{{color-scheme:light}}body{{margin:0;font:14px system-ui,sans-serif}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
</head>
<body>
"""

def build(src_dir, out_path, lang, sim_dir=None):
    template = (src_dir / "template.html").read_text(encoding="utf-8")
    sim = ((sim_dir or src_dir) / "sim.js").read_text(encoding="utf-8")
    assert template.count("/*SIM*/") == 1, f"le repère /*SIM*/ doit apparaître une fois dans {src_dir / 'template.html'}"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(HEAD.format(lang=lang) + template.replace("/*SIM*/", sim) + "\n</body>\n</html>\n", encoding="utf-8")
    print("écrit :", out_path, len(out_path.read_text(encoding="utf-8")), "caractères")

build(here, root / "index.html", "fr")
build(here / "en", root / "en" / "index.html", "en")
build(here / "proto", root / "proto" / "index.html", "fr", sim_dir=here)

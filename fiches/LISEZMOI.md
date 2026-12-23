# Fiches enseignants : comment les modifier

Les fiches que l'on voit dans le jeu (bouton « 🎓 Enseignants ») sont écrites ici, une par fichier, en texte simple (Markdown). On peut les modifier avec n'importe quel éditeur de texte.

## Où sont les fiches

- `fr/` : les fiches en français.
- `en/` : leur traduction anglaise, sous le **même chemin** (même dossier, même nom de fichier). Une fiche qui n'existe pas encore dans `en/` est montrée en français dans la version anglaise du jeu. Rien ne signale une traduction en retard : après avoir modifié une fiche française, pensez à reporter le changement dans sa version anglaise.

Dans chaque langue, il y a **un dossier par niveau de classe**. Chacun devient un onglet de l'espace enseignant :

| Dossier | Onglet | Public |
|---|---|---|
| `cycle3/` | CM1-6e | cycle 3, sciences et technologie |
| `cycle4/` | 5e-3e | SVT, physique-chimie, géographie |
| `seconde/` | 2de | géographie, SVT |
| `premiere-terminale/` | 1re-Tle | SVT de spécialité, enseignement scientifique, HGGSP |

L'ordre des onglets est fixé dans `sources/fiches.py` (liste `NIVEAUX`). Un nouveau dossier s'ajoute après les autres. Le nom de l'onglet vient de la ligne `niveau:` de l'en-tête du guide (`00-guide.md`) du dossier.

Seuls les fichiers dont le nom commence par **deux chiffres** sont des fiches (`00-guide.md`, `01-deluge.md`…). Les chiffres donnent l'ordre dans le jeu, et suivent le numéro de la mission : `00` pour le guide, `01` à `10` pour les missions 1 à 10, `11` pour « Le grand saccage » et `12` pour « Alerte orage ». Un niveau n'a pas besoin d'une fiche pour chaque mission. Ce fichier-ci (`LISEZMOI.md`) n'apparaît pas dans le jeu.

## L'en-tête d'une fiche

Chaque fiche commence par quelques lignes entre deux traits `---` :

```
---
titre: Mission 1 · Le déluge
emoji: ⛈️
mission: m1
resume: Le sol boit la pluie : pente nue ou pente plantée
---
```

- `titre` (obligatoire) : le nom affiché dans la liste des fiches.
- `emoji` : l'image de la pastille dans la liste.
- `mission` : la mission que le bouton « ▶ Lancer la mission » ouvre (`m1` à `m10`, `chaos` pour « Le grand saccage », `rush` pour « Alerte orage »). À laisser vide pour une fiche générale.
- `resume` : une ligne affichée sous le titre, dans la liste.
- `niveau` (dans le guide seulement) : le nom de l'onglet du niveau, court (`CM1-6e`, `2de`…).

## Écrire le texte

| On écrit | On obtient |
|---|---|
| `# Titre` | un grand titre (`##` et `###` pour les sous-titres) |
| une ligne vide | un nouveau paragraphe |
| `**mot**` | **mot** en gras |
| `*mot*` | *mot* en italique |
| `- élément` | une liste à puces |
| `1. élément` | une liste numérotée |
| `> texte` | un encadré coloré (chaque ligne de l'encadré commence par `>`) |
| `\| a \| b \|` | un tableau (la 2ᵉ ligne `\|---\|---\|` sépare l'en-tête) |
| `---` | un trait de séparation |
| `___` | des lignes vides à remplir à la main, sur la fiche imprimée |
| `[texte](https://…)` | un lien |
| `6^e^` | 6ᵉ (exposant) |

Le HTML écrit à la main n'est pas interprété : il s'affiche tel quel.

## Voir le résultat

Depuis la racine du dépôt : `make web` (ou `python3 sources/build.py`), puis ouvrir `docs/index.html#prof`. Pour ouvrir un niveau : `docs/index.html#prof-seconde` (le nom du dossier). Pour ouvrir directement une fiche : `docs/index.html#prof-seconde/01-deluge` (dossier, puis nom du fichier sans `.md`). Les anciennes adresses, comme `#prof-01-deluge`, ouvrent la fiche du cycle 3.

`python3 sources/fiches.py` vérifie que toutes les fiches se lisent et les liste.

# Fiches enseignants : comment les modifier

Les fiches que l'on voit dans le jeu (bouton « 🎓 Enseignants ») sont écrites ici, une par fichier, en texte simple (Markdown). On peut les modifier avec n'importe quel éditeur de texte.

## Où sont les fiches

- `fr/` : les fiches en français.
- `en/` : leur traduction anglaise, sous le **même nom de fichier**. Une fiche qui n'existe pas encore dans `en/` est montrée en français dans la version anglaise du jeu. Rien ne signale une traduction en retard : après avoir modifié une fiche française, pensez à reporter le changement dans sa version anglaise.

Seuls les fichiers dont le nom commence par **deux chiffres** sont des fiches (`00-guide.md`, `01-deluge.md`…). Les chiffres donnent l'ordre dans le jeu : `01` à `05` pour les missions 1 à 5, `11` et `12` pour les deux missions bonus. Les numéros `06` à `10` restent libres pour les missions 6 à 10. Ce fichier-ci (`LISEZMOI.md`) n'apparaît pas dans le jeu.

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

Depuis la racine du dépôt : `make web` (ou `python3 sources/build.py`), puis ouvrir `proto/index.html#prof`. Pour ouvrir directement une fiche : `proto/index.html#prof-01-deluge` (le nom du fichier sans `.md`).

`python3 sources/proto/fiches.py` vérifie que toutes les fiches se lisent et les liste.

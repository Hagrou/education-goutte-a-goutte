# Textes des missions : comment les modifier

Les textes que le joueur lit pour chaque mission sont écrits ici, une mission par fichier, en texte simple (Markdown). On peut les modifier avec n'importe quel éditeur de texte, sans toucher au code du jeu.

Ce qui est ici :

- le **titre** de la mission ;
- l'écran de présentation : l'**alerte**, l'**histoire** et la ligne « 🎯 **Ta mission** » ;
- l'encadré « 💡 **À retenir** » de l'écran de fin ;
- les **coups de pouce** du bouton « 💡 Indice », dans l'ordre où ils arrivent ;
- le message qui accompagne la **solution**.

Le reste (outils, objectifs, étoiles, badges, répliques des habitants, tutoriel) reste dans `sources/template.html`.

## Où sont les fichiers

- `fr/` : les textes en français.
- `en/` : leur traduction anglaise, sous le **même nom de fichier**. Une mission absente de `en/` est montrée en français dans la version anglaise du jeu. Rien ne signale une traduction en retard : après avoir modifié un texte français, pensez à reporter le changement dans sa version anglaise.

Les deux chiffres du début du nom suivent le numéro de la mission, comme pour les fiches enseignants : `01` à `10` pour les missions 1 à 10, `11` pour « Le grand saccage », `12` pour « Alerte orage », `13` pour le niveau secret « Kevin aux commandes ». Ce fichier-ci (`LISEZMOI.md`) n'est pas lu par le jeu.

## Un fichier de mission

```
---
cle: m1
titre: Le déluge
---

## Alerte

Un orage monstre arrive : 80 mm de pluie en 2 heures.

## Histoire

Premier paragraphe.

Deuxième paragraphe.

## Ta mission

plante des arbres et de l'herbe sur la terre nue.

## À retenir

- Première idée.
- Deuxième idée.

## Coups de pouce

- Premier indice.
- Deuxième indice, plus précis.

## Solution

Et voilà : la forêt en bas des pentes. Lance l'orage pour voir ! ⛈️
```

- `cle` (obligatoire) : la mission dont il s'agit (`m1` à `m10`, `chaos`, `rush`, `kevin`). **À ne pas changer** : c'est elle qui relie le fichier au jeu.
- `titre` : le nom de la mission.
- Les sections commencent par `##`. Leur nom est fixé : `Alerte`, `Histoire`, `Ta mission`, `À retenir`, `Coups de pouce`, `Solution` (en anglais : `Alert`, `Story`, `Your mission`, `Remember`, `Hints`, `Solution`). Une section absente n'est pas affichée.
- **Ta mission** suit « 🎯 Ta mission : » dans le jeu : elle commence donc par une minuscule.
- **Alerte**, **Ta mission** et **Solution** tiennent en un seul paragraphe. **Histoire** peut en avoir plusieurs, séparés par une ligne vide.
- **À retenir** et **Coups de pouce** sont des listes : une ligne par élément, qui commence par `- `. Un élément peut continuer sur les lignes suivantes.
- Dans « Le grand saccage » et « Kevin aux commandes », l'encadré « À retenir » est calculé d'après la partie : il est dans le code, pas ici.

## Écrire le texte

| On écrit | On obtient |
|---|---|
| `**mot**` | **mot** en gras |
| `> texte` (en début de paragraphe) | une remarque en petits caractères |
| une ligne vide | un nouveau paragraphe (dans « Histoire ») |

Le HTML écrit à la main n'est pas interprété : il s'affiche tel quel.

## Voir le résultat

Depuis la racine du dépôt : `make web` (ou `python3 sources/build.py`), puis ouvrir `docs/index.html#m1` pour la mission 1 (le bouton « 📋 Mission » montre la présentation), ou `docs/index.html#m1-end` pour son écran de fin.

`python3 sources/missions.py` vérifie que tous les fichiers se lisent et dit ce que chaque mission contient.

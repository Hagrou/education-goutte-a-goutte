# Journal des versions

## 2.0.1 (décembre 2026)

**Pour les enseignants**
- Des fiches pour quatre niveaux, du CM1 à la terminale, choisis par des onglets dans l'espace enseignant : CM1-6e, 5e-3e, 2de et 1re-Tle. Chaque niveau a son guide, relié aux notions et au vocabulaire de ses programmes (SVT, physique-chimie, géographie, enseignement scientifique, HGGSP), et des fiches pour les missions qui s'y prêtent.
- Les fiches sont rangées par niveau dans `fiches/<langue>/<niveau>/` ; l'adresse `#prof-seconde` ouvre un niveau.
- Le jeu est annoncé « à partir de 9 ans ».

**Dans le jeu**
- Des textes de mission plus simples : chaque mission a une ligne « Ta mission » claire, et ses objectifs disent à quoi ils se comparent.
- Un vocabulaire aligné sur le programme du cycle 3, avec un seul nom par chose (terre nue, retenue d'eau, station d'eau potable, amont/aval).

**Dans le dépôt**
- Les textes des missions (titre, présentation, « À retenir », indices, solution) sont sortis du code : un fichier Markdown par mission dans `missions/<langue>/`, assemblés par `make web` (voir `missions/LISEZMOI.md`).

## 2.0 (décembre 2026)

Une nouvelle version du jeu, refaite de fond en comble : l'interface de la 1.0 était jugée trop chargée et trop sérieuse. Le moteur de simulation (`sources/sim.js`) reste le même.

**Le jeu**
- Interface entièrement nouvelle, en 3D « low-poly », rendue en WebGL pour rester fluide sur téléphone.
- Un ton plus léger : tutoiement, humour, et des habitants qui commentent ce que tu fais (Mamie Josette, Jeannot, Kevin, le boulanger, les poissons…).
- 10 missions, de la crue d'orage aux sécheresses sur trois ans, avec un fil rouge jusqu'à l'anniversaire de Mamie Josette.
- 2 missions bonus : « Le grand saccage » (tout faire de travers pour comprendre) et « Alerte orage » (agir en direct pendant la crue), plus un niveau secret.
- Des indices progressifs (« 💡 Indice »), puis une solution qui marche si on bloque.
- Des étoiles et 20 badges à gagner, avec une carte à partager.
- Musique et bruitages synthétisés dans le navigateur : le jeu reste un seul fichier.
- En français et en anglais (« Drop by Drop »), avec un bouton pour changer de langue.

**Sur téléphone**
- Le jeu s'installe comme une appli depuis le navigateur (PWA) et marche ensuite sans réseau.
- Gestes au doigt : peindre, pincer pour zoomer, tourner et déplacer la vallée ; jeu en paysage.
- Appli Android autonome (Capacitor) et appli « web » (TWA), fabriquées par `make` dans un conteneur.

**Pour les enseignants**
- Un espace enseignant dans le jeu (bouton 🎓) : un guide et une fiche par mission, pour le CM2 et la sixième, en français et en anglais.
- Chaque fiche propose une expérience à faire en classe, des questions pour la mise en commun et une trace écrite. Elle s'imprime ou s'enregistre en PDF.
- Les fiches sont de simples fichiers texte dans `fiches/`, faciles à modifier.

**Le dépôt**
- Le site publié est dans `docs/`, les sources dans `sources/`.
- La version 1.0 n'est plus en ligne : elle reste disponible avec le tag [`1.0`](https://github.com/Hagrou/education-goutte-a-goutte/tree/1.0).

## 1.0

Première version : un jeu complet sur une seule page, vue de dessus et en 3D isométrique, avec dix missions, un bac à sable, un tutoriel, des vues de la carte (terrain, place pour la pluie, nappe, vitesse, qualité) et la page « Jeu ou réalité ? ». Voir le [README de la 1.0](https://github.com/Hagrou/education-goutte-a-goutte/blob/1.0/README.md).

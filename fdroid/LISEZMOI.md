# Publier sur F-Droid

`merge-request.md` est le texte à envoyer avec la première demande.

`io.github.hagrou.goutteagoutte.yml` est la recette que F-Droid suit pour compiler l'appli autonome (`app/`) à partir des sources. Le fichier qui fait foi est celui du dépôt [fdroiddata](https://gitlab.com/fdroid/fdroiddata), dans `metadata/`. Celui-ci en est une copie : si les relecteurs de F-Droid le modifient, reporter leurs changements ici.

Les textes et les captures de la fiche (titre, descriptions, nouveautés) ne sont pas dans la recette. F-Droid les lit dans `fastlane/metadata/android/`, au commit du tag.

## Première publication

À faire une seule fois.

**Pas avant le 15 juin 2027.** F-Droid demande que l'appli soit maintenue publiquement depuis au moins 6 mois, et le dépôt date du 15 décembre 2026. D'ici là, continuer à publier des versions (tags `vX.Y.Z`) : c'est ce que les relecteurs regarderont.

**Avant d'envoyer, choisir pour la signature.** Sans compilation reproductible, F-Droid signe l'appli avec sa propre clé, et **on ne peut plus changer d'avis ensuite**. Avec une compilation reproductible, F-Droid vérifie que son APK est identique à celui de la *Release* GitHub, puis distribue celui-ci, avec votre signature : on peut alors passer de GitHub ou d'IzzyOnDroid à F-Droid sans désinstaller. Cela demande de publier l'APK signé dans les *Releases* GitHub et d'ajouter `Binaries:` et `AllowedAPKSigningKeys:` à la recette, et surtout que deux compilations donnent exactement le même APK, ce qui n'est pas encore vérifié (minification R8, profils de démarrage). Le texte de merge request prévoit pour l'instant la signature par F-Droid : l'adapter si le choix change.

1. Mettre à jour la recette si une version plus récente que 2.0.0 est sortie : `versionName`, `versionCode`, `CurrentVersion`, `CurrentVersionCode`, et `commit` avec le **hash complet** du commit du tag (`git rev-parse vX.Y.Z^{commit}`), jamais le nom du tag. La rejouer avec les commandes de la dernière section.
2. Créer un compte sur GitLab.com, puis faire une copie (*fork*) publique de `gitlab.com/fdroid/fdroiddata`.
3. Dans cette copie, sur une nouvelle branche (non protégée), ajouter `metadata/io.github.hagrou.goutteagoutte.yml` (une copie du fichier de ce dossier), et rien d'autre.
4. Pousser la branche. Le pipeline de GitLab lance `fdroid lint` et un essai de compilation : attendre qu'il passe au vert. Si GitLab demande un numéro de téléphone ou une carte bancaire, ne rien donner : le signaler dans la merge request, les relecteurs lanceront le pipeline.
5. Ouvrir une *merge request* vers `fdroid/fdroiddata`, avec le titre « New app: Goutte à goutte (Drop by Drop) » et le texte de `merge-request.md`, à relire et à cocher pour de vrai.
6. Répondre aux relecteurs dans la merge request. Ils peuvent demander des retouches (étape `sudo`, version de Node…) : les faire dans la branche de la copie, sans *rebase* s'il n'y a pas de conflit.

Une fois la demande acceptée, l'appli arrive sur F-Droid quelques jours plus tard. F-Droid la signe avec sa propre clé : on ne peut pas passer d'un APK installé à la main ou du Play Store à la version F-Droid sans désinstaller, et la désinstallation efface la progression.

## À chaque nouvelle version

F-Droid suit les tags de la forme `vX.Y.Z` et lit la version dans le `Makefile`, au commit du tag. Il n'y a rien à envoyer à fdroiddata.

1. Dans le `Makefile`, changer les valeurs par défaut `VERSION ?=` (par exemple `2.0.1`) et `BUILD ?=` (le nombre au-dessus du précédent). Passer `make VERSION=… BUILD=…` en ligne de commande ne suffit pas : F-Droid ne lit que le fichier.
2. Écrire les nouveautés dans `fastlane/metadata/android/fr-FR/changelogs/<BUILD>.txt` et `en-US/changelogs/<BUILD>.txt`, 500 caractères au plus.
3. Mettre à jour `CHANGELOG.md`.
4. Commiter, puis poser le tag et le pousser :
   ```
   git tag -a v2.0.1 -m "Version 2.0.1 (BUILD 2)"
   git push origin main v2.0.1
   ```
5. F-Droid voit le tag de lui-même, en général en un ou deux jours, et compile la nouvelle version quelques jours après.

Le même tag sert aux autres canaux : `make apk` pour une *Release* GitHub (et IzzyOnDroid), `make aab` pour le Play Store.

## Quand modifier la recette

- **Version de Node.** La recette télécharge Node 24.24.0 et vérifie son empreinte, parce que Capacitor 9 demande Node 24 et que le serveur de F-Droid ne l'a pas. Si Capacitor finit par demander un Node plus récent : prendre l'empreinte de `node-vXX.Y.Z-linux-x64.tar.xz` dans `https://nodejs.org/dist/vXX.Y.Z/SHASUMS256.txt` et changer l'adresse et l'empreinte dans la recette.
- **Façon de fabriquer l'appli.** Si on change la cible `sync` du `Makefile` (fichiers copiés dans `app/www`, commandes Capacitor…), reporter le même changement dans l'étape `build:` de la recette.

Dans ces deux cas, modifier la recette ici et dans fdroiddata : une merge request qui ne touche que ce fichier.

## Vérifier la recette avant de l'envoyer

Ces commandes ne demandent que Podman : rien n'est installé sur la machine. `$W` est un dossier de travail jetable.

**Contrôle du fichier** (`fdroid lint`, avec la vraie configuration de fdroiddata), puis **détection de la version** (`fdroid checkupdates`, qui doit afficher `UpdateCheckData found version …`) :

```
W=$(mktemp -d); cp fdroid/io.github.hagrou.goutteagoutte.yml "$W"/
podman run --rm -v "$W":/w:Z -w /w docker.io/library/python:3.13-slim bash -c '
  apt-get -qq update >/dev/null 2>&1 && apt-get -qq install -y git >/dev/null 2>&1
  pip -q install fdroidserver >/dev/null 2>&1
  git clone -q --depth 1 --filter=blob:none --sparse https://gitlab.com/fdroid/fdroiddata.git fd
  cd fd && git sparse-checkout set config templates
  mkdir -p metadata && cp ../io.github.hagrou.goutteagoutte.yml metadata/
  : > config.yml && chmod 600 config.yml
  fdroid lint io.github.hagrou.goutteagoutte && echo "lint : OK"
  fdroid checkupdates -v --allow-dirty io.github.hagrou.goutteagoutte 2>&1 | grep "UpdateCheckData found"'
```

**Compilation à la façon de F-Droid**, sur un clone neuf du tag et sans clé de signature, dans le conteneur de build du projet (`make image` s'il n'existe pas encore) :

```
W=$(mktemp -d); git clone -q --branch v2.0.0 https://github.com/Hagrou/education-goutte-a-goutte.git "$W"
podman run --rm -v "$W":/src:Z -v goutte-gradle:/root/.gradle -w /src/app/android/app goutte-build bash -c '
  set -e
  (cd ../.. && npm ci --ignore-scripts)
  cd ../../.. && python3 sources/build.py
  mkdir -p app/www/en && cp docs/index.html app/www/index.html && cp docs/en/index.html app/www/en/index.html
  cd app && npx cap sync android
  printf "gagVersionCode=%s\ngagVersionName=%s\n" 1 2.0.0 >> android/gradle.properties
  cd android && GAG_SIGNING=/nonexistent ./gradlew --quiet assembleRelease
  ls app/build/outputs/apk/release/'
```

Remplacer `v2.0.0`, `1` et `2.0.0` par le tag, le `BUILD` et la version à tester. Le résultat attendu est `app-release-unsigned.apk`. Après `python3 sources/build.py`, `git -C "$W" status` ne doit montrer aucun changement dans `docs/` : c'est le signe que le `docs/` commité correspond bien aux sources.

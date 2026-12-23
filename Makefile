# Goutte à goutte : génère les pages web et les applis Android.
#
#   make            aide
#   make web        le jeu (docs/index.html et docs/en/index.html) depuis sources/, fiches/ et missions/ (python3 suffit)
#   make apk        appli autonome (Capacitor, jeu embarqué) : APK signé, à copier sur le téléphone
#   make aab        appli autonome : paquet pour le Play Store
#   make debug      appli autonome : APK de test (sans la clé de signature)
#   make twa        appli « web » (TWA) : ouvre la version en ligne du jeu ; APK + AAB
#   make all        web, apk, aab et twa
#   make icons      redessine icônes et écran de démarrage depuis docs/icon-512.png
#   make image      (re)construit le conteneur de build (fait tout seul la première fois)
#   make shell      ouvre un terminal dans le conteneur de build
#   make clean      efface dist/ et les compilations
#
# Versions : make VERSION=1.1.0 BUILD=2 apk   (BUILD doit augmenter à chaque envoi sur le Play Store)
# Les fichiers produits sont dans dist/. Tout l'outillage Android (JDK, SDK, Node, Capacitor, Bubblewrap)
# vit dans le conteneur décrit par container/Containerfile : rien n'est installé sur la machine.

VERSION ?= 2.0.1
BUILD   ?= 2

ENGINE ?= podman
IMAGE  ?= goutte-build
# clé de signature, hors dépôt : dossier monté en lecture seule au même chemin dans le conteneur,
# et fichier .properties (storeFile, storePassword, keyAlias, keyPassword) qui la décrit
KEYS    ?= $(HOME)/.android-keys
SIGNING ?= $(KEYS)/goutte-a-goutte.properties

DIST := dist
NAME := goutte-a-goutte-$(VERSION)
OUT  := app/android/app/build/outputs
ANDROID_TARGETS := apk aab debug twa icons

.PHONY: help web all image shell clean $(ANDROID_TARGETS)
.DEFAULT_GOAL := help

help:
	@sed -n '3,17p' Makefile | sed 's/^# \{0,1\}//'

# ---------- pages web (sur la machine) ----------
WEB := docs/index.html docs/en/index.html
web: $(WEB)
$(WEB) &: sources/build.py sources/sim.js sources/template.html sources/en.json sources/i18n.py sources/fiches.py sources/missions.py \
          $(wildcard fiches/*/*/*.md) $(wildcard missions/*/*.md)
	python3 sources/build.py

all: web apk aab twa

$(DIST):
	mkdir -p $@

ifndef IN_CONTAINER
# ---------- sur la machine : on relance la même cible dans le conteneur ----------
# label=disable : SELinux laisserait sinon le conteneur sans accès au dépôt (sans le réétiqueter)
# volumes goutte-gradle et goutte-npm : caches gardés d'une compilation à l'autre
RUN = $(ENGINE) run --rm --security-opt label=disable \
      -v "$(CURDIR)":/src -v "$(KEYS)":"$(KEYS)":ro \
      -v goutte-gradle:/root/.gradle -v goutte-npm:/root/.npm \
      $(IMAGE)

$(ANDROID_TARGETS): web | $(DIST)
	@$(ENGINE) image exists $(IMAGE) || $(MAKE) image
	$(RUN) make $@ IN_CONTAINER=1 VERSION=$(VERSION) BUILD=$(BUILD) SIGNING="$(SIGNING)"

image:
	$(ENGINE) build -t $(IMAGE) -f container/Containerfile container

shell:
	$(ENGINE) run --rm -it --security-opt label=disable -v "$(CURDIR)":/src -v "$(KEYS)":"$(KEYS)":ro \
	  -v goutte-gradle:/root/.gradle -v goutte-npm:/root/.npm $(IMAGE) bash

else
# ---------- dans le conteneur ----------
GRADLE = cd app/android && GAG_SIGNING="$(SIGNING)" ./gradlew --quiet -PgagVersionCode=$(BUILD) -PgagVersionName=$(VERSION)

signing-check:
	@test -f "$(SIGNING)" || { echo "Clé de signature introuvable : $(SIGNING) (voir README)"; exit 1; }
.PHONY: signing-check sync

app/node_modules: app/package.json app/package-lock.json
	cd app && npm ci
	@touch $@

# le jeu tient en un seul fichier par langue : ce sont eux qu'on embarque
sync: docs/index.html docs/en/index.html app/node_modules
	mkdir -p app/www/en && cp docs/index.html app/www/index.html && cp docs/en/index.html app/www/en/index.html
	cd app && npx cap sync android

apk: signing-check sync | $(DIST)
	$(GRADLE) assembleRelease
	cp $(OUT)/apk/release/app-release.apk $(DIST)/$(NAME).apk
	@echo "→ $(DIST)/$(NAME).apk"

aab: signing-check sync | $(DIST)
	$(GRADLE) bundleRelease
	cp $(OUT)/bundle/release/app-release.aab $(DIST)/$(NAME).aab
	@echo "→ $(DIST)/$(NAME).aab"

debug: sync | $(DIST)
	$(GRADLE) assembleDebug
	cp $(OUT)/apk/debug/app-debug.apk $(DIST)/$(NAME)-debug.apk
	@echo "→ $(DIST)/$(NAME)-debug.apk"

icons:
	python3 app/icons.py

# Bubblewrap télécharge les icônes : un petit serveur local sert docs/ le temps de la génération
twa: signing-check docs/index.html | $(DIST)
	python3 -c "import json;p='twa/twa-manifest.json';d=json.load(open(p));d['appVersionName']='$(VERSION)';d['appVersionCode']=$(BUILD);open(p,'w').write(json.dumps(d,indent=2,ensure_ascii=False)+'\n')"
	python3 -m http.server 8765 --bind 127.0.0.1 --directory docs >/dev/null 2>&1 & srv=$$!; sleep 1; \
	(cd twa && bubblewrap update --skipVersionUpgrade </dev/null); s=$$?; kill $$srv; exit $$s
	@echo "cd twa && bubblewrap build   (mots de passe lus dans $(SIGNING), non affichés)"
	@sp=$$(sed -n 's/^storePassword=//p' "$(SIGNING)"); kp=$$(sed -n 's/^keyPassword=//p' "$(SIGNING)"); \
	  cd twa && BUBBLEWRAP_KEYSTORE_PASSWORD="$$sp" BUBBLEWRAP_KEY_PASSWORD="$$kp" bubblewrap build --skipPwaValidation </dev/null
	cp twa/app-release-signed.apk $(DIST)/$(NAME)-web.apk
	cp twa/app-release-bundle.aab $(DIST)/$(NAME)-web.aab
	@echo "→ $(DIST)/$(NAME)-web.apk et .aab"
endif

clean:
	rm -rf $(DIST) app/www app/node_modules app/android/app/build app/android/build app/android/.gradle
	cd twa && find . -mindepth 1 -maxdepth 1 ! -name .gitignore ! -name twa-manifest.json ! -name assetlinks.json -exec rm -rf {} +

![Drop by Drop: game banner](fastlane/metadata/android/en-US/images/featureGraphic.png)

# Drop by Drop

*A valley, way too much rain, and you in the middle: a game about the path of water.*

**[▶ Play online](https://hagrou.github.io/education-goutte-a-goutte/en/)**: in your browser, on a computer, tablet or phone, nothing to install.

🇫🇷 *Version française : [jouer en ligne](https://hagrou.github.io/education-goutte-a-goutte/) · [README en français](README.md)*

Drop by Drop is a serious game for understanding the water cycle and what is at stake. You shape a valley (forests, meadows, hedges, houses, wetlands, dams, pumps…), then the rain falls, and you see what each choice changes: floods, the river in summer, groundwater, water quality, and even the rain itself.

![The mission 1 valley, getting ready](captures/jeu.png "Drop by Drop")

**Audience**: from age 9, from primary school to the end of secondary school, and anyone curious. Teacher's notes support using the game in class, from age 9 to 18.

> **A teaching tool, not a scientific tool.** Drop by Drop helps people understand how water moves through a landscape and discuss land-use choices. Its figures are orders of magnitude for an imaginary valley, with no measured data and no calibration: they predict nothing about a real watershed and must not be used as a numerical argument for or against a project. The [Limitations](#limitations) section details the differences from a real hydrological simulation.

## Playing

**Online**: [https://hagrou.github.io/education-goutte-a-goutte/en/](https://hagrou.github.io/education-goutte-a-goutte/en/), in a recent browser (Chrome, Firefox, Safari, Edge). The game is in English and French: the 🇬🇧 / 🇫🇷 button on the title screen switches language, and the choice is remembered. Without a choice, the browser's language decides.

**On a computer**: with the mouse. Left click to paint, right click or Shift + click to rotate the valley, scroll wheel to zoom.

**On a phone or tablet**: the game installs as an app, from the browser, without going through an app store.
- Android (Chrome, Edge, Samsung Internet): “📲 Install the app” button on the title screen, or menu ⋮ → “Install app”.
- iPhone and iPad (Safari): Share button → “Add to Home Screen”.
- The 💧 icon appears with your other apps. The game opens full screen, in landscape, and then works offline.
- With your fingers: one finger paints; two fingers pinch to zoom, slide to move the valley and twist to rotate it. The ⟲ ⟳ ＋ － buttons do the same; with ✋, one finger moves the map instead of painting, and 🎯 recentres the view.

**Offline, without installing**: download `docs/en/index.html` (or `docs/index.html` for French) and open it in a browser. The whole game fits in that file, font included.

**No data is collected**: no account, no ads. Completed missions and badges stay in the device's browser.

## What you do

Each mission sets a problem: a flood threatening the town, a river running dry in summer, polluted tap water… You shape the valley with a budget of coins, then start the weather. Each goal is compared with what would happen **“without you”**, on the same land with the same rain. You can try again as often as you like. The “💡 Hint” button gives tips, then offers a solution that works.

| Mission | The problem | What you discover |
|---|---|---|
| 1 · The Deluge ⛈️ | A storm on cleared hills | Soil drinks the rain; a bare slope lets it run off |
| 2 · The Water Race 🏎️ | Ditches everywhere, a straightened river | Slowing water down lowers the flood, but slowed-down water piles up |
| 3 · Save the Bakery 🥖 | 60 houses to build | Concrete doesn't drink water; you can make up for it elsewhere |
| 4 · Soaked Soil 💦 | A storm after 30 hours of rain | A full sponge can't drink any more: you need to store water |
| 5 · Operation Clean Water 🚰 | Fields pollute the tap water | A strip of plants along the river filters the water |
| 6 · Heatwave 🥵 | 26 days without rain | The summer river is winter rain kept in the groundwater |
| 7 · Sharing the Water 🌽 | Thirsty fields | Pumping groundwater means taking from the river |
| 8 · Where Does Rain Come From? ☁️ | 45 hot days, no forecast | Plants send water back to the sky |
| 9 · 3 Rough Years 🏜️ | Three increasingly dry years | Store water or help the land keep it: it's the mix that holds |
| 10 · The Grand Finale 🏆 | A whole year, every problem at once | Every development has two sides; the same water must be shared |
| Bonus · The Great Wreckage 😈 | A perfect valley… to destroy | What protects a valley, by breaking it |
| Bonus · Storm Alert ⏱️ | The flood arrives right away | In an emergency you limit the damage; to avoid floods, you must act beforehand |

There are also stars, 20 badges to earn and share, villagers who comment on your choices… and a secret level.

## For teachers

The **🎓 Teachers** button on the title screen opens a corner with notes for four levels, each linked to the French curriculum:
- **ages 9-12**: a guide and a note for each mission, in science;
- **ages 12-15**: biology, physics and chemistry, and geography (hazard, vulnerability, risk; water resources; changes of state);
- **ages 15-16**: geography (societies facing risks, water as an essential resource) and biology (agrosystems, soils);
- **ages 16-18**: ecosystem services, the game as a numerical model, climate, and geopolitics.

Each guide links the missions to the curriculum's key ideas and vocabulary. Each note offers:
- a simple experiment to do in class;
- what to watch during the game, and the most common mistakes;
- questions for the class discussion, with expected answers;
- misconceptions to discuss, real-life examples and a written summary.

The notes can be printed or saved as PDF. The “▶ Start the mission” button opens the mission directly, and a checkbox unlocks every mission for the session. The address [`…/en/#prof`](https://hagrou.github.io/education-goutte-a-goutte/en/#prof) opens the teachers' corner directly, and [`…/en/#prof-seconde`](https://hagrou.github.io/education-goutte-a-goutte/en/#prof-seconde) one level.

The notes are plain text files in [`fiches/`](fiches/) (`en/` for English): anyone can adapt them (see [`fiches/LISEZMOI.md`](fiches/LISEZMOI.md), in French).

## The model

The simulation runs in 10-minute steps on a grid of 44 × 28 land tiles, 250 m across. Each tile holds three water stores, in millimetres: surface water, soil water and groundwater.

At each step, in order:

1. **Rain.** Uniform over the catchment.
2. **Infiltration.** Surface water enters the soil at a rate that depends on land cover and falls as the soil fills up. Whatever exceeds it stays on the surface.
3. **Drainage from soil to groundwater**, once the soil is more than half full.
4. **Evaporation and transpiration.** Surface water evaporates; plants draw on the soil according to their coefficient and the available moisture.
5. **Pumping**, if there are pumps: surface water first, then groundwater.
6. **Groundwater.** It flows slowly towards low points. The riverbed drains it: that is what keeps the river flowing without rain.
7. **Surface flow.** Water moves to lower neighbouring tiles, at a speed given by Manning's formula (roughness, slope, water depth). Four sub-steps per time step.
8. **Quality.** Runoff produced on a tile picks up a load depending on land cover, travels with the water, and sheds it when it soaks in or passes through vegetation.
9. **Harvest.** Each cropped tile yields a share. A hedge in the field takes away a tenth, but each field next to a hedge gains 5 % (8 % if it touches two or more); a field left under water loses up to 60 % (after one day), a thirsty field up to 70 % (after ten days).
10. **Living soil and hedges.** A crop on living soil infiltrates 8 mm/h more and holds 20 mm more water; a field next to a hedge evaporates 10 % less (windbreak effect). These are cautious assumptions.
11. **Reservoir**, if there is one: a store shared by all reservoir tiles, which receives direct rain, evaporates, fills by pumping the groundwater around it during the filling season as long as the catchment's mean groundwater is above 50 % of capacity, then irrigates nearby crops.
12. **Atmosphere**, in a closed loop (mission 8): it receives evaporation from the sea and half of that from the land; it rains when it reaches 30 mm.

### Parameters by land cover

| Land cover | Max infiltration (mm/h) | Soil store (mm) | Roughness n | Transpiration | Runoff load | Retention per step |
|---|---|---|---|---|---|---|
| Forest | 40 | 200 | 0.40 | × 1.0 | 2 | 3 % |
| Meadow | 25 | 150 | 0.15 | × 0.8 | 5 | 3 % |
| Crops | 12 | 130 | 0.08 | × 0.9 | 100 | 0 |
| Bare soil | 4 | 100 | 0.04 | × 0.3 | 60 | 0 |
| Town | 1 | 30 | 0.015 | × 0.1 | 40 | 0 |
| Wetland | 15 | 250 | 0.50 | × 1.1 | 0 | 8 % |

Other settings: riverbed n = 0.04 (0.12 with meanders, 0.02 when straightened); hedge n ≥ 0.35 and 4 % pollution retention; groundwater at most 600 mm, 15 m deep when empty; town flooded above 150 mm of water; crop short of water below 25 % of its store.

These values are orders of magnitude chosen so that the mechanisms show on screen. They are not calibrated on any real site.

## Limitations

The game is a mock-up. Compared with a real hydrological study, it has no measured data and no calibration against observed flows and groundwater levels; it shortens seasons to a few days; its 250 m tiles do not represent the real riverbed; its groundwater is a uniform, fast-reacting layer; its soils, crops, structures and water quality are greatly simplified; it gives a single answer, with no margin of error. Real tools range from lumped models with a few reservoirs ([GR4J](https://webgr.inrae.fr/outils/modeles-hydrologiques/modele-hydrologique-journalier-gr4j), from INRAE) to agricultural catchment models ([SWAT](https://swat.tamu.edu/)) and physically based models coupled with groundwater models ([MIKE SHE](https://www.dhigroup.com/technologies/mikepoweredbydhi/mike-she), [ParFlow](https://parflow.org/), [MODFLOW](https://www.usgs.gov/software/modflow-6-usgs-modular-hydrologic-model) from the USGS, [MARTHE](https://www.brgm.fr/fr/logiciel/marthe-logiciel-modelisation-ecoulements-souterrains) from BRGM), always calibrated on measurements. On a real catchment, the game's numbers could be off by a factor of 2 or more.

What the game simplifies to the point of possibly misleading:

- **Dams** come in three kinds: solid (it holds everything back until it overflows), with a hole at the bottom that lets the river through (mission 10), or with a valve that releases water in summer (mission 9). You cannot operate a valve during play.
- **Groundwater** reacts within a few weeks. Real groundwater is often much slower.
- **Forest versus meadow.** In missions 6 and 8, meadow does better than forest for the same budget, because it costs three times less. This is an effect of the settings, not a general rule.
- **Pollution** is an index with no real unit: the “mg/L” are game values. Nitrates seeping down to the groundwater are not simulated.
- **Rain recycling** is exaggerated. Half of the land's evaporation falls back on the spot, which is plausible for a large region, not for an 11 km catchment: that is why mission 8 asks players to imagine a large region.
- **Rain** falls the same everywhere.
- **Mission 9** compares approaches whose real effects depend heavily on soils, aquifers and crops. The gains from living soil and the windbreak effect are assumptions; water sobriety is represented only by plots returned to meadow. The reservoir is simplified: shortened seasons, approximate evaporation and stored-water quality. The game gives orders of magnitude for a fictional case, not an opinion on real projects, whose assessment is debated.

What the game does not show at all: the town's drinking water and wastewater, erosion and silting, rain interception by foliage, snow, the living environments that minimum flow protects, and climate change.

## Building the game

The published game is in `docs/`, generated from `sources/`, `fiches/` and `missions/`:

```
make web        # or: python3 sources/build.py
```

Only Python 3 is needed. After changing the French text in `sources/template.html`, `python3 sources/i18n.py todo` lists new or changed texts, to translate in `sources/en.json` (`en` field). Until a text is translated, the English version shows it in French, and `build.py` reports it. The mission texts (title, briefing, “Remember”, hints, solution) are not in `template.html` but in `missions/`: one file per mission and per language (see [`missions/LISEZMOI.md`](missions/LISEZMOI.md), in French).

The engine test benches (`sources/test.js`, `soltest.js`, `mdtest.js`, `bilan.js`) need Node.js, available in the build container: `make shell`, then `cd sources && node soltest.js`.

**Android apps**: `make apk` (APK to install by hand), `make aab` (Play Store bundle), `make twa` (app that opens the website), `make all` for everything; files land in `dist/`. Only Podman is needed (or Docker, with `make ENGINE=docker …`): all the tooling lives in a container, built on first run. Signing uses a key kept outside the repository, described by `~/.android-keys/goutte-a-goutte.properties` (`storeFile`, `storePassword`, `keyAlias`, `keyPassword`); `make debug` builds an unsigned test APK. For each published update: `make VERSION=2.0.1 BUILD=2 aab` (`BUILD` must always increase).

**App stores**: the privacy policy, required by the Play Store, is published at [`…/en/confidentialite.html`](https://hagrou.github.io/education-goutte-a-goutte/en/confidentialite.html) (French: [`…/confidentialite.html`](https://hagrou.github.io/education-goutte-a-goutte/confidentialite.html)); it comes from `sources/confidentialite/`. The texts and screenshots for the F-Droid and IzzyOnDroid listings are in `fastlane/metadata/android/`: for each release, add `changelogs/<BUILD>.txt` in English and French, then push a Git tag (`v2.0.1`). F-Droid reads the version from the `Makefile` defaults (`VERSION ?=`, `BUILD ?=`) at the tagged commit: change and commit them before tagging. The F-Droid build recipe, to submit to the [fdroiddata](https://gitlab.com/fdroid/fdroiddata) repository under `metadata/`, is in `fdroid/`.

## Files

| File | Role |
|---|---|
| `docs/` | The site published by GitHub Pages: the game in French (`index.html`) and English (`en/index.html`), the app manifest, the service worker and the icons. Everything in it is generated by `make web` |
| `sources/sim.js` | Simulation engine and mission settings |
| `sources/template.html` | The game: interface, 3D rendering, missions, villagers, badges, sound, teachers' corner |
| `sources/en.json`, `sources/i18n.py` | English translation, text by text, and the tool that keeps it up to date |
| `sources/confidentialite/` | Privacy policy (Markdown), in French and English |
| `sources/fiches.py` | Converts the teacher's notes to HTML for the game |
| `sources/missions.py` | Reads the mission texts for the game |
| `sources/build.py` | Assembles everything into one file per language, in `docs/` |
| `sources/icon.py` | Draws the app icon |
| `sources/banniere.py` | Draws the 1024 × 500 app store banner, in French and English (`fastlane/…/images/featureGraphic.png`) |
| `sources/fonts/` | Embedded Fredoka font (SIL OFL licence, see `OFL.txt`) |
| `sources/test.js`, `soltest.js`, `mdtest.js`, `bilan.js` | Off-screen test benches: strategies per mission, solutions, mission 9, mass balance |
| `fiches/` | Teacher's notes in Markdown, in French (`fr/`) and English (`en/`) |
| `missions/` | Mission texts in Markdown (title, briefing, “Remember”, hints, solution), in French (`fr/`) and English (`en/`) |
| `fastlane/metadata/android/` | App listing for F-Droid and IzzyOnDroid: title, descriptions, per-version changes, icon, banner, screenshots. Texts and images also serve for the Play Store |
| `fdroid/` | F-Droid build recipe (reference copy of the file submitted to fdroiddata), inclusion request text (`merge-request.md`) and publishing steps (`LISEZMOI.md`, in French) |
| `captures/` | Screenshots for this document |
| `app/` | Standalone Android app (Capacitor): the game is embedded in it |
| `twa/` | “Web” Android app (TWA, Bubblewrap): it opens the website |
| `container/Containerfile` | Build container (JDK, Android SDK, Node, Capacitor, Bubblewrap) |
| `Makefile` | Builds the game and the apps (`make` for help) |
| `CHANGELOG.md` | Version history (in French) |

## Versions

The current version is **2.0**: see the [version history](CHANGELOG.md) (in French). Version 1.0, with its original interface, sandbox and detailed account of how it was built, remains available under the [`1.0`](https://github.com/Hagrou/education-goutte-a-goutte/tree/1.0) tag.

## Supporting the project

Drop by Drop is free, with no ads and no data collection. If you find the game useful, in class or elsewhere, you can support its development:

- [GitHub Sponsors](https://github.com/sponsors/Hagrou)
- [Liberapay](https://liberapay.com/Hagrou)

## Licence

- **Code** (HTML, CSS, JavaScript, Python): MIT licence, see [`LICENSE`](LICENSE). You may reuse, modify and redistribute it freely, including in a commercial project, as long as you keep the author's notice.
- **Educational content** (mission texts, villagers' lines, teacher's notes, documentation): [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) licence, see [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md). You may share and adapt it, provided you credit the author.

Example credit: *Based on “Goutte à goutte” (Drop by Drop) by Hagrou / Philippe BOINOT, licensed under CC BY 4.0.*

This game was designed and developed with the help of an AI (Claude, by Anthropic): ideas, teaching choices, tests and fixes came out of a dialogue between the author and the AI.

<!--
Texte de la merge request à ouvrir sur gitlab.com/fdroid/fdroiddata (voir LISEZMOI.md).
Titre : New app: Goutte à goutte (Drop by Drop)
Copier tout ce qui suit la ligne « COPIER À PARTIR D'ICI ». Avant l'envoi :
- vérifier les cases : chacune doit être vraie le jour de l'envoi ;
- reprendre la décision sur les compilations reproductibles (LISEZMOI.md) et adapter la case et sa note ;
- remplacer le hash du commit et la version si une version plus récente est sortie.
COPIER À PARTIR D'ICI
-->

## Abstract for new app inclusion

### Please introduce the functions and usage of your app in summary, and also attach some screenshots.

**Goutte à goutte** (*Drop by Drop* in English) is a serious game about the water cycle, for children from age 9, their teachers and curious adults. It is available in French and English.

The player shapes a small 3D low-poly valley (forests, meadows, hedges, houses, wetlands, dams, pumps…) on a coin budget, then starts the weather. A simple hydrological model runs on a grid (surface water, soil water, groundwater, river flow, evapotranspiration, water quality) and shows what each choice changes: floods in town, the river in summer, the water table, tap water quality, and even local rainfall. Every goal is compared with what would happen "without you", on the same land with the same rain.

- 10 missions and 2 bonus missions, from a flash flood to three years of drought, plus a secret level
- Step-by-step hints, then a working solution if the player is stuck
- Stars and 20 badges, with a badge card that can be shared through the Android share menu
- A teacher area inside the game with lesson sheets for four school levels, from age 9 to 18, linked to the French curriculum (classroom experiment, discussion questions, summary), printable
- Works fully offline: the whole game is embedded in the APK; touch controls, landscape mode

| | | |
|---|---|---|
| ![Valley](https://raw.githubusercontent.com/Hagrou/education-goutte-a-goutte/main/fastlane/metadata/android/en-US/images/phoneScreenshots/1.png) | ![Rain](https://raw.githubusercontent.com/Hagrou/education-goutte-a-goutte/main/fastlane/metadata/android/en-US/images/phoneScreenshots/2.png) | ![Mission](https://raw.githubusercontent.com/Hagrou/education-goutte-a-goutte/main/fastlane/metadata/android/en-US/images/phoneScreenshots/3.png) |

The same game is also playable in the browser: https://hagrou.github.io/education-goutte-a-goutte/en/

### Please elaborate why you wrote this app. Please highlight the unique functions it provides over other similar apps in F-Droid.

I wrote it to help pupils understand how water moves through a landscape, and to give teachers a ready-to-use classroom tool. Instead of a quiz, it is a small simulation: players test land-use choices and see their consequences, including side effects (a dam that protects the town but dries the river downstream, pumping that lowers the river in summer…). The game states clearly that it is a teaching tool, not a scientific one: its figures are orders of magnitude for an imaginary valley.

What it offers:

- **No data collected**: no account, no ads, no analytics, no third-party library or service; progress stays on the device. Privacy policy: https://hagrou.github.io/education-goutte-a-goutte/en/confidentialite.html
- **Made for the classroom**: the teacher area and lesson sheets are part of the app, and the sheets are plain Markdown files in the repository that anyone can adapt.
- **Fully free**: code under MIT, teaching content under CC BY 4.0, embedded font under SIL OFL.

Technically, it is a Capacitor app: the game is a single HTML/JavaScript file per language, built from `sources/` with Python 3, then embedded by Capacitor. The recipe rebuilds that file from source, so the committed `docs/` output is not used.

## Checklist

### Policy

**Please check if the app meets all the policies before opening the MR**

* [x] The app complies with the [inclusion policy](https://f-droid.org/docs/Inclusion_Policy). **We require the app the be actively maintained for at least 6 month in public.** If the exceptions apply here, please declare that.
* [x] The original app author has been notified (and does not oppose the inclusion). If you are not the author, please paste the link of the reply from the author. *I am the author.*
* [x] The upstream app source code repo contains the app metadata in a [Fastlane](https://gitlab.com/snippets/1895688) or [Triple-T](https://gitlab.com/snippets/1901490) folder structure. The summary and description must be included and images, icon, and changelog should also be provided for better user experience. The `en-US` locale must be included. *`fastlane/metadata/android/` with `en-US` and `fr-FR`.*

### Docs

* [x] Please read [the guide](https://gitlab.com/fdroid/fdroiddata/-/blob/master/CONTRIBUTING.md) first if this is your first contribution.
* [x] Please make sure your metadata follows the best practice in [our templates](https://gitlab.com/fdroid/fdroiddata/tree/master/templates).
* [x] Please read the [Build Metadata Reference](https://f-droid.org/docs/Build_Metadata_Reference/) and make sure your metadata is valid.
* [x] Please read the [Quick Start Guide](https://f-droid.org/en/docs/Submitting_to_F-Droid_Quick_Start_Guide/).

### Merge Request Setup

* [x] The title of this merge request should follow "New app: app name" format.
* [x] Please make sure your fdroiddata fork is public and your branch is not protected. See <https://docs.gitlab.com/user/project/repository/branches/protected/>.
* [x] Please read [our Git guide](https://gitlab.com/fdroid/wiki/-/wikis/Tips-for-fdroiddata-contributors/Git-Usage) if you don't know how to rebase your branch. Don't rebase your branch if there is no conflict.
* [x] All related [fdroiddata](https://gitlab.com/fdroid/fdroiddata/issues) and [RFP issues](https://gitlab.com/fdroid/rfp/issues) have been referenced in this merge request *(none)*
* [x] Please only submit one app in one MR.

### Metadata

* [x] Metadata must be put in `metadata/<applicationId>.yml`.
* [x] Metadata must be a valid YAML file.
* [x] Metadata must use LF as line ending.
* [x] Don't add summary/description/changelog/images or anything that should be provided in upstream repo. Please check the Changes tab to make sure there is no other unrelated files added in the MR.
* [x] Releases are tagged and auto update is enabled unless there is a special reason. *Tags `vX.Y.Z`; version read from the `Makefile` defaults with `UpdateCheckData`.*
* [x] There is an issue tracker and contact info of the author so that we can report bugs and contact the author.
* [x] An AuthorName must be added. It doesn't need to be the real name.
* [x] External repos are added as git submodules instead of srclibs. You can update git submodules without opening an MR in this repo and the submodule is covered by our scanner. *No external repo. npm dependencies (Capacitor) are installed with `npm ci --ignore-scripts` in `init`, so they are scanned.*
* [ ] Enable [Reproducible Builds](https://f-droid.org/docs/Reproducible_Builds). We'll use your signature for improved security/reliability, also allowing users to switch between different channels. Do note that if you don't enable reproducible build then the apk will be signed with our key so you can't enable it later. If you can't enable this, please add the reasons here. *Not enabled for now: the upstream APK is not yet verified to be reproducible (R8 minification and baseline profiles). F-Droid signing is fine.*
* [x] Setup abi split if the APK is large and the splitted ones can be much smaller. *Not needed: no native code.*
* [x] Only the latest versions should be kept in the metadata before it's merged. If you update the metadata, please replace the old versions with the new ones.
* [x] Don't add any disabled versions in the metadata.
* [x] The `commit` field should be the full hash. Please don't use tag or branch in commit.
* [x] Choose exact categories from the [list](https://gitlab.com/fdroid/fdroiddata/-/blob/master/config/categories.yml). **Please avoid those wide categories if possible.** They'll be removed in the future. *Educational Game.*

### Pipeline

**Please check the pipelines and the reports.**

* [ ] All pipelines should pass.
* [ ] All warnings and errors in the Reports tab should be fixed or explained.
* [x] F-Droid CI runners are under GitLab's FOSS program, so there's no need for you to pay for any CI time. If Gitlab starts asking for phone numbers or credit cards don't submit anything, just leave a note in the MR so we know we need to trigger the CI.

---------------------

/label ~"New App"

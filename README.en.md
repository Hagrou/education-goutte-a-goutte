# Drop by Drop

*Understanding the water cycle by shaping a landscape*

**[▶ Play online](https://hagrou.github.io/goutte-a-goutte/en/)**: in your browser, nothing to install.

🇫🇷 *Version française : [jouer en ligne](https://hagrou.github.io/goutte-a-goutte/) · [README en français](README.md)*

A serious game for understanding the water cycle and what is at stake. The player shapes a watershed (forests, grassland, crops, town, dams, hedges, pumps) and watches what each choice changes for floods, the river in summer, groundwater, water quality and even the rain itself.

![Screenshot of the game](jeu.png "Screenshot")

**Audience**: everyone. No prior knowledge needed.

> **A teaching tool, not a scientific tool.** Drop by Drop helps people understand how water moves through a landscape and discuss land-use choices. Its figures are orders of magnitude for an imaginary valley, with no measured data and no calibration: they predict nothing about a real watershed and must not be used as a numerical argument for or against a project. The in-game “Game or reality?” page and the [Limitations](#limitations) section below detail the differences from a real hydrological simulation.

## Playing the game

**Online**: open [https://hagrou.github.io/goutte-a-goutte/en/](https://hagrou.github.io/goutte-a-goutte/en/) in a recent browser (Chrome, Firefox, Safari, Edge). There is nothing to install.

**In French**: [https://hagrou.github.io/goutte-a-goutte/](https://hagrou.github.io/goutte-a-goutte/) (« Goutte à goutte »). A button at the top right of the game switches between the two languages.

**Offline**: download `en/index.html` (or `index.html` for French), or the whole repository with “Code” → “Download ZIP”, and open it in a browser.

- The file is self-contained: the whole game fits in it.
- It works offline. Only the fonts are loaded from the internet; without a connection, the browser uses its default fonts.
- Completed missions are remembered in the browser on your device, nowhere else.
- It adapts to phones, but a mouse and a large screen are more comfortable for painting the map.

## How to play

The **☰** button at the top left opens the menu: the mission list with your progress, the sandbox, the terrain legend, “What the views show”, the tutorial and the “Game or reality?” page. The **“Game or reality?”** page explains that the goal is educational, what is solid in the model, and the notable differences from a real simulation: data, calibration, time, space, groundwater, soil and plants, water quality, structures, recycled rain, society and economy, uncertainty. When every mission is complete, a congratulations window sums up what the player has seen, once only.

At each start, a 14-page **tutorial** opens (a checkbox turns this off). The first six pages present the basics with a diagram each: the water cycle, soaking in or running off, the watershed, groundwater that keeps the river flowing in summer, reading the hydrograph. The next pages tour the screen, highlighting each area: the mission card, the tools, the 3D map, the legend, starting the simulation, the views. The “Tutorial” button brings it back at any time.

The screen shows a valley 11 km by 7 km, divided into 250 m tiles, sloping down to the sea.

The map is shown in **isometric 3D** by default: each terrain is drawn as it looks (trees, flowering grassland, furrows, stony ground, houses, reeds and ponds). With the “Probe” tool, drag to orbit around the terrain and change the tilt; scroll or pinch to zoom; right-click or Shift + drag to pan. The ⟲ ⟳ buttons rotate by an eighth of a turn. The relief is exaggerated to stay readable. The “Top” view, seen from above, remains available for painting tile by tile.

A mission always runs the same way:

1. **Read the issue** and the goals on the mission card.
2. **Shape the map**, within the budget. Every measure is available in every mission; the budget and the goals force you to choose.
3. **Run the simulation.** The set weather plays out; the map can no longer be changed.
4. **Read the verdict.** Each goal is compared with a “reference”: the same weather on the same terrain, with no changes at all. On success, a short text sums up what to remember.
5. **Try again** as often as you like. The curve from your previous attempt stays on screen for comparison.

If you get stuck, the **See the solution** button on the mission card gives a strategy that works, with an explanation of why it works and what would work less well. The “Apply this solution to the map” button places it directly; all that is left is to run the simulation to see it at work.

The **sandbox** gives you every tool with no budget and no goals, with a choice of weather (manual, temperate, dry, stormy, or closed cycle).

### Instruments

| Instrument | What it shows |
|---|---|
| Terrain legend | Window opened by the “Terrain legend” button next to the map, or from the menu: each terrain illustrated, with its characteristics compared |
| “Terrain & water” map | Land cover, relief, surface water, flooded town, crops short of water |
| “Room for rain” map | How much each tile can still absorb during a 2-hour storm: free space in the soil and infiltration speed. Red: the rain will run off; blue: it soaks in |
| “Groundwater” map | Depth of the groundwater below the surface |
| “Speed” map | Water speed tile by tile, with tracers carried by the current |
| “Quality” map | Pollution load of the water, and the location of the drinking water intake |
| Hydrograph | Rain and river flow where it reaches the sea, with the reference |
| Groundwater curve | Below the hydrograph: average filling of the groundwater, with the reference dotted |
| Water balance | Share of rain evaporated, gone to sea or stored; split between surface, soil and groundwater |
| Tile card | With the “Probe” tool, clicking a tile opens its card on the right: terrain type, characteristics and live state |
| Cycle diagram | In closed-cycle mode: atmosphere gauge and flows between sea, sky and land |

### Measures

| Tool | Main effect | Trade-off |
|---|---|---|
| Forest | Fast infiltration, slows runoff | Transpires a lot, expensive |
| Grassland | Good infiltration, cheap | Less effective than forest per tile |
| Crops | What you need to protect from drought | Compacted soil, source of pollution |
| Bare soil | None | Fast runoff, erosion |
| Town | What you need to protect from floods | Impervious, sends everything downstream |
| Wetland | Holds and cleans water | Heavy evaporation |
| Solid dam | Placed with one click in a valley, it orients itself across the flow, from one slope to the other, with a level crest (2, 4 or 6 m); the preview shows its line, the direction of the water and the flooded area. It holds everything until it overflows | Floods the land behind it, cuts off the river while filling, evaporates; refused if it does not rest on two slopes |
| Flood-control dam | Same placement, with a bottom outlet letting up to 30 m³/s through: the reservoir only fills during floods, then empties | Must be higher than a solid dam for the same flood; 10 credits more |
| Embankment (+2 m) | Raises painted tiles, for a levee along a bank | Sends water elsewhere |
| Dig (−2 m) | Collects runoff, can reach the groundwater | Evaporates |
| Hedges & meanders | Slow water without changing the soil | A slower river rises higher |
| Ditches & straightened bed | Speed water up (sandbox) | Concentrates the flood downstream |
| Living soil | On crops: cover crops, organic matter; the soil infiltrates better (+8 mm/h) and holds 20 mm more water | Modest effect in very dry summers; 1 credit per tile |
| Reservoir | Lined basin 5 m deep: one tile is 6.25 ha and about 310,000 m³. It fills by pumping groundwater during the filling season, as long as the groundwater is above a threshold, then irrigates crops within 6 tiles | Cut off from the soil, it does not recharge the groundwater; it evaporates, its water becomes concentrated and stagnates in the heat; 20 credits per tile |
| Pump | Irrigates crops within 3 tiles | Takes from the river or the groundwater |

## The ten missions

They are ordered to introduce one idea at a time.

| # | Mission | Concept | Set weather | Goals |
|---|---|---|---|---|
| 1 | First storm | Runoff and infiltration | 3 days, 80 mm storm | Flood peak −30%, 40% more rain infiltrated |
| 2 | The water race | Flow speed | 3 days, 100 mm storm | Peak −20%, flood delayed by 1 h, town dry, 95% of the harvest kept |
| 3 | The town grows | Soil sealing | 3 days, 100 mm storm | 60 more town tiles, town dry, peak +5% at most |
| 4 | When the soil is full | Flood on saturated soil | 4 days, 150 mm then a 110 mm storm | Town dry, peak −15% |
| 5 | What water carries | Water quality | 5 days, three rains | Pollution at sea −50%, peak at the intake −45%, 85% of crops kept |
| 6 | The river in summer | Groundwater and low flow | 34 days: rainy winter then dry summer | Summer flow +15% |
| 7 | Sharing water | Irrigation and minimum flow | Same | Crop water shortage −45%, 60% of summer flow kept, 90% of crops kept |
| 8 | Where rain comes from | The full loop of the cycle | 45 days, rain produced by evaporation | Land evaporation +12%, water shortage −40%, 90% of crops kept, no pumps |
| 9 | The dry years | Healthy water cycle or reservoirs? | 3 years of ever drier winters and very dry summers | Water shortage −25%, each summer at least 90% of the reference flow, final groundwater at least at the reference level, 90% of crops kept |
| 10 | One land, four seasons | Balancing it all | 34 days with a storm then a dry summer | Town dry, peak −15%, water shortage −40%, 50% of summer flow, 80% of crops |

What each mission aims to teach:

1. The same rain does not make the same flood: the soil decides how rain is split between infiltration and runoff, and where you replant matters.
2. For the same volume, the faster water flows, the more bunched up it arrives. Slowing it spreads the flood, but a slowed river rises higher, and each hedge takes a little land from the field.
3. Building moves water downstream. You can compensate, but not build just anywhere.
4. Infiltration has a limit. On saturated soil you need volume to hold back the flood, in the right place.
5. Water carries the mark of what it has crossed. A strip of vegetation between field and river protects a lot for little area.
6. The summer river is made of infiltrated winter rain.
7. River and groundwater are the same reservoir: pumping from one lowers the other.
8. Water is not lost, it cycles. A vegetated region sends part of its rain back to the sky.
9. Over several dry years, neither reservoirs alone (they fill poorly after dry winters and draw from the river) nor “healthy water cycle” measures alone (they preserve river and groundwater but give crops little relief in extreme summers) meet every goal; a sober mix does.
10. There is no miracle measure: everything depends on the same stock, from season to season and from upstream to downstream.

## The model

The simulation runs in 10-minute steps on a grid of 44 × 28 land tiles. Each tile holds three water stores, in millimetres: surface water, soil moisture and groundwater.

At each step, in order:

1. **Rain.** Uniform over the watershed.
2. **Infiltration.** Surface water enters the soil at a rate that depends on land cover and decreases as the soil fills. The excess stays on the surface.
3. **Drainage from soil to groundwater**, once the soil is more than half full.
4. **Evaporation and transpiration.** Surface water evaporates; plants draw from the soil according to their coefficient and the available moisture.
5. **Pumping**, if there are pumps: surface water first, then groundwater.
6. **Groundwater.** It flows slowly towards low points. The river bed drains it: this is what keeps the river flowing without rain.
7. **Surface flow.** Water moves to lower neighbouring tiles, at a speed given by Manning's formula (roughness, slope, water depth). Four sub-steps per time step.
8. **Quality.** Runoff produced on a tile picks up a load depending on land cover, travels with the water, and sheds it by infiltrating or crossing vegetation.
9. **Harvest.** Each cropped tile yields a share. A hedge in the field removes a tenth of it, but each field next to a hedge gains 5% (8% if it touches two or more hedges): shelter from the wind, protected soil, useful insects; a field left under water loses up to 60% (after one day), a thirsty field up to 70% (after ten days).
10. **Living soil and hedges.** Crops on living soil infiltrate 8 mm/h more and hold 20 mm more water; a field next to a hedge evaporates 10% less (windbreak effect). These are cautious assumptions.
11. **Reservoir**, if there is one: a store shared by all reservoir tiles, which receives direct rain, evaporates at 1.1 times potential evaporation, fills by pumping the surrounding groundwater during the filling season as long as the watershed's average groundwater (a reference piezometer) is above 50% of its capacity, then irrigates nearby crops. Pumped water starts with a load of 20 mg/L (index), which becomes concentrated as the water evaporates; the game also counts the days when water stored for more than 20 days sits in the heat.
12. **Atmosphere**, in closed-cycle mode: it receives the sea's evaporation and half of the land's; it rains when it reaches 30 mm.

### Parameters by land cover

| Land cover | Max infiltration (mm/h) | Soil store (mm) | Roughness n | Transpiration | Runoff load | Retention per step |
|---|---|---|---|---|---|---|
| Forest | 40 | 200 | 0.40 | × 1.0 | 2 | 3% |
| Grassland | 25 | 150 | 0.15 | × 0.8 | 5 | 3% |
| Crops | 12 | 130 | 0.08 | × 0.9 | 100 | 0 |
| Bare soil | 4 | 100 | 0.04 | × 0.3 | 60 | 0 |
| Town | 1 | 30 | 0.015 | × 0.1 | 40 | 0 |
| Wetland | 15 | 250 | 0.50 | × 1.1 | 0 | 8% |

Other settings: river bed n = 0.04 (0.12 with meanders, 0.02 straightened); hedge n ≥ 0.35 and 4% pollution retention; groundwater at most 600 mm, 15 m deep when empty; town flooded above 150 mm of water; crops short of water below 25% of their soil store.

These values are orders of magnitude chosen so that mechanisms show on screen. They are not calibrated on any real site.

## How it was made

The game was built step by step with an AI, from successive requests. It is an attempt at building a serious game in an educational setting.

1. **Prototype.** Initial request: a detailed game about the water cycle (storage, runoff, absorption, flow speed, evaporation), educational, seen from above like *Civilization*, with terrain the player can shape. First draft: tile map, simulation of the three stores, land-use tools, hydrograph, water balance and probe.
2. **Missions.** For a wide audience and to get the issues across, missions of increasing difficulty were added. Key choice: every goal is relative to a reference situation computed automatically, which makes the mission easy to understand (“30% better than doing nothing”) and robust to model settings.
3. **Engine overhaul.** Early tests showed that the initial model did not allow playable missions. Successive fixes:
   - 250 m tiles instead of 100 m, so the river has a credible depth;
   - a continuous river bed at the bottom of a V-shaped valley floor, so water concentrates instead of spreading;
   - a bed faster than the slopes, so upstream water arrives during the peak and a levee has an effect;
   - deeper, more responsive groundwater, drained by the bed, so the river flows in summer and responds to recharge and pumping;
   - slower soil drainage, so long rains really saturate the soils.
4. **Flow speed.** A Speed view with tracers, two measures that slow down or speed up water without touching the soil, and a dedicated mission. The flood delay is measured by the moment half of its volume has passed, because the time of the peak moves little in this model.
5. **Review of what was missing.** A review of what the game did not show. Two gaps were made priorities: water quality and closing the loop.
6. **Quality and closed loop.** A pollution load carried by water, a drinking water intake, an atmosphere that produces rain, and two missions.
7. **3D view and legend.** Terrain types were hard to tell apart on the flat map. An orientable isometric 3D view was added, drawn without any external library so the file stays self-contained, where each terrain is shown by recognisable objects, together with an illustrated legend comparing terrain characteristics.
8. **Every tool everywhere, and the harvest.** Every mission gives access to every measure. To keep the point of each mission, two goals were added where a shortcut became possible: mission 1 also asks to get more rain into the soil (otherwise a simple levee was enough), and mission 8 forbids pumps (it is about rain, not irrigation). A computed harvest makes visible the effect of hedges and floods on farming: a hedge takes a little land from the field but shelters its neighbours, so a few well-spread hedges increase the harvest while a plain covered in hedges reduces it. Mission 2 asks to keep 95% of it.
9. **Tutorial.** A built-in tutorial presents the basics with diagrams, then gives a guided tour of the screen.
10. **Oriented dams.** The first “levee” raised tiles one by one: you could not see which way the water came from, and the crest was not level. It was replaced by a Dam tool placed with one click, which works out the direction of the slope itself, bars the valley from one slope to the other and shows, before placing, the area that will be flooded. Raising tile by tile remains available as Embankment, for levees along a bank.
11. **Flood-control dam and solutions.** A flood-control dam was added, whose outlet lets normal flow through: in mission 10 it evaporates about fifteen times less water than a solid dam and keeps a better summer flow, but it must be higher to stop the same flood. Each mission now has a “Solution” button with an explained strategy, applicable in one click. The solutions were checked by computation, then played in a test browser: all of them complete their mission within budget.
12. **Making groundwater visible, and several dry years.** The groundwater deficit caused by pumping stayed invisible: a groundwater curve, compared with the reference, now appears below the hydrograph, and the water balance shows where the water pumped into reservoirs comes from. Filling a reservoir depends on a threshold on the watershed's average groundwater, and irrigation is capped at the soil's capacity: watering beyond it artificially recharged the groundwater. New mission “The dry years”, over three years, with slower groundwater that keeps a memory from one year to the next, to compare reservoirs and “healthy water cycle”; two agronomic effects were added for a fair comparison (living soil, windbreak effect of hedges).
13. **Game or reality, and end of game.** A page was added that states the educational goal of the game and lists its differences from a scientific simulation, pointed to from the first page of the tutorial. The model's mass balance was checked on this occasion: water is conserved to within 0.1%. A congratulations window was added for when every mission is complete.
14. **Side menu.** The missions no longer fit in the top bar. They moved into a ☰ menu that also groups progress, the sandbox, help and information about the terrain; the terrain legend and the explanation of the views became windows, freeing the space below the map.
15. **Mission card, solution and probe.** On large screens, the mission card has its own scrollbar, so it stays readable next to the map. The solution opens in a scrolling window, with the button to apply it. With the “Probe” tool, clicking a tile opens its card, docked on the right so the terrain stays visible: the terrain type and its characteristics, compared as in the legend, then the state of the tile, updated during the simulation. The probed tile is outlined in yellow; on phones, the card appears at the bottom of the screen.
16. **Room for rain.** The “Soil moisture” view coloured each tile by how full its own soil was: a forest and a town at 50% had the same colour, and the map stayed almost uniform. It was replaced by “Room for rain”, which shows in millimetres how much each tile can still absorb in 2 hours of storm. Tiles become comparable, and the view directly answers the question of the first missions: where will the next rain run off? The probe card gives the same value, and the “Probe” box in the right-hand panel was removed, replaced by this card.
17. **Controls below the map.** The controls that change how the map is displayed are grouped below it: choice of view (terrain, room for rain, groundwater, speed, quality), terrain legend, 3D or top view, rotation, zoom and recentring. Above remain the land-use tools, the brush and the simulation speed. On large screens, the map's height adjusts so these controls stay visible without scrolling the page.
18. **Test feedback.** The tutorial opens at every start, with a “Don't show at startup” checkbox. Choosing a measure after a simulation seemed to have no effect: the message asking to stop the simulation appeared below the map, out of sight. Now, choosing a measure stops the simulation and returns to preparation, with a message just below the tools. The probe card stays open when you switch to a measure, and follows the last tile painted. On large screens, “State of the land” and “Water balance since the start” form a third column, next to the mission card.

### How the missions were checked

- **By computation, off screen.** For each mission, the engine was run on the reference and on several strategies (about sixty in all). Thresholds were set so that doing nothing fails, at least one reasonable strategy succeeds, and naive strategies fail.
- **In a test browser.** The solutions of the ten missions were applied, then played to the verdict: all succeed. Several strategies that should fail were also played with the mouse (too little forest in mission 1, a single pump in mission 7).

Examples of results obtained by computation:

| Mission | Strategy | Result |
|---|---|---|
| 1 | Forest on 230 tiles at the bottom of the slopes | Peak from 126 to 49 m³/s: success |
| 1 | Forest on 230 tiles at the top of the slopes | Peak from 126 to 110 m³/s: failure |
| 2 | Hedges on two tiles on each side of the river | Peak from 121 to 71 m³/s, flood delayed by more than 2 h: success |
| 2 | Meanders in the river in front of the town only | Town flooded on 6 tiles instead of 3: failure |
| 4 | 4 m dam just upstream of the town (65 credits) | Peak from 136 to 104 m³/s, town dry: success |
| 4 | Embankment along the town | Peak at 125 m³/s, town still flooded: failure |
| 5 | Wetland on one tile on each side of the river | Pollution at sea from 99 to 35 tonnes: success |
| 5 | 85 grassland tiles in the middle of the plain | Pollution at sea from 99 to 89 tonnes: failure |
| 7 | 8 groundwater pumps 8 tiles from the river | Water shortage −53%, 65% of summer flow kept: success |
| 7 | 8 pumps in the river | 41% of summer flow kept: failure |
| 9 | Four reservoirs | Water shortage −47%, but first summer at 80% of the reference flow: failure |
| 9 | Living soils, hedges, grassland, wetlands | River and groundwater preserved, water shortage −7 to −16%: failure |
| 9 | 45 plots returned to grassland, 1 reservoir, 300 living soils, 30 hedges | Water shortage −31%, each summer ≥ 95%, groundwater at reference level: success |

## Limitations

The game is a mock-up. Compared with a real hydrological study, it has no measured data and no calibration on observed flows and groundwater levels; it shortens seasons to a few days; its 250 m tiles do not represent the real river bed; its groundwater is a single uniform, responsive layer; its soils, crops, structures and water quality are highly simplified; and it gives a single answer with no error margin. Real tools range from lumped models with a few stores ([GR4J](https://webgr.inrae.fr/outils/modeles-hydrologiques/modele-hydrologique-journalier-gr4j), from INRAE) to agricultural watershed models ([SWAT](https://swat.tamu.edu/)) and physically based models coupled with groundwater models ([MIKE SHE](https://www.dhigroup.com/technologies/mikepoweredbydhi/mike-she), [ParFlow](https://parflow.org/), [MODFLOW](https://www.usgs.gov/software/modflow-6-usgs-modular-hydrologic-model) from the USGS, [MARTHE](https://www.brgm.fr/fr/logiciel/marthe-logiciel-modelisation-ecoulements-souterrains) from BRGM), always calibrated on measurements. On a real watershed, the game's figures could be off by a factor of 2 or more.

Simplifications that could be misleading:

- **Dams** come in two kinds only: solid (holds everything until it overflows) or flood-control (fixed 30 m³/s outlet). There is no operable gate.
- **Groundwater** responds within weeks. Real groundwater is often much slower.
- **Forest versus grassland.** In missions 6 and 8, grassland beats forest for the same budget, because it costs three times less. This is an effect of the settings, not a general rule.
- **Pollution** is an index with no real unit: the “mg/L” and tonnes are game values. Nitrate leaching to groundwater is not simulated.
- **Rain recycling** is exaggerated. Half of the land's evaporation falls back on the spot, which is plausible for a large region, not for an 11 km watershed.
- **Rain** falls evenly everywhere.
- **Mission 9** compares approaches whose real effects depend heavily on soils, aquifers and crops. The gains from living soil (+20 mm) and the windbreak effect (−10%) are assumptions; sobriety is represented only by plots returned to grassland; there is no change of crops and no water saving at plot level. Groundwater is slower there than in the other missions.
- **Reservoirs** are simplified. Seasons are shortened: in reality water waits several months between filling and use, and cumulative evaporation can be higher than the game's 5 to 6%. The groundwater's load is fixed at 20 (index); algae are not simulated, only flagged by the number of days of stagnant warm water; the effects of reduced winter flow on ecosystems (wetlands, fish) are not computed. The game gives orders of magnitude on a fictional case, not an opinion on real projects, whose assessment is a matter of debate.

What the game does not show at all: the town's drinking water and wastewater, erosion and siltation, rain interception by foliage, snow, the ecosystems that minimum flow protects, multi-year droughts and climate change.

## Ideas for the future

- Have real players try it and adjust difficulty and instructions.
- Rebalance the cost of forest and grassland.
- Give dams a gate that can be opened or closed during the simulation.
- Add the town as a water user: drinking water, wastewater, treatment plant.
- Add a multi-year mission with a changing climate.

## Licence

- **Code** (HTML, CSS, JavaScript, Python): MIT licence, see [`LICENSE`](LICENSE). You may reuse, modify and redistribute it freely, including in a commercial project, as long as you keep the author's notice.
- **Educational content** (mission texts, tutorial, “Game or reality?” page, documentation): [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/), see [`LICENSE-CONTENT.md`](LICENSE-CONTENT.md). You may share and adapt it, provided you credit the author.

Example credit: *Based on “Drop by Drop” (« Goutte à goutte ») by [Votre nom], licensed under CC BY 4.0.*

This game was designed and developed with the help of an AI (Claude, by Anthropic): ideas, educational choices, tests and fixes came out of a dialogue between the author and the AI. The sources cited in the game remain the property of their authors.

## Files

| File | Role |
|---|---|
| `index.html` | The French game (« Goutte à goutte »), self-contained, to open in a browser; it is also the page published by GitHub Pages |
| `en/index.html` | The English version of the game (“Drop by Drop”) |
| `README.md` | This document, in French |
| `README.en.md` | This document |
| `LICENSE` | MIT licence for the code |
| `LICENSE-CONTENT.md` | CC BY 4.0 licence for the educational content |
| `sources/sim.js` | Simulation engine and mission definitions |
| `sources/template.html` | Interface: layout, 2D and 3D map, legend, panels, tools |
| `sources/en/sim.js`, `sources/en/template.html` | English version sources: same engine, translated texts |
| `sources/build.py` | Assembles `sim.js` and `template.html` into a single file |
| `sources/test.js` | Off-screen test bench: reference and strategies per mission |
| `sources/soltest.js` | Checks that each mission's solution succeeds within budget |
| `sources/mdtest.js` | Compares reservoirs, healthy water cycle and mixes over three years (mission 9) |
| `sources/bilan.js` | Checks that water is conserved (mass balance) over several missions |

To change the game: edit `sim.js` (model, missions, thresholds) or `template.html` (interface), run `node test.js` to check that the missions can still be won (`node test.js m1` for a single one), then `python3 build.py` to rebuild the game file. The test scripts run on the French engine; the English engine is identical apart from its texts, so any change to the engine or the missions must be made in both `sources/` and `sources/en/`. You need Node.js and Python 3; no other dependencies.

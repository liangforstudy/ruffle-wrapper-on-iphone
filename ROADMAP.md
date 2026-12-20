# Roadmap

## 13 More Days in Hell — Days 7–13 mod

The original game shipped six days ("Chapter I – The First Six Days") and ends with "to be continued". This mod, built on top of the v4 patch, adds:

| Day | Quest | Notes |
|---|---|---|
| 7 | A skull, a fire and a prisoner | Short level: a tutorial in disguise for what comes later (demon skull, eternal fire, prisoner + cell key, one red-key door) |
| 8 | Find the 5 demon skulls | |
| 9 | Light the 5 eternal fires | |
| 10 | Free the 6 prisoners | |
| 11 | Liberate 60 lost souls | |
| 12 | Gather the skulls and light the fires | **Normal last day.** Its portal goes to the ending. Two fake walls hide a yellow-key room and a yellow-locked secret portal |
| 13 | Skulls, fires and prisoners | **Secret, hard.** Only reachable through Day 12's secret portal. More enemies, faster, fewer potions |

Status: done and tested headlessly (every day loads, each day hands over to the next, both Day 12 exits work, Day 13 ends the game). Not yet play-tested by hand on iPhone. Quest and Guardian text is English only.

Available as a patch: [`patches/13-more-days-in-hell/days-7-13.bps`](patches/13-more-days-in-hell/days-7-13.bps), applied on top of v4 (the patcher offers it right after v4).

Next for this mod:
- Play-test on iPhone: difficulty, fake-wall look, performance.
- Translations for the new quest and Guardian lines (fr, es, pt, de).

## Planned: seeded random days (Days 8–11)

A New Game option where Days 8–11 are generated from a seed instead of using the fixed maps. The same seed always gives the same levels, so seeds can be shared.

How it would work:
- Port `tools/13mdih-days/gendays.py` to ActionScript inside the game. The engine already builds levels from data at run time (Days 7–13 are built from node strings), so a generator in AS3 can feed the same `createNode` calls directly.
- New Game screen gets a seed box (empty = fixed maps as now). The seed is stored in the save, so Continue rebuilds the same levels.
- Random quest per day, chosen from the seed: liberate N souls, find skulls, light fires, free prisoners, or a mix. The Guardian's lines and the quest title follow the chosen quest.
- Tunable settings (presets, maybe an "advanced" panel):
  - Rooms: count, size range, pillars, how often a link is a door (new zone) or an open corridor, number of locked doors.
  - Enemies: which types appear and their weights, spawn count, speed growth per day.
  - Weapons and loot: weapon drops, ammo, coins, potions, shops, checkpoints.
- Days 7, 12 and 13 stay hand-tuned so the tutorial and the secret ending still work.

Open questions:
- Show the seed on the pause screen so a run can be shared mid-game.
- Whether the secret exit can also appear on generated days (for example a rare hidden room).

## Testing tools

- `index.html?test=1&day=N`: dev builds start a New Game on day N. Test builds expose hooks on the player element (`rtState`, `rtGo`, `rtQuest`, `rtStats`).
- `tools/ruffle_test.py`: drives a SWF in headless Chrome with Ruffle (clicks, keys, screenshots, JS). Its docstring has the click path from launch to in-game.
- `tools/13mdih-days/`: the level generator and the scripts that turn its maps into game code (see the README there).

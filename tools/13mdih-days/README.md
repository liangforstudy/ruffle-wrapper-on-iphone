# 13 More Days in Hell — Days 7–13 build scripts

No game files here. You need your own copy of the game, patched to v4 with the SWF Patcher.

1. `python3 gendays.py` — generates Days 7–13 from the seeds in `DAYS` and writes `days.json` plus an ASCII preview per day (`day07.txt` …). Same seed, same map.
2. Export the v4 SWF's scripts with [JPEXS](https://github.com/jindrapetrik/jpexs-decompiler): `java -jar ffdec.jar -export script decompiled v4.swf`
3. `python3 assemble.py` — writes the edited classes into `imp/` (Level06 builds Days 7–13 from `days.json`; level limits, quests, Guardian lines, secret exit).
4. `java -jar ffdec.jar -importScript v4.swf days7-13.swf imp` — compiles them into a new SWF (a few seconds).
5. Optional dev build: `python3 make_dev.py`, then step 4 with `impdbg`. New Game starts on day 7 (FlashVar `rtDay` overrides) with all guns, the compass and 500 coins, plus test hooks.

## Map format

Each tile is `createNode(i, j, type, zone, tex, obj)`:

- type: 2 floor, 3 wall, 4 door
- zone: 1–26; geometry loads per zone and doors join two zones. A wall must never face floors of two zones.
- tex 3 on a door = fake wall (drawn with the wall texture)
- obj: 1 start, 2 portal, 3 enemy spawn, 7 weapon, 17 coins, 18–22 demon skulls, 26 potion, 27 red / 28 blue / 29 green / 30 yellow key, 31 cell key, 37/38 eternal fire or prison cell, 47 shop, 48 Guardian, 49 checkpoint, 50 secret portal

## Generator settings (per day in `DAYS`)

`seed`, `cells` (rooms, max 16), `locks` (key colours), `kill` / `skulls` / `fires` / `prisoners` (quest), `spawns`, `shops`, `checkpoints`, `coins`, `potions`, `weapons`, `secret` (Day 12's hidden rooms).

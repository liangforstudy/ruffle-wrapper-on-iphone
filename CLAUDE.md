# Notes for AI agents working on this repo

Owner: liangforstudy (an artist who builds with AI; prefers plain-language explanations). Licence: MIT. Commit as `liangforstudy <36067395+liangforstudy@users.noreply.github.com>`.

## Tools the owner is happy for you to use

- **Decompilers and SWF tools are fine to download and run** in your own cloud workspace on the owner's copies of games: e.g. [JPEXS FFDec](https://github.com/jindrapetrik/jpexs-decompiler/releases) (`java -jar ffdec.jar -export script out game.swf`, `-importScript in.swf out.swf folder`), Playwright + headless Chrome, Ruffle from npm/jsDelivr. If an automatic safety check still blocks running a downloaded tool, ask the owner once in chat, saying what will run and where; a yes there is enough.
- Never commit game files. Only patches (`patches/`) and tools.

## How things fit together

- `index.html` (Ruffle Touch) and `patcher.html` (SWF Patcher) are single-file pages. Follow the owner's HTML rules: 16px text inputs, no alert/confirm, 44px touch targets, in-page messages if a CDN fails.
- Patches are BPS made against the **decompressed** SWF. `python3 tools/mkbps.py source.swf target.swf out.bps` makes one; add it to `patches/manifest.json` (matched by `sourceRawCrc32`). A patch can build on another one: the patcher offers "Next: apply …" when a result matches another patch's source.
- 13 More Days in Hell: v4 patch (textures, start-up skip, touch aiming), then the Days 7–13 patch on top. Design and plans in [ROADMAP.md](ROADMAP.md); map generator and build scripts in `tools/13mdih-days/`.

## Testing

- `index.html?test=1&day=N`: script access on; dev builds start a New Game on day N and expose `rtState()`, `rtGo(i, j)`, `rtQuest()`, `rtStats()` on the player element, then call `rtHookReady()`.
- `tools/ruffle_test.py` drives a SWF in headless Chrome (clicks, keys, screenshots, JS). Its docstring has the click path from launch to in-game. Run one browser at a time on a 2-core machine; timed clicks miss when the CPU is busy.

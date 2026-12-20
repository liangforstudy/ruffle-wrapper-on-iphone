# ruffle-wrapper-on-iphone

Play Flash games on iPhone with Ruffle: on-screen controls, profiles, speed.

**Ruffle Touch** (`index.html`) is a single web page that hosts the [Ruffle](https://ruffle.rs) Flash player and adds touch controls made for phones. **SWF Patcher** (`patcher.html`) applies game fixes to your own copy of a game, right on your iPhone.

## Ruffle Touch — features

- On-screen D-pad and buttons, freely editable (drag, resize, toggle, any key), saved as **profiles** per game; export/import as files.
- **Game speed**: ¼×, ½×, 1×, 2×, 4×, 8×, plus Fast-forward and Slow-mo hold buttons.
- **Ruffle version picker**: latest beta (default), latest stable, or any older build.
- **Library**: games you open are kept on the device (IndexedDB).
- Pauses itself when you leave the page; Restart; per-game start-up options for patched games.
- Portrait layout keeps the controls under the game so they never cover it.

## Using it on iPhone

Open the GitHub Pages site (see below) in Safari, tap ☰ → **Open SWF file**, pick a game from Files. Tip: Share → **Add to Home Screen** for a full-screen app.

### Turn on GitHub Pages (once)

Repository **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `/ (root)` → Save**. After a minute the site is at `https://liangforstudy.github.io/ruffle-wrapper-on-iphone/` (patcher: `…/patcher.html`).

## Patching a game (SWF Patcher)

No game files are in this repository — only small patches. You need your own copy of the game.

1. Open `patcher.html` and choose your original `.swf`.
2. The matching patch is found automatically from [`patches/manifest.json`](patches/manifest.json) (by checksum).
3. Tap **Apply patch**, then **Add to Ruffle Touch library** (works when both pages come from the same site) or **Download** (saves to Files).

Everything happens on the device; nothing is uploaded. The patcher checks the original, the patch and the result with CRC32, so a wrong copy is refused instead of producing a broken game. Needs iOS 16.4+ (for the browser's built-in zlib).

Patches are standard **BPS** files made against the *decompressed* SWF (SWFs are usually zlib-compressed, so a patch on the compressed file would be nearly the whole game). The patcher unpacks the SWF, applies the BPS, and packs it again. On a computer you can do the same by decompressing the SWF and using [Flips](https://github.com/Alcaro/Flips).

### Available patches

| Game | Patch | Original needed |
|---|---|---|
| 13 More Days in Hell | [`v4.bps`](patches/13-more-days-in-hell/v4.bps) (22 KB) | 5,897,714 bytes, SHA-256 `508e8d34…921628a` |
| 13 More Days in Hell | [`days-7-13.bps`](patches/13-more-days-in-hell/days-7-13.bps) (234 KB) | the v4 result (checksum `dcb21cf5`) |

**13 More Days in Hell v4**
- **3D textures render correctly in Ruffle** (works around a Ruffle limitation; tested on Ruffle 0.7.1, 0.8.0 and 0.9.0-nightly.2026.12.18, the published versions as of December 2026). These versions ignore the perspective data of `Graphics.drawTriangles`, so walls and floors smeared. The engine's texture material now cuts each surface into thin equal-depth bands drawn with ordinary bitmap fills (about 1 px error, steady when turning).
- **Start-up skipping** (Ruffle Touch → Start-up: Skip to main menu / Continue latest save): presses PLAY, skips the splashes, and remembers the language you pick the first time.
- **Touch aiming** (the built-in "13 More Days in Hell" controls profile): touching the game only aims and turns; the **Fire** button shoots. Other profiles keep tap-to-fire.

## BPS Explorer

[`bps-explorer.html`](bps-explorer.html) opens a `.bps` patch and shows what's inside: the sizes and checksums it expects, how much of the result is unchanged, rearranged or new, a map of where the changes land, and the bytes of each change. Open the original SWF too to see old vs new bytes and which SWF part (e.g. `DoABC`) each change is in. When served from this repo it can open the listed patches directly. Everything stays on the device.

## Roadmap and test tools

See [ROADMAP.md](ROADMAP.md): the Days 7–13 mod for 13 More Days in Hell (tutorial Day 7, secret Day 13) and the planned seeded random-days mode. For agents and testers: `index.html?test=1&day=N` starts dev builds on day N, [`tools/ruffle_test.py`](tools/ruffle_test.py) drives a SWF in headless Chrome, and [`tools/13mdih-days/`](tools/13mdih-days/) has the level generator.

**13 More Days in Hell — Days 7–13** (applies on top of v4)
- Seven new days: a short tutorial Day 7, Days 8–11, Day 12 as the normal last day, and a secret, hard Day 13 behind Day 12's hidden walls. See [ROADMAP.md](ROADMAP.md).
- In the patcher, start from your original: after v4 is applied, tap **Next: apply Days 7–13 (on v4)**. Or choose a v4 copy you already have.
- New quest and Guardian text is English only.

## Licence

MIT (see [LICENSE](LICENSE)) for this repository's code and patches. Ruffle is MIT/Apache-2.0 and is loaded from jsDelivr. Games belong to their authors and are not included.

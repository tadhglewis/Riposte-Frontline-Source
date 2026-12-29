<h1 align="center"><img src="assets/logo.webp" alt="Flashpoint" width="640"></h1>

**Flashpoint** is a free first-person shooter played in the browser, on desktop and on phones, in the spirit of modern
Call of Duty games: https://riposte-frontline.tadhglewis.com

It is based on [Riposte: Frontline](https://www.playriposte.com) by BenDBS, from the
[source code](https://github.com/BenDBSS/Riposte-Frontline-Source) of version 5.6.0. It is not the official game. You can read
this code, download it and use it for your own games under the MIT License (`LICENSE`), except for the items listed in `NOTICE.md`.

The game's address and `dist/riposte-frontline.html` keep the old name on purpose. Players' progress is saved in their browser for
that address, and old links lead there.

## What is inside

The whole game: renderer (three.js), maps, scenery, weapons, soldiers and outfits, bots, physics, sound, menus, keyboard, mouse,
gamepad and touch controls, multiplayer. All geometry is built by code, with no imported 3D model.

The server side of the official site is not included: accounts, saved progress, leaderboard, friends, community and moderation. The
account screens say that accounts are not available.

Online play goes through [Devs Listened](https://github.com/tadhglewis/devslistened/blob/main/docs/multiplayer.md), so players never
see each other's IP address: `src/09d-netsalon.js` connects the game to it. To try it with several players on one computer, build with
`DL_SDK=/sdk/v1/multiplayer.js python3 build.py`, then run `pnpm --filter @platform/rooms dev <this folder>/dist` in the devslistened
repository and open the `/try` page it prints. Build again without `DL_SDK` before you commit `dist/`.

## Build and play

Nothing to install, Python 3 is enough:

```bash
python3 build.py
```

The script assembles `dist/riposte-frontline.html`, the game page, along with `dist/tex/` and `dist/sfx/` (textures and sounds,
loaded when a map starts). Open `dist/riposte-frontline.html` in a recent browser (Chrome, Edge, Firefox) with those folders next to
it. The `dist/` folder of this repository is already built.

## How the code is organized

The game is written in French: code, comments and tool output. `src/*.js` is joined in alphabetical order, then injected into
`shell.html` (page, styles and menus). Each function is declared only once (`python3 tools/dev/check_decl.py`).

| Files | Content |
| --- | --- |
| `src/00-*`, `src/01-*` | translations, startup, rendering and GPU settings |
| `src/02-*` | maps and scenery: terrain, materials, lighting, water, vegetation, each map's kit |
| `src/03-*`, `src/07-*` | bot navigation and AI |
| `src/04-*` | effects, object physics |
| `src/05-*` | sound |
| `src/06-*` | weapons and their models, soldiers, animations, outfits, ragdolls |
| `src/08-*` | player, controls, killstreaks, vehicles |
| `src/09-*` | match, loading, network, menus, touch and gamepad controls, interface |
| `i18n/en.txt` | English texts (the game is written in French, English is the default language) |
| `assets/` | textures, sounds, icons (the baked animations are only in the built game, see `NOTICE.md`) |
| `tools/` | asset building (`build_*.py`), checks and visual tests (`tools/dev/`) |

The visual tests in `tools/dev/visual/` open the game in Chromium (`cd tools/dev && npm ci`, then for example
`node tools/dev/visual/menus.js`).

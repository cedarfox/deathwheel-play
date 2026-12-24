# Death Wheel — Foxware

**Game by Harry James Fox. Copyright © 1985 Foxware.**

**[Play Death Wheel in your browser](https://cedarfox.github.io/deathwheel-play/)**

Browser preservation edition of Foxware Adventure #3, coordinated by Mark
Fox, Harry's son. The original TI-99/4A adventure data is unchanged. A built-in
WebAssembly adaptation of **Stu George's Bunyon 0.5** interpreter runs it with
a green screen and a licensed recreation of the TI-99/4A pixel font.

The browser edition requires no Windows installer, signed executable, ROMs,
GitHub login, or downloads from external runtime CDNs. It is an adventure
interpreter rather than a complete TI hardware emulator.

## Play

The site is published from `web/` using GitHub Pages. Click **Start Death
Wheel**, press Enter at the title screen, and answer N to start or Y to
restore. **How to play** opens the command and save instructions separately,
leaving the game running in its original tab. The large green game display
uses a fixed-line TI title and Windows-style room/story panes during play.
After Start, only the game and a small game menu/help bar fill the browser.
**Game menu** provides text-size and room/story split sliders, full screen,
save/restore and backup controls. **Page & credits** temporarily returns to
the surrounding page without stopping the adventure; **Return to game**
restores the game-only view. Display size can be reset to automatic.
Automatic text is now 32 pixels on desktop, scaling down for narrow screens.
The room/story divider has wider spacing. How to play requests a separate
900×800 browser window; modified clicks retain normal browser link behavior.

For a local copy, serve `web/` over HTTP using Python:

```text
python -m http.server 8099 --directory web --bind 127.0.0.1
```

Open http://127.0.0.1:8099/. Worker/modules and WebAssembly require an HTTP(S)
server; directly opening `index.html` as a file is not supported.

## Save games

SAVE GAME writes a numbered slot, 0–9, to local browser storage for this site.
Slots survive refresh/restart. Download a backup with **Back up saves** before
clearing browser data or changing devices/sites; **Import saves** restores
downloaded browser slots. Browser slots are separate from the native Windows
build: C structure layouts differ, so native `.sav_N` files are not imported.

## Credits and permission

You may play free and share/host **unchanged game copies for free**, retaining
Harry James Fox's author credit, © 1985 Foxware and the game license. Read
[the game license](web/GAME-LICENSE.txt).

Bunyon and this browser adaptation are **GPLv3**. Their modification and
redistribution rights remain separate from the game-data restrictions.
The complete upstream interpreter, browser frontend and build scripts are
included. See [all component notices](web/THIRD-PARTY-NOTICES.txt) and
[build instructions](BUILD.md). Stu George's separate December 15, 2026
permission is summarized in the notices; private email is not published.

This is not a re-release of recovered editable game source. The original
adventure data, its credits and parser quirks are preserved. Original
introduction-booklet illustrations have not been recovered. No third-party
magazine scans or TI system/cartridge ROMs are included or relicensed.

## Build and testing

[BUILD.md](BUILD.md) documents matching source and build requirements.
Playwright is an optional test dependency only. Test tools run against
temporary browser profiles. See `docs/TEST-RESULTS.md` for actual tested scope.

Display modes: In page keeps the surrounding page; Game only fills the browser
content area. Full screen fills the display and starts the interpreter when needed.
Escape leaves full screen. Menu controls use larger text and boxed How to play links.

The lower pane follows the original TI Adventure order, confirmed in JS99'er:
current command prompt below the room divider, completed turns newest first
below it, and earlier turns moving downward. Loading dialogue clears when play begins.

The browser interpreter includes a narrow [clock correction](docs/CLOCK-FIX.md):
night runs from 19:00 through 05:59, midnight wraps correctly, and SLEEP adds
eight hours. Original adventure data and browser save layout are unchanged.


The initial entry page provides separate red controls to clear Death Wheel data while keeping numbered saves, or delete numbered saves. Both require backup downloads and explicit confirmation. Save the current adventure into a numbered slot first if desired. MythLegend and downloaded files are preserved.

The entry page links to the MythLegend edition selector. Game controls are on game.html; data controls remain on the entry page only.

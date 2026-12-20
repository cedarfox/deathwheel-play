# Death Wheel browser verification — December 20, 2026

## Complete browser playthrough

Played 252 inputs in the original adventure in an isolated Chrome profile through its
winning ending: the original game reports that the player has saved the
inhabitants and Greenwheel. Normal commands solved the item, access,
transport, computer and bomb puzzles. No game-data changes, debug commands,
inventory gifts or game-state edits were used to reach that ending.
Bunyon's built-in decompiler was used privately as a test-planning aid;
this is verification of the game, not a claim to an unaided puzzle solution.
The transcript and winning screenshot are retained in local test artifacts;
spoiler-heavy command transcripts and decompiled game contents are not
published with the site.

An earlier exploratory run also exercised the original death ending when
the player encountered an armed adversary. The interpreter stopped cleanly,
and Restart / Restore remained available. Original danger, parser behavior,
carried-item limit, time progression and flashlight limits are retained.

## Repeatable browser checks

24 checks pass each in installed Google Chrome and Microsoft Edge:

- Original title, opening room, 1985 Foxware notice and starting inventory.
- Commands, item acquisition, opening a container, travel and access badge.
- SAVE GAME writes a slot; page reload and restore recover room/inventory.
- Escape cancels save without changing the slot.
- Downloaded save backups and validated import/restore.
- Invalid import leaves existing saved slots unchanged.
- Locally loaded TI pixel font; original Bunyon green/black palette.
- No horizontal clipping at 1440x1000, 1280x720 and 390x844.
- Author credits, instructions, review reference to PDF page 6.
- Binary, original game, font, license, notices and matching source download.
- No browser script errors or missing site assets.

`tools/browser-check.py` runs these checks under a project-relative `/web/`
URL, exercising the relative URLs required by GitHub Pages. Test profiles
are isolated; no existing MythLegend or Death Wheel browser data is touched.
`tools/playtest.py` is an interactive browser command driver for longer tests.
The packaged original adventure file retains SHA-256
`5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563`.

## Source and historical reference

Bunyon 0.5 upstream sources remain unchanged, with a new marked GPLv3
browser frontend and worker. The WASI runtime's matching TypeScript source,
licenses and build/version record are included. The font is unchanged and
retains all original companion notices. No TI ROM, native Windows binary,
private correspondence or magazine PDF is distributed.

The WHTech public review PDF was retrieved and its sixth PDF page visually
checked. The review begins in the lower left and continues in the upper
right. It is the March–April 1986 Ryte Data issue, volume 1, numbers 10–11.
The site links to that existing public archive with `#page=6` and credit.

## Limits

This verifies a complete winning route and common browser flows, not every
possible command, puzzle route or historical TI hardware behavior. A phone
viewport was tested in desktop browsers; physical mobile devices and Safari
were not tested. Saved slots belong to a browser/site origin; native Windows
save files are not compatible with the WebAssembly C structure layout.
Public HTTPS checks are performed separately after publication.

## Display follow-up

The title retains the original fixed-width lines and dotted border. Its
font fits the available green display without wrapping or title scrolling.
Bunyon's extra banner/footer are omitted from the visual title only; all
interpreter credit remains visible in the site's credits and notices.
The original adventure data and WebAssembly engine are unchanged.

How to play opens a separate instructions page, preserving the game tab.
The monitor uses the Windows build as its layout reference: broad room and
story panes, readable black monospace text, and command entry along the
bottom. The TI pixel font remains on the original title screen. Three
viewport title checks and a real separate-page link check extend the
browser suite from 24 to 28 checks.

Starting now opens a game-only browser view. Page headings, credits,
direction buttons and the surrounding page are hidden while playing;
credits remain accessible without stopping the interpreter. A small game
menu provides save/restore, backups, full screen, adjustable text size and
room/story proportions. Additional checks verify viewport fitting, menu
adjustments, reset-to-automatic, and returning from credits to the game.

Follow-up: default desktop text is 32 px (responsive on narrow screens),
with a 12 px pane divider and 8 px gap. Instructions request a separate
900×800 browser window. Display resizing keeps the newest story prompt in
view; manual history scrolling remains available. Browser checks cover the
larger default, pane spacing, separate instructions and latest-text position.

Instructions follow-up: added a separate-window Instructions link inside Game menu,
a prominent welcome-page link, and larger guide text (22 px desktop, 18 px mobile).

Display-mode follow-up: checked in-page startup, larger boxed How to play,
mode switching, and Full screen before Start followed by a playable new adventure.

TI lower-pane order: verified EXAMINE WATCH, W, EXAMINE LOCKER displays newest
completed command first; current input sits between room and history. Startup
restore instructions clear on entering play. Save/cancel/restore/import, resize,
page/game-only and fullscreen-start checks remain covered.

Watch display follow-up: READ WATCH now renders hours/minutes as HH:MM,
including leading zeroes, and separates a following event onto a new line.
Only browser presentation changes; the original game data and clock are unchanged.

Guide revision: retains eight-hour sleep and limited flashlight-charge warnings,
keeps capsule-car guidance, and uses command lists without puzzle locations or
solutions. Browser checks verify those conditions and fresh-copy help links.

## Clock correction — December 20, 2026

The rebuilt WebAssembly passed 40 isolated clock scenarios: all 24 hours,
sunset outdoors and in the six originally excluded rooms, midnight, dawn,
and sleep across evening/midnight/morning. Assertions check exact hour/minute,
night flag, shared route timer integrity, and the original wet-clothes sleep
effect. A real day/night-dependent interaction was checked in both states.

Chrome and Edge each passed all 56 browser checks on the final build, including
save/restore, backups/import, input, help, display sizing, and fullscreen start.
An unchanged save from the previous build (developer playthrough slot 7) was
restored and its remaining route completed to the original victory, with no
browser errors. This was a saved-game continuation, not a new full playthrough.
All profiles and fixtures were isolated from the user's saved game.

The game-file hash is still verified by packaging. See CLOCK-FIX.md for the
three-rule correction and the limitation on hours already lost in old saves.

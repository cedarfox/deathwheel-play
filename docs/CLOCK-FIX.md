# Browser clock correction — December 20, 2026

The old interpreter could change 18:59 to morning instead of 19:00, and
15:11 followed by SLEEP could become morning instead of 23:12. This was
separate from the earlier HH:MM display formatting change.

The original sunset and sunrise scripts swap the hour register with a shared
timer but fail to swap it back on some branches. Indoor exclusions can also
prevent the night flag from updating. The sleep script permits hour 24.

The browser build now handles only those three complete, exact rule bodies:

- Hours stay within 00–23; minutes and normal command-turn timing are retained.
- Night is 19:00–05:59, including indoors; dawn is 06:00.
- SLEEP in the bedroom adds eight hours with midnight rollover. The original
  wet-clothes effect and refusal to sleep elsewhere remain.
- Original room exclusions still suppress darkness/sunrise announcements.
- Shared route timer and implicit-rule random draws are preserved. The
  original 100% sunset rule handles both transitions; the old 90% sunrise
  body becomes a no-op after its normal probability draw.

This is a documented browser compatibility correction, not a claim that the
original TI runtime had exactly these bugs or a new official Bunyon release.
The game file and upstream source files remain byte-for-byte unchanged.
`tools/build.py` injects a dispatch hook into a temporary build copy and
links `source/frontend/clock-fix.c`; unmatched rules follow upstream code.

Browser saves retain their 1176-byte layout and existing storage key. No
save is deleted. A restored world's night flag is recalculated from its
stored hour on the normal initial turn. Hours already lost by the old bug
cannot be reconstructed; progression is corrected from the saved time.

`python tools/clock-check.py` creates an isolated fresh game and cloned test
fixtures. It checks sleep, midnight, dawn, sunset indoors/outdoors, all 24
hours, shared timer integrity, and a real night-dependent interaction.
Playwright and an installed Chrome are test dependencies only. Add `--url`
to run the same checks against the published site.

# Matching source and browser build

This is a GPLv3 browser adaptation of Bunyon 0.5 by Stuart George. Upstream
commit `16242b332408219990980135ba133862037d53ee` is retained in
`source/upstream/`, with its license, manual, sources and original Makefile.
The preserved upstream files are unchanged. The browser build corrects three
Death Wheel clock rule bodies; see [the clock correction](docs/CLOCK-FIX.md).
`source/frontend/browser.c` and
the minimal `garglk/glk.h` supply the browser I/O interface. `web/` contains
the matching worker/UI JavaScript and runtime modules.

The modern frontend is a modification by Foxware, December 2026, licensed
GPL-3.0-only. It does not constitute an official Bunyon release.

## Requirements

- Python 3.12 or later, Node.js 24 or later.
- Zig **0.15.2**, https://ziglang.org/download/0.15.2/ . The Windows x64
  compiler ZIP has SHA-256
  `3a0ed1e8799a2f8ce2a6e6290a9ff22e6906f8227865911fb7ddedc3cc14cb0c`.
- Binaryen npm package **132.0.0** (`bin/wasm-opt`, a Node executable).
  `tools/get-tooling.py` downloads the pinned package; its archive SHA-256 is
  `6543555fb29bb92548f325c7dc18e9ab7dbb1215edda25993d1e3f71d85b8618`.

No private SDK, account, signing key or server is required to build or play.
Tools default to sibling development directories; explicit paths work too:

```text
python tools/build.py --zig PATH/TO/zig --binaryen PATH/TO/binaryen/bin/wasm-opt
```

This compiles `main.c`, `rnd.c`, `msg.c`, `interp.c`, `debug.c`, and the new
browser frontend using `zig cc -target wasm32-wasi -std=gnu11 -O2`, together
with `source/frontend/clock-fix.c`. The build creates a temporary
copy of `interp.c` with a dispatch hook; it never edits the preserved upstream
file. Only exact matches for the three documented clock rule bodies are handled.
All other rule bodies use the original dispatch implementation. WASI libc
is linked by Zig. It exports `dw_async_data` and `dw_save_size`, with a 256 KiB
C stack. Binaryen's Asyncify pass (`asyncify-imports@env.dw_input`) preserves
the interpreter's C call stack while waiting for browser input. The browser
worker uses WASI files in memory and sends completed save slots to the UI.
No SharedArrayBuffer, cross-origin isolation headers or browser extension
is required for GitHub Pages.

`web/bunyon.wasm` is the resulting binary. Publish all files in `web/` plus
its corresponding source bundle using `tools/package.py`. This includes
licenses, unmodified game data, local runtime modules and font notices.
`tools/prepare.py` is only an initial preservation-import helper; rebuilding
the interpreter from the already included source does not require that
private archive. The original game file is included and verified by hash.

WASI shim 0.4.2: https://github.com/bjorn3/browser_wasi_shim . Its complete
matching source is in `source/vendor/browser-wasi-shim/`; its npm runtime
is shipped unchanged in `web/vendor/wasi/`. Both upstream license choices
remain available. The TI font is shipped unchanged with its companion
notices and download provenance; it does not require regeneration.

All general-purpose build tools are obtained from their named upstream
projects. No changes to operating-system security or Windows signing
settings are part of this build.

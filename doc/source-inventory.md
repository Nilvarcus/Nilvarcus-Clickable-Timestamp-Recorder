# Source inventory

## Active source

| File | Responsibility |
|---|---|
| `timestamp_gui.py` | Main GUI, project controls, OBS timer synchronization (finalize-on-transition watchdog handling), replay-save logging, configurable hotkey, tag-library manager, timestamp list with per-entry take chips, edit-dialog audio-take management/re-record UI, footer mic level meter with silence auto-stop, playback actions, and the Teleprompter-themed main window/overlays. |
| `ui_theme.py` | Teleprompter theme tokens (`Theme`), font resolution and bundled-font registration, shared control styling helpers, focus rings, and contrast-based swatch ink; re-exported by `timestamp_gui.py`. |
| `timestamp_audio.py` | Timestamp/replay-entry model, recording segments, per-entry audio takes (registration/activation/removal), silence-detection helpers (`rms_int16`, `SilenceMonitor`), tag-library helpers and propagation, project persistence, Markdown generation (incl. alternate takes), microphone recording with level tracking and discard, and playback. |
| `timestamp_obs.py` | OBS WebSocket connection with auto-reconnect watchdog, recording status, recording file path events, replay-buffer save events, and callbacks. |
| `timestamp_screenshot.py` | Main-monitor JPEG capture (mss + Pillow) for per-timestamp context shots; pure size helper and lazily imported dependencies. |
| `tests/test_timestamp_audio.py` | Unit tests for core timestamp/audio-session behavior, per-entry takes (registration, activation, removal, persistence, Markdown), legacy `session.json` compatibility, mic-level/silence helpers, plus screenshot path/Markdown/capture tests. |
| `tests/test_ui_theme.py` | Pure tests for theme tokens, zero radii, contrast pairs, font roles/fallback, import side effects, and hover/focus helpers. |
| `tests/test_timestamp_obs.py` | Dependency-light unit tests for the OBS manager: socket-liveness probe across obsws-python client layouts (fail-open on unknown shapes) and recording start/stop transition guards. |

## Configuration and build

| File | Responsibility |
|---|---|
| `keybinds.json` | Local runtime settings; ignored by Git. |
| `timestamp_gui.spec` | PyInstaller build specification, packaging the vendored Inter/DM Mono fonts under `assets/fonts`. |
| `assets/fonts/` | Vendored Inter Regular/Bold and DM Mono Regular/Medium TTFs, SIL OFL licenses, and provenance record; bundled by `timestamp_gui.spec`. |
| `.gitignore` | Ignores local configuration, project output, build/cache files, and IDE files. |

## Documentation and legal files

| File | Responsibility |
|---|---|
| `README.md` | User-facing setup and workflow. |
| `AGENTS.md` | Maintainer and coding-agent guide. |
| `Changelog.md` | Current MVP change summary. |
| `doc/` | Detailed user, architecture, configuration, output, integration, developer, troubleshooting, and inventory documentation. |
| `doc/UX-AUDIT.md` | Historical pre-restyle UX snapshot, mismatch register, and preserve list (evidence, not live UI). |
| `doc/UX-DESIGN.md` | Authoritative Teleprompter visual target (palette, typography, geometry, components, accessibility, CTk/Tk limits). |
| `doc/UX-RESTYLE-PLAN.md` | Implemented and verified phased restyle plan, outcome record, and verification criteria. |
| `LICENSE` | MIT license. |

## Generated/local content

- `Timestamp_Audio/`: preserved local project output in this checkout; future output is ignored by Git.
- `dist/timestamp_gui_lite.exe`: preserved latest packaged executable.
- `build/`: disposable PyInstaller work directory; remove before source distribution.
- `__pycache__/`: disposable Python bytecode cache.
- `dist/Timestamp_Audio/`, `dist/Timestamp_TXT/`, and `dist/keybinds.json`: disposable runtime data from running a packaged copy.

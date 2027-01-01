# UX restyle plan: Teleprompter visual language for the Clickable Timestamp Recorder

Implementation plan and outcome record for moving the Clickable Timestamp Recorder GUI to the Nilvarcus Teleprompter identity specified in [UX-DESIGN.md](UX-DESIGN.md). **Status: implemented and verified.** The pre-restyle evidence remains in [UX-AUDIT.md](UX-AUDIT.md), labelled historical.

## Implementation outcome

The phases below were completed without changing behavior, copy, layout metrics, persistence, hotkeys, threading or the plain-Tk timestamp-row architecture:

- `ui_theme.py` now holds the palette, radius and font-role tokens (including deprecated-token remaps), shared button/input/checkbox/option-menu/scrollable/progress-bar style helpers, contrast-based swatch ink, focus-ring helpers and bundled-font resolution/registration; `timestamp_gui.Theme` remains re-exported.
- Vendored `assets/fonts/` contains Inter Regular and Bold plus DM Mono Regular and Medium with their SIL OFL licenses and `PROVENANCE.txt` (DM Mono upstream has no 700 bold face, so Medium is the strongest mono face and resolves as the distinct family `DM Mono Medium` for strong mono roles). `ui_theme.ensure_bundled_fonts()` registers the files privately from the source tree or `sys._MEIPASS` and falls back to Segoe UI/Consolas if registration fails; `timestamp_gui.spec` bundles the font directory.
- `timestamp_gui.py` applies the Teleprompter tokens to the main window, header, project/toolbar controls, list rows/headers/chips, footer, recent popup and all four overlays. Round `●` markers became square `■`; user tag colours appear only as 3px markers on neutral chips; destructive/red-hover buttons swap both fill and label to keep the label readable; focusable entries and checkboxes show the 2px red ring. Long rows fit the main line against measured width, preserving `R##-### HH:MM:SS` and state hints while keeping action icons on-canvas at `720x560` and `600x460`.
- `tests/test_ui_theme.py` covers tokens, zero radii, contrast pairs, font roles/fallback, import side effects and hover/focus helpers; `scripts/smoke_gui_features.py` updates only the OBS status tuple for the square `■` marker.
- Verification: `python -m unittest discover -s tests -v` passed 262 tests; `python -m py_compile timestamp_gui.py timestamp_audio.py timestamp_obs.py timestamp_screenshot.py ui_theme.py` passed; the GUI smoke test passed 94/94 checks (repeated runs against a live local OBS can intermittently fail only the two pre-existing OBS connect/watchdog-timing checks); `pyinstaller --clean --noconfirm timestamp_gui.spec` rebuilt `dist/timestamp_gui_lite.exe`, the archive contains `assets/fonts/*`, and a frozen launch extracted and rendered the bundled Inter/DM Mono faces (neither installed system-wide).

## Goal

Make the recorder look like the rest of the Nilvarcus suite — black stage, white type, Nilvarcus Red signal, square geometry, Inter display/body and DM Mono technical labeling — without changing behavior, layout metrics, copy, persistence, hotkeys or keyboard contracts. This is a static visual restyle, not a workflow redesign.

## Non-goals and scope boundaries

- No appearance personalization: no signal presets, theme picker, density mode, identity setting or new `keybinds.json` appearance fields.
- No light theme, transparency, glass, gradients, shadows, ambient grid, animation or sound.
- No changes to window size/minimum (`720x560` / `600x460`), overlay desired sizes (Tag `430x540`, Settings `540x450`, Edit `440x540`, Manual `360x190`), recent popup sizing, control placement, grid rows/weights, padding, copy strings, emoji glyph set, widget order or modal behavior.
- No new controls, tooltips, shortcuts, inline validation, notifications or dialogs; no change to tag/project/session schemas or Markdown output.
- No restyling of native Windows title bars/window controls, `messagebox`, `filedialog` or `colorchooser`.
- No changes to `timestamp_audio.py`, `timestamp_obs.py`, `timestamp_screenshot.py`, tests' behavior expectations, or `timestamp_gui.py` event/threading logic.
- No runtime font download. Fonts are bundled locally only in the font/packaging phase.
- No CTk wrappers reintroduced into the plain-tk timestamp list.

## Approach

The restyle keeps one token source and a static appearance. Phase 1 extracts the inline `Theme` into a dependency-light `ui_theme.py` and adds small shared helpers; Phase 2 adds bundled Inter/DM Mono with system fallbacks and packaging; later phases apply the tokens to shared chrome, the main window and each overlay while keeping widget references, state logic, geometry, copy and event flow intact. Plain-tk list widgets are updated through the same tokens using Tk options, not replaced with CTk widgets.

Every known current-state mismatch in [UX-AUDIT.md](UX-AUDIT.md) is mapped to a phase below; the table in [Coverage map](#coverage-map) lists every audited surface.

### Phase 0 — Baseline and guardrails (read-only)

1. Run the existing suite and compile check unchanged:

   ```bash
   python -m unittest discover -s tests -v
   python -m py_compile timestamp_gui.py timestamp_audio.py timestamp_obs.py timestamp_screenshot.py
   ```

   Record the result as the pre-restyle baseline. Do not rewrite behavior tests.
2. Run the optional GUI smoke test if the environment supports a display:

   ```bash
   python scripts/smoke_gui_features.py
   ```

   Note its widget-color/text assertions (especially replay row `dot` `fg`, `Theme.AMBER/RED/GREEN`, `take_button` text, recent-popup flows) before touching appearance.
3. Capture before-state screenshots at `720x560` and minimum `600x460`: main window with a project and mixed timestamp/replay/pending/completed/error rows, empty state, recent-projects popup, tag manager (add/edit state), Settings General/OBS, timestamp edit with takes, and manual timestamp dialog.
4. Use the [UX-AUDIT.md](UX-AUDIT.md) surfaces and gap checklist as the migration checklist. Confirm no screen, popup, widget or literal color was added since the audit before editing.

### Phase 1 — Theme extraction, tokens and helpers (`ui_theme.py`)

1. Create `ui_theme.py` as a pure module with no Tk root, widget creation, filesystem or network side effects at import. Move `Theme` there and have `timestamp_gui.py` import it while keeping `timestamp_gui.Theme` available (alias/re-export) so `scripts/smoke_gui_features.py` and any consumers keep working.
2. Set token values per [UX-DESIGN.md](UX-DESIGN.md):
   - Surfaces/rules: `BG_WINDOW`, `BG_SURFACE`, `BG_PANEL_RAISED`, `BG_ENTRY`, `DIVIDER`, `BORDER_STRONG`, `BTN_SURFACE`, `BTN_SURFACE_HOVER`, `GREY`, `GREY_HOVER`, `ACCENT_TINT`, `ACCENT_LINE`.
   - Text: `TEXT_BRIGHT`, `TEXT_SECONDARY`, `TEXT_DIM`, `TEXT_DISABLED`.
   - Accent/focus: `ACCENT`, `ACCENT_HOVER`, `FOCUS`, `ON_ACCENT`.
   - Semantics: `GREEN`, `AMBER`, `RED`, `RED_HOVER`.
   - App-specific: `VIOLET`, `VIOLET_HOVER`.
   - Geometry: `RADIUS_PANEL = 0`, `RADIUS_CONTROL = 0` (keep tokens).
   - Typography: `FONT_FAMILY = "Inter"`, `FONT_MONO_FAMILY = "DM Mono"`; roles per the target table (`FONT_TITLE`, `FONT_SUBTITLE`, `FONT_SMALL`, `FONT_BODY`, `FONT_ROW`, `FONT_BUTTON`, `FONT_BUTTON_SMALL`, `FONT_TIMER`). Keep tuple shape `(family, size, weight?)`.
3. Remove or map deprecated tokens (`CRIMSON`, `CRIMSON_HOVER`, `BLUE`, `BLUE_HOVER`, `BG_DARKEST`) to target tokens at every call site: info status → `TEXT_SECONDARY`, playing row → `ACCENT`, destructive/recent delete → `RED`/`RED_HOVER`, backdrop → `BG_WINDOW`. No color literals remain outside `ui_theme.py` in `timestamp_gui.py` (including `DEFAULT_TAGS`/tag palette, which are tag *data* and stay as user color data but must not be used directly as text backgrounds).
4. Add helpers with no business logic:
   - `apply_focus(widget, surround=Theme.BG_WINDOW)` — 2px `FOCUS` highlight via Tk `highlightthickness`/`highlightcolor`/`highlightbackground`, additive bindings, no `takefocus`/tab-order change; safe on CTk widgets and plain Tk controls that are focusable.
   - `attach_hover_text_color(widget, normal, hover)` — additive `<Enter>`/`<Leave>` label color swap for destructive/red-hover buttons, respecting disabled state if the widget exposes one.
   - `sync_tab_text_colors(buttons_dict, active)` or equivalent helper for the Settings General/OBS tab buttons (CTkButton has one `text_color`; selected tab uses `ON_ACCENT`, unselected `TEXT_DIM`).
   - Optional pure helpers for font family resolution/fallback (no Tk calls at import) and status-color role lookup if useful; keep them side-effect-safe.
5. Add a pure `tests/test_ui_theme.py` in a later verification pass (or Phase 6) covering token hexes, zero radii, font role specs and contrast pairs; it must not create a Tk root and must run under `unittest discover`.

### Phase 2 — Font bundling and packaging

1. Add locally sourced OFL font files under `assets/fonts/`: Inter regular and bold, DM Mono regular and medium (upstream has no 700 bold face; Medium serves as the strongest mono weight), with their license files and provenance. The documentation pass does not add binary assets.
2. Add a startup loader function in `ui_theme.py` (called from `TimestampApp.__init__` before widgets are built; importing the module must have no side effects) that resolves `assets/fonts` from the source tree or `sys._MEIPASS` in frozen builds and registers the TTFs for the current process with Win32 `AddFontResourceExW` (`FR_PRIVATE`), releasing them with `RemoveFontResourceExW` on shutdown where practical. If files are missing or registration fails, fall back to `Segoe UI` for Inter roles and `Consolas` for DM Mono roles without raising; never fetch fonts at runtime.
3. Resolve font families once after registration and before building widgets; cache for the process. Keep existing font tuple shape so widget calls stay unchanged. Log failures without blocking startup.
4. Update `timestamp_gui.spec` `datas` to include `assets/fonts` so the packaged executable resolves the same files from `sys._MEIPASS`; keep existing customtkinter/obsws/sounddevice entries and build target unchanged.
5. Confirm every `FONT_*` role resolves to an available family at runtime and missing assets degrade cleanly.

### Phase 3 — Shared chrome and main window

1. **Header** (`_create_header`): remove `corner_radius=12`; flat black `BG_SURFACE`, square, 1px `DIVIDER` bottom rule (panel border or thin strip without altering header height/padding). Use `FONT_SUBTITLE` for `rec_indicator_label` and `FONT_TIMER` for `clock_label`; change round `●` markers in REC/PAUSED/OBS text to square `■` in the same string labels (copy wording stays, marker glyph changes). Clock `TEXT_BRIGHT`; REC indicator `GREEN`, PAUSED `AMBER`; OBS status colors per state (green/amber/red). Keep current grid columns/right alignment and button sizes.
2. **Tags/Settings buttons**: secondary outlined square (`BTN_SURFACE` fill, 1px `BORDER_STRONG` border, `TEXT_BRIGHT` label, `BTN_SURFACE_HOVER` hover), keeping 64×26 / 80×26 sizes and `FONT_SMALL`/`FONT_BUTTON_SMALL` roles.
3. **Project controls** (`_create_controls`): style `project_name_entry` as shared input (black, `DIVIDER`, square, `FONT_BODY`, placeholder dim, focus ring), label dim; style "Set project" with the shared primary treatment (replacing CTk default blue), keeping 86×28 and placement. Do not touch recent-popup event bindings.
4. **Toolbar** (`_create_timestamp_list`): remove `corner_radius=12` on list frame and `corner_radius=8` on scrollable frame; style filter entry/checkbox as shared input/checkbox, keep sizes; restyle timer toggle, pause, new timestamp and manual buttons per shared model with square corners and existing widths/heights:
   - Timer toggle: secondary outlined Start when stopped, destructive outlined Stop when running (replace green/red fills, keep state/text changes in `_update_action_state`); pause secondary, Resume primary/active when available, disabled contract when OBS-driven.
   - New timestamp: primary white fill/black label/red AC hover (replace crimson fill); disabled contract preserved.
   - Manual: secondary outlined (replace grey fill).
   Keep `_update_action_state` configure calls behavior-equivalent, updating token names only; no state logic changes.
5. **Settings default-blue sweep** on main-window/dialog CTk controls: ensure every button/entry/checkbox/menu that currently omits colors gets explicit `Theme` tokens during its screen phase (Phases 3–5), not left on CTk blue defaults.
6. **Footer** (`_create_footer`): status label `FONT_SMALL` `TEXT_DIM`; map `_set_status` colors to semantic roles (green success, amber warning, red error, secondary info, violet replay); keep `_set_status` signature and call sites behavior-equivalent. `mic_meter_bar` `corner_radius=0`, 120×10, black track/`DIVIDER` border, `GREEN` fill; meter frame/glyph/spacing unchanged. Add focus helpers to focusable toolbar/project controls.

### Phase 4 — Timestamp list, rows, headers and recent popup

1. **List container/empty state:** black square scrollable frame, styled scrollbar colors (black track, `DIVIDER` thumb, `BORDER_STRONG` hover), unchanged wheel step and scroll behavior. Empty labels `FONT_BODY` `TEXT_DIM`; keep `wraplength=520` and contextual copy.
2. **Plain-tk rows/headers/footers/chips** (`_create_row_widgets`, `_create_header_widgets`, `_rebuild_meta_chips`, `_flat_icon_button`, footer creation):
   - Replace `BG_ENTRY` fills with `BG_WINDOW`/`BG_ENTRY` black; keep plain Tk (no CTk wrappers), `bd=0`, `highlightthickness=0`, click forwarding, `takefocus=0` and `padx/pady` sizing.
   - Keep row `dot` as a `tk.Label` with `fg` state colors (smoke-test contract); change its glyph `●` to `■`. Keep `_entry_state_colors` role mapping with target tokens: pending `GREY`/`TEXT_DIM`, recording/error `RED`/`RED`, completed `GREEN`/`TEXT_BRIGHT`, playing `ACCENT`/`TEXT_BRIGHT`; replay pending `AMBER`/`AMBER`, recording/error `RED`/`RED`, completed `GREEN`/`TEXT_BRIGHT`, playing `ACCENT`/`TEXT_BRIGHT`.
   - Add a 2px replay leading rule (`VIOLET`) to replay rows inside the existing frame geometry (reserve a fixed strip or use a left column without changing row height/icon positions); timestamps keep a neutral/invisible 2px spacer.
   - Row main line `FONT_ROW` DM Mono; label chip neutral black/`BG_PANEL_RAISED` with Inter `FONT_BODY` bright text; tag chips neutral with 1px `DIVIDER` and user color only as a 3–4px leading marker/6px square; overflow/takes chips dim mono. Preserve max 3 visible tags and ellipsis limits.
   - `_flat_icon_button`: black/raised fill, white glyph, `activebackground`/hover from target tokens (neutral secondary hover, red destructive hover, violet replay hover, etc.), `disabledforeground=Theme.TEXT_DISABLED`/dim; keep glyphs and action bindings. Quick-take `■ Stop` uses `RED`/`RED_HOVER`; completed `🎙` neutral.
   - Section headers/footers: square plain Tk, `FONT_SMALL`/`FONT_BUTTON_SMALL` mono; live header `GREEN` with `■` marker, inactive `TEXT_DIM`; stop footer `TEXT_DIM`; 📼 secondary/icon with green hover.
3. **Recent popup** (`_open_recent_popup`, `_render_recent_rows`): square black popup with 1px `DIVIDER`; header/labels per target; project rows neutral raised/black with divider, `FONT_SMALL` mono, bright/dim colors; rename secondary, delete destructive outlined/red hover with label-color helper; keep sizing/placement/close bindings and 34px row controls.
4. Keep all row cache/signature/grid_remove/scroll behavior untouched; only token/configure changes.

### Phase 5 — Overlay base and dialogs

1. **OverlayDialog:** card square black (`BG_SURFACE`, `corner_radius=0`), 2px white frame or 1px `DIVIDER` + 2px white top rule with no size/padding change; backdrop `BG_WINDOW`; existing place/grab/stack/Escape/Return logic unchanged.
2. **Tag manager** (`TagManagerDialog`): title/hint/feedback per target; list black/raised neutral rows with 1px divider, user color as small square marker only (not a filled label), name bright body text; Edit secondary, Delete destructive; name entry shared input; primary Add/Save primary (white fill/black label/red hover, replacing green fill); square palette swatches with 1px divider, selected 2px white border + selection glyph/mark (not border color alone), Custom… secondary; Cancel edit/Close secondary; keep 430×540, list scroll, palette layout and all behavior/copy.
3. **Settings** (`SettingsDialog`): square black 540×450 card; title `FONT_SUBTITLE` bright; close secondary/red-hover; General/OBS tabs square with `ACCENT` selected fill + `ON_ACCENT` text via selection-color helper, unselected black/`TEXT_DIM`; restyle every default-blue button/menu/entry/checkbox:
   - General: device menu shared select, Refresh/Browse/hotkey secondary, folder/hints per target, labels `FONT_SMALL` `TEXT_DIM`.
   - OBS: status label square `■` marker + semantic color, Connect/Disconnect secondary (red text treatment for Disconnect), Host/Port/Password shared inputs, Show/Hide secondary, auto-connect square checkbox, feedback red/green, Save OBS settings primary white fill.
   - Keep tab visibility/save-button pack/show behavior, hotkey-capture disabling, scroll regions and modal/capture cancellation unchanged.
4. **Timestamp edit/takes** (`TimestampEditDialog`): square card; title/header/screenshot button (secondary, neutral hover, disabled contract), label/time entries shared inputs, time feedback red; tags chips neutral with user color as marker only, selected `ACCENT_TINT` + 2px `ACCENT` border/rule + bright text; New tag secondary; Re-record secondary / `■ Stop` destructive; takes rows square neutral with divider, active `■` green marker + bright text, duration dim, play/Use/Delete secondary/destructive; Save primary white fill/black label/red hover (replace green), Cancel secondary outlined (replace grey); keep 440×540, takes scroll, form locking, re-record and callbacks unchanged.
5. **Manual timestamp** (`ManualTimestampDialog`): square black 360×190 card; title/hint/entry per target; Create primary white fill/black label/red hover (replace crimson), Cancel secondary; keep focus/Return/Escape/validation.
6. **Native dialogs:** no changes to `messagebox`/`filedialog`/`colorchooser` calls or parent/copy.

### Phase 6 — Verification, docs and cleanup

1. Add/keep pure `tests/test_ui_theme.py` for token hexes, zero radii, font roles, contrast pairs and enum-like semantic roles; run the full suite (`python -m unittest discover -s tests -v`) and compile check. Existing `scripts/smoke_gui_features.py` must still pass; if it asserts round-glyph assumptions beyond `dot` `fg`, update visually-related expectations only where the design intentionally changes glyphs, never behavior.
2. Capture after-state screenshots for every Phase 0 state at `720x560` and `600x460`, plus each overlay, and compare against [UX-DESIGN.md](UX-DESIGN.md): no rounded corners, no CTk blue defaults, no blue/crimson accents, no circular status marks, no contrast-dependent user tag fills, no white-on-red labels, no elevated cards.
3. Verify keyboard traversal/focus: entries, menus, checkboxes, toolbar buttons and dialog buttons show the 2px red focus outline; tab order and activation are unchanged; plain-tk list icon buttons keep `takefocus=0`; overlay grabs and Escape/Return still work.
4. Verify list behavior: scroll wheel step, smart-follow at bottom, forced scroll on project open, filter hide/restore, replay amber/red/green row states, row caching/no full recreate, and row geometry at minimum width with long labels/tags/actions.
5. Confirm styling hygiene: no `#RRGGBB` literals in `timestamp_gui.py` outside tag data/fallbacks (tag data stays data; no direct text fills), no `Segoe UI`/`Consolas` literals outside `ui_theme.py`/font fallback helper, no non-zero explicit `corner_radius` remains in `timestamp_gui.py`, and `timestamp_gui.Theme` still exposes the token names used by smoke tests.
6. Build with `pyinstaller --clean --noconfirm timestamp_gui.spec`, confirm `dist/timestamp_gui_lite.exe` includes and resolves bundled Inter/DM Mono from `sys._MEIPASS`, and test the missing-font fallback path without crashing. The rebuild happens only after source changes and passing tests, per project policy.
7. Update [UX-AUDIT.md](UX-AUDIT.md) with a short status note marking the target implemented and verified (while keeping the pre-restyle audit content labeled historical); update `doc/README.md`/`doc/source-inventory.md` only for new files/status changes; add a changelog entry if the project requires one. Do not rewrite user/developer guides with duplicated visual rules.

## Coverage map

| Audited surface / mismatch | Target rules | Restyle phase |
| --- | --- | --- |
| Inline `Theme` tokens, removed CRIMSON/BLUE, literals, default-blue widgets | Color tokens, typography, shared controls | Phase 1; Phases 3–5 per screen |
| Fonts/native Segoe UI, no bundled assets, spec packaging | Typography, font bundling | Phase 2 |
| Header (REC/OBS/clock/Tags/Settings, 12px radius) | Header, shared button model | Phase 3 |
| Project controls (default-blue Set project/entry) | Project controls, inputs, primary button | Phase 3 |
| Search/filter/action toolbar + missing-audio checkbox | Toolbar, inputs/checkboxes, shared buttons | Phase 3 |
| Timestamp list/section headers/rows/chips/stop footer/scrollbars | Timestamp list section, scrollbars, shared controls | Phase 4 |
| Footer status colors + mic meter (pill radius) | Footer/status/mic, colors | Phase 3 |
| Recent-projects popup (10px radius, BG_ENTRY rows) | Recent popup, buttons, surfaces | Phase 4 |
| Overlay base (12px card, near-black backdrop) | Shared dialog chrome | Phase 5 |
| Tag manager (filled color labels, green Add, square palette) | Tag manager, user-tag color rule | Phase 5 |
| Settings General/OBS (default-blue controls, 540×450) | Settings, tabs, shared inputs/buttons | Phase 5 |
| Timestamp edit/takes (filled tag chips, grey/green buttons, 6px rows) | Timestamp edit/takes, user-tag rule | Phase 5 |
| Manual timestamp (crimson Create, grey Cancel) | Manual timestamp, shared buttons | Phase 5 |
| Native messagebox/filedialog/colorchooser/title bar | Native dialogs | Out of scope (unchanged) |
| Fixed metrics/copy/scroll/threading/plain-tk rows/emoji | Preserve list in audit; non-goals | Enforced across all phases; verified Phase 6 |

## Verification summary

| Layer | Check |
| --- | --- |
| Tokens | `Theme` colors/radii/font roles match UX-DESIGN; all CTk radii 0; contrast pairs pass; `ui_theme.py` imports without Tk side effects; `timestamp_gui.Theme` still available |
| Existing tests | `python -m unittest discover -s tests -v` passes; `scripts/smoke_gui_features.py` passes with its replay `dot` color and row-widget assertions intact |
| Visual | Main window + popup + all four overlays at `720x560` and `600x460` show the Teleprompter system; no rounded CTk geometry, blue/crimson accents, circular row/status markers, filled user-tag text backgrounds, or white-on-red labels |
| State coverage | Timer running/paused, OBS connected/connecting/waiting/disconnected/auth-error, rows pending/recording/error/completed/playing, replay pending/recording/error/completed/playing, active/inactive takes, selected/unselected tags all show documented marker/rule/text without color alone |
| Layout | Window/min/overlay sizes, control dimensions, grid/pack placement, popup geometry, scrolling/filtering and wrapping unchanged; no new overlap or clipping at minimum size |
| Keyboard | Existing tab traversal, shortcuts, overlay Escape/Return and modal grabs unchanged; focusable controls show 2px red focus; plain-tk row icons stay out of tab order |
| Packaging | Fresh PyInstaller build bundles/registers Inter and DM Mono; frozen launch resolves them from `sys._MEIPASS`; missing assets fall back without crashing |
| Code hygiene | No color literals in `timestamp_gui.py` outside tag color data/fallbacks (and those are never applied as text fills); no non-zero explicit radii; no CTk wrappers added to list rows |
| Documentation | Three UX docs linked from `doc/README.md` and listed in `doc/source-inventory.md`; audit status reflects reality only after verification |

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| CTkButton has one `text_color`; primary white/red-hover and destructive red/red-hover need readable labels | Primary uses black text in both states; destructive/red-hover buttons use `attach_hover_text_color` to swap both fill and label on hover and restore both on leave; verified with real-mouse hover and unit tests |
| CTk frames have uniform borders; top/left rules need extra widgets | Use 2px strip frames/plain-tk strips with fixed size inside existing padding; verify minimum-size layout and row icon alignment |
| CTkTab/segmented buttons keep one text color | Small selection helper updates per-button text colors on tab change and programmatic show, mirroring existing tab buttons |
| Plain-tk rows and smoke tests depend on widget identity/`dot` `fg` | Keep widget structure, attributes, `tk.Label` dot with glyph `■` and token state mapping; do not convert rows to CTk; preserve cache signatures and click forwarding |
| User tag colors can have poor contrast | Use user color only for small markers/rules on neutral black chips; never as text color/fill behind text; selection uses accent border/tint and marker/check glyphs |
| Replay violet could be confused with accent or fail contrast | Fix `VIOLET #B388FF` for text/rules on black (7.88:1) and `VIOLET_HOVER #5E3A99` only as icon hover background behind white glyph (8.26:1); keep replay identity also in the `REPLAY` text/marker shape |
| Inter/DM Mono metrics change wrapping in fixed windows | Keep dimensions/padding; inspect every fixed-size screen with long values at 720×560 and 600×460; adjust only documented ellipsis/wrap behavior if needed, not structure |
| Font packaging/frozen mode failure | Include fonts in spec `datas`, resolve `sys._MEIPASS`, test built exe and missing-font fallback path |
| CTk default-blue widgets missed during conversion | Audit lists every default-blue widget; Phase 6 checks no unconfigured CTk button/entry/checkbox/menu remains and no blue theme colors are visible |
| Status color map changes break behavior or tests | Keep `_set_status` signature and call sites; map roles via tokens only; smoke test replay amber/red/green states remain intact |
| Scope creep into layout, copy or personalization | Hold Phase 0 screenshots and non-goals as review baseline; reject new controls, settings, shortcuts, copy changes, custom widgets or animations |

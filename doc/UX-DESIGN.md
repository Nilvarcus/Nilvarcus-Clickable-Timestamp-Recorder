# UX design system: Teleprompter visual language (CustomTkinter/Tk)

Authoritative visual target for the Clickable Timestamp Recorder GUI (`timestamp_gui.py`, future `ui_theme.py`). It describes the intended appearance, not evidence that implementation or verification has passed.

Design lineage is the Nilvarcus Teleprompter ("Cyber-Industrial / Brutalist"): pure black stage, white type, one red signal, hard square geometry, technical mono labeling. The current crimson/blue rounded look is recorded as historical evidence in [UX-AUDIT.md](UX-AUDIT.md). The rollout is in [UX-RESTYLE-PLAN.md](UX-RESTYLE-PLAN.md).

The app is CustomTkinter on Tk with a subset of plain-tk widgets in the timestamp list. This specification is a **realistic CTk/Tk translation**: every value below maps to a CTk widget parameter or a Tk attribute. Effects neither toolkit can express are listed in [CTk/Tk limits](#ctktk-limits) and are deliberately omitted.

## Design rules

1. **Hard geometry.** Every corner is square. `corner_radius=0` on every CTk frame, button, input, option menu, checkbox, progress bar, scrollable frame and tab; plain-tk widgets already have square corners and keep `bd=0`/no rounded relief.
2. **Black stage, white type, red signal.** Window, panels and inputs are `#000000`; primary text is `#FFFFFF`; Nilvarcus Red `#FF2D2D` marks action focus, selection, active mode and danger. Text on red or white fills is always black.
3. **Lines, not elevation.** Hierarchy comes from 1px `#262626` rules, 2px white frame accents and spacing on opaque black. No rounded cards, soft borders, gradients or shadows.
4. **Technical typography.** Inter carries display, titles and body copy; DM Mono carries section labels, control labels, timers, paths, technical rows and status. Prefer uppercase only where existing chrome labels are already uppercase; never rewrite or case-transform current copy in this restyle (all copy strings stay verbatim).
5. **No ambient grid, no motion.** Flat black everywhere; hover and state changes are instant. No animation, transitions, slides or fades.
6. **App-specific identity stays usable.** Functional emoji glyphs are retained. User-defined tag colors and the replay violet appear only as small markers/rules on neutral surfaces so contrast never depends on a user or decorative color.

## Color tokens

All values live in `ui_theme.py` as `Theme` attributes; widgets reference `Theme.*` only, never literals. Existing token names that remain keep their role; removed colors (`CRIMSON`, `BLUE`, etc.) are replaced by the mappings below.

### Surfaces and rules

| Token | Value | Used for |
| --- | --- | --- |
| `BG_WINDOW` | `#000000` | Window root, overlay backdrop, plain-tk list area, inputs, textboxes |
| `BG_SURFACE` | `#000000` | Header, panels, cards, recent popup, dialogs |
| `BG_PANEL_RAISED` | `#0A0A0A` | Raised strips, plain-tk icon buttons, take rows, recent-row buttons, tag-manager rows, hover fill for neutral list rows |
| `BG_ENTRY` | `#000000` | Entry/menu fill, list canvas, progress track, chip base |
| `DIVIDER` | `#262626` | Default 1px borders and separators |
| `BORDER_STRONG` | `#999999` | Emphasized rules, outlined secondary button border, input hover border |
| `BTN_SURFACE` | `#000000` | Secondary button/icon fill |
| `BTN_SURFACE_HOVER` | `#141414` | Secondary button/icon hover fill, neutral row hover |
| `GREY` | `#0A0A0A` | Option-menu arrow block fill; neutral control base where a fill token is required |
| `GREY_HOVER` | `#141414` | Option-menu arrow block hover |
| `ACCENT_TINT` | `#260707` | Selected tag chip fill (red tint at 15% over black) |
| `ACCENT_LINE` | `#991B1B` | Receded red rules (inactive selection rule, subtle separators) |

### Text

| Token | Value | Used for |
| --- | --- | --- |
| `TEXT_BRIGHT` | `#FFFFFF` | Titles, active labels, primary text, selected values |
| `TEXT_SECONDARY` | `#B8B8B8` | Body copy, dialog copy, input text, checkbox labels, neutral status |
| `TEXT_DIM` | `#949494` | Field labels, hints, captions, section headers, footer stop text |
| `TEXT_DISABLED` | `#5C5C5C` | Disabled control labels only |

### Accent, focus and selection

| Token | Value | Used for |
| --- | --- | --- |
| `ACCENT` | `#FF2D2D` | Nilvarcus Red: focus, selection, active mode, primary hover, destructive border/text, recording/error markers |
| `ACCENT_HOVER` | `#FF5A5A` | Hover on red fills and red borders |
| `FOCUS` | `#FF2D2D` | Keyboard focus highlight (2px) |
| `ON_ACCENT` | `#000000` | Text and glyphs on red or white fills |

### Semantic indicators

Semantic hues are fixed and never replaced by user colors. They appear as markers, short rules, borders and short status text — not large panel fills. Every state also carries a text label.

| Token | Value | Meaning |
| --- | --- | --- |
| `GREEN` | `#6EE787` | Available, running, completed, success, normal input level |
| `AMBER` | `#FFB000` | Pending replay, paused, connecting/waiting, warning |
| `RED` | `#FF2D2D` | Error, unavailable, recording, destructive border/text |
| `RED_HOVER` | `#FF5A5A` | Destructive hover fill (black text) |

### App-specific fixed colors

| Token | Value | Used for |
| --- | --- | --- |
| `VIOLET` | `#B388FF` | Replay identity marker/text: replay row leading rule, 🎬 glyph, replay-saved status |
| `VIOLET_HOVER` | `#5E3A99` | Hover fill behind the 🎬 plain-tk icon button (white glyph contrast `8.26:1`) |

User-defined tag colors (`keybinds.json` `tags` and the tag-manager palette) are **data**, not theme tokens. They never fill a text-bearing chip, row or label. They appear only as a 3px leading rule or a 6px square marker on a neutral `BG_PANEL_RAISED` chip; chip text is always `TEXT_BRIGHT`/`TEXT_SECONDARY` on black and selection is shown with `ACCENT` border/fill and text/marker glyphs, never by changing text to a user color.

## Typography

Families, bundled locally and registered at startup (see [UX-RESTYLE-PLAN.md](UX-RESTYLE-PLAN.md) Phase 2):

- **Display and body:** `Inter` (fallback `Segoe UI`).
- **Technical and code:** `DM Mono` (fallback `Consolas`).

Tk font weights collapse to normal/bold and Tk has no letter-spacing. Uppercase plus family/size carries the technical look where copy is already uppercase; tracking cannot be reproduced. Font tokens keep the tuple shape `(family, size, weight?)` so widgets stay unchanged.

| Role | Token | Family | Size | Weight | Where |
| --- | --- | --- | --- | --- | --- |
| Title / screen title | `FONT_TITLE` | Inter | 16 | bold | Dialog titles, any future window title; currently unused |
| Section label / subtitle | `FONT_SUBTITLE` | DM Mono | 11 | bold | Dialog/prompt headings, section headings, `■ REC`/`■ PAUSED` indicator |
| Field label / hint / small control | `FONT_SMALL` | DM Mono | 10 | normal | Field labels, hints, status, footer, metadata, small labels |
| Body / input / dialog copy | `FONT_BODY` | Inter | 12 | normal | Entries, empty-state copy, label/tag chip text, tag names, dialog copy |
| Row / technical line | `FONT_ROW` | DM Mono | 11 | normal | Timestamp/replay row main line, paths/ref/time/state |
| Primary control label | `FONT_BUTTON` | DM Mono | 11 | bold | Main toolbar/action buttons, dialog primary/cancel buttons |
| Small control label | `FONT_BUTTON_SMALL` | DM Mono | 10 | bold | Small dialog/row/chip buttons and metadata |
| Timer digits | `FONT_TIMER` | DM Mono | 20 | bold | Header clock |

Rules:

- Never uppercase or otherwise transform user content: labels, tag names, project names, filenames, paths, OBS recording names, error messages, status sentences. Existing copy strings stay verbatim; the only uppercase text is text already written uppercase in source or added as a non-copy glyph.
- No chrome text below 10px. Body content is at least 12px.
- `FONT_FAMILY` stays `"Inter"`; `FONT_MONO_FAMILY` (new) is `"DM Mono"`.
- Font family resolution uses the bundled family when loaded, otherwise the fallback; tokens are resolved once at startup before widgets are built.

## Spacing, geometry and states

- **Grid:** 4px base; steps 4, 8, 12, 16, 24, 32. Existing widget padding metrics are preserved in the restyle.
- **Radius:** `RADIUS_PANEL = 0`, `RADIUS_CONTROL = 0`. Both tokens stay in `Theme` so widgets keep referencing them and future rounding cannot leak in.
- **Window metrics:** `720x560`, minimum `600x460`. Overlay desired sizes: Tag manager `430x540`, Settings `540x450`, Timestamp edit `440x540`, Manual timestamp `360x190`; clamped to window minus 24px exactly as today. Recent popup sizing formula unchanged.
- **Control heights:** keep current values (28px project entry/actions, 26px filter/settings tabs, 22–24px small dialog buttons, 34px recent rows, 16×16 missing-audio checkbox, 10px mic bar, 26/28px dialog actions). This restyle does not change layout metrics.
- **Borders:** panels use `border_width=1`, `border_color=Theme.DIVIDER`; the overlay dialog card uses `border_width=2`, `border_color=Theme.TEXT_BRIGHT`. A 2px white top rule is a 2px-tall frame/strip at the panel's top edge, not extra padding that shifts controls.
- **States:** hover is instant. Disabled labels use `TEXT_DISABLED`; disabled buttons keep black fill, `DIVIDER` border and `TEXT_DISABLED` label. Semantic indicator states always include their text label.
- **Focus:** add a shared `apply_focus(widget, surround=Theme.BG_WINDOW)` helper that sets `highlightthickness=2`, `highlightcolor=Theme.FOCUS`, `highlightbackground=<parent fill>` and preserves existing bindings/takefocus/tab order. Plain-tk list icon buttons intentionally keep `takefocus=0` and are out of the tab path; the row click target and toolbar/dialog controls that can take focus must show the 2px red focus outline when focused. Focus is never removed or replaced by hover.
- **No motion:** no animated widths, slides, fades or delays.

## CTk/Tk limits

The following Teleprompter effects are unavailable in CTk/Tk and are explicitly out of scope:

- **Ambient grid background** — omitted (opaque Tk frames).
- **CSS transitions** — omitted; hover/selection changes are instant.
- **Letter-spacing / tracking** — omitted; family weight and natural mono spacing carry it.
- **Per-state text color on hover** — CTkButton keeps one `text_color`. Primary white-fill buttons use black text in both normal and red-hover states. Destructive outlined buttons swap their label to `ON_ACCENT` on `<Enter>`/`<Leave>` through a small helper in `ui_theme.py`.
- **Left-only/top-only borders** — CTk frames have uniform borders. Use 2px strip frames (top rule on panels, left rule on replay/selected rows) or plain-tk strips in list rows; strip widgets must not change geometry/padding.
- **Square scrollbar thumb ends** — `CTkScrollableFrame`/`CTkScrollbar` expose colors only; set black track, `DIVIDER` thumb and `BORDER_STRONG` hover, and accept CTk's canvas thumb shape.
- **CTkCheckBox checkmark and dropdown internals** — colors and `corner_radius=0` are settable; internal canvas drawing may keep minor platform/CTk shape artifacts.
- **CTkOptionMenu popup list** — colors are partially exposed (`fg_color`, `button_color`, `button_hover_color`, dropdown colors); accept remaining native/CTk menu chrome.
- **Native Windows/Tk surfaces** — title bars, file pickers, color chooser and `messagebox` dialogs stay native and unstyled.
- **Plain-tk widgets** — no `corner_radius`, no CTk hover engine; style via Tk `bg`/`fg`/`activebackground`/`activeforeground`/`disabledforeground` and the same tokens. Do not reintroduce CTk wrappers in list rows.

## Components

Every interactive control keeps its current label/copy, command, size and state logic. Hover never replaces focus.

### Shared button model

| Kind | Fill / border / label | Hover | Used for |
| --- | --- | --- | --- |
| Primary | `#FFFFFF` fill, 1px `TEXT_BRIGHT` border, `ON_ACCENT` black label | `ACCENT` fill, `ON_ACCENT` black label | Set project, New timestamp, timer Start, dialog Save/Add/Create, settings Save OBS settings, Connect OBS when actionable |
| Secondary | `BTN_SURFACE` black fill, 1px `BORDER_STRONG` border, `TEXT_BRIGHT` label | `BTN_SURFACE_HOVER` `#141414` fill | Tags, Settings, Manual, Pause, Cancel/Close/Cancel edit, Browse, Refresh, Show/Hide, Screenshot, New tag, Re-record, takes play/Use, tag Edit, Custom… |
| Destructive | black fill, 1px `RED` border, `RED` label | `RED_HOVER` fill + `ON_ACCENT` black label (helper swap) | Stop timer, row ✕ delete, recent 🗑, delete take/tag, Stop re-record; OBS Disconnect uses secondary until hover, not destructive fill |
| Active/toggle | Selected tab: `ACCENT` fill + `ON_ACCENT` text. Selected tag chip: `ACCENT_TINT` fill + 2px `ACCENT` border/rule. | `ACCENT_HOVER` on filled tabs; `BG_PANEL_RAISED` on tinted chips | Selected Settings tab, selected tag chip |

Button copy and glyphs stay as-is (e.g. `＋ New timestamp [F15]`, `■ Stop timer`, `Add tag`, `Create`). Primary treatment is visual only; disabled states use the disabled contract.

### Shared inputs, checkboxes and selects

- Entries: black (`BG_ENTRY`) fill, 1px `DIVIDER` border, `corner_radius=0`, `TEXT_SECONDARY`/`TEXT_BRIGHT` value text, `TEXT_DIM` placeholder, 2px `FOCUS` highlight when focused (surround matching parent). Hover border `BORDER_STRONG`. Applies to project name, filter, tag name, settings host/port/password, edit label/time, manual time.
- Option menu: black fill, 1px `DIVIDER` border, square, `TEXT_BRIGHT` value, arrow block `GREY`/`GREY_HOVER`; dropdown list black with `BG_PANEL_RAISED` hover and bright text.
- Checkbox: square indicator (`corner_radius=0`), unchecked `BORDER_STRONG` border on black, checked `ACCENT` fill with black checkmark, label `TEXT_SECONDARY`; `Missing audio` 16×16 and `Auto-connect & reconnect` default indicator keep their current sizes.
- Focus wiring through `apply_focus` on entries/menus/checkboxes/buttons in the existing tab path; no new tab stops.

### Header

- Flat black (`BG_SURFACE`) bar, `corner_radius=0`, 1px `DIVIDER` bottom rule; no new title copy.
- `rec_indicator_label`: square `■ REC N` / `■ PAUSED N` (the `●` glyph in the current string becomes `■` as a visual marker update; text wording stays), `GREEN` when recording, `AMBER` when paused.
- `clock_label`: `FONT_TIMER` (`DM Mono` 20 bold), `TEXT_BRIGHT` (no crimson); text unchanged.
- `obs_status_label`: square `■` marker prefix plus current OBS text, `FONT_SMALL`, `GREEN` connected, `AMBER` connecting/waiting, `RED` disconnected/auth failed/error.
- Tags and Settings: small secondary outlined buttons (black fill, `BORDER_STRONG` border, white label, `#141414` hover), square.

### Project controls

- "Project" label `FONT_SMALL` `TEXT_DIM`.
- Project entry: shared input treatment, height 28, `FONT_BODY`; recent popup behavior unchanged.
- "Set project" button: primary white fill/black label/red hover, height 28, `FONT_BUTTON`, square; no change to width or placement.

### Search/filter/action toolbar

- Filter row: `🔍` retained as functional glyph (`TEXT_DIM`); filter entry shared input, height 26, `FONT_SMALL`; missing-audio checkbox square, `TEXT_SECONDARY` label.
- Action row:
  - Timer toggle: when stopped, secondary outlined `▶ Start timer`; when running, destructive outlined `■ Stop timer`; disabled uses the disabled contract. Green/red semantic fills on this action button are removed so red remains signal not decoration; state is still legible from text + treatment.
  - Pause: secondary outlined `⏸ Pause`; when available and paused, `▶ Resume` uses primary/active treatment; OBS-driven disabled uses disabled contract.
  - New timestamp: primary white fill, black label, red hover; disabled state uses disabled tokens; copy/hotkey label unchanged.
  - Manual: secondary outlined.
- All toolbar buttons square, existing dimensions unchanged.

### Timestamp list, section headers and rows

- List container: black `BG_WINDOW`/`BG_ENTRY` fill, 1px `DIVIDER` border, square; scrollbar black track, `DIVIDER` thumb, `BORDER_STRONG` hover. Internal canvas `yscrollincrement=4` unchanged.
- Empty placeholder: `FONT_BODY` `TEXT_DIM`, centered, wrap 520, no illustration. Contextual copy unchanged.
- Section headers: plain-tk frame/label on `BG_ENTRY`/black, `FONT_SMALL`/`FONT_BUTTON_SMALL` DM Mono, `TEXT_DIM` or `GREEN` for the live recording with a square `■` marker instead of `●`; the 📼 button on recording headers is a plain-tk square secondary icon (`BG_PANEL_RAISED` fill, white glyph, `BTN_SURFACE_HOVER` hover, disabled foreground `TEXT_DISABLED`). Header text and count copy unchanged.
- Recording stop footer: plain-tk label on black, DM Mono `FONT_SMALL`, `TEXT_DIM`; `■ Recording stopped — MM:SS` unchanged.
- Rows: keep plain-tk frames/labels/buttons, square, no borders; default fill black (`BG_ENTRY`), with a fixed 2px leading strip:
  - Normal timestamp row: transparent/black leading spacer; hover not required (rows are not button-like); whole-row click unchanged.
  - Replay row: 2px `VIOLET` leading rule marker (replay identity), preserving state dot/text colors. The `🎬` icon retains its functional glyph/tooltip role, colored `VIOLET`/white on neutral fill with `VIOLET_HOVER` hover.
- Row status marker (`dot` label): replace round `●` with square `■` in the **same tk.Label** so `dot.cget("fg")` and widget attributes stay intact. Color mapping:
  - Timestamp pending: `GREY` (neutral marker) + `TEXT_DIM` label.
  - Recording: `RED` marker + `RED` label.
  - Error: `RED` marker + `RED` label.
  - Completed: `GREEN` marker + `TEXT_BRIGHT` label.
  - Playing/active: `ACCENT` marker + `TEXT_BRIGHT` label (text still carries `■ stop`).
  - Replay pending: `AMBER` marker + `AMBER` label (smoke-test contract).
  - Replay recording/error: `RED`; completed: `GREEN` + `TEXT_BRIGHT`; playing: `ACCENT` + `TEXT_BRIGHT`.
- Row main line: `FONT_ROW` DM Mono 11, `TEXT_BRIGHT`/`TEXT_DIM`/semantic as above; text strings unchanged.
- Inline label chip: neutral black/`BG_PANEL_RAISED` chip, `FONT_BODY` Inter 12, `TEXT_BRIGHT` (label content never transformed).
- Inline tag chips: neutral `BG_PANEL_RAISED` chip with 1px `DIVIDER` border, `TEXT_BRIGHT` Inter 12 text; user tag color appears only as a 3px leading rule inside the chip. Overflow `+N` and `🎙 N takes` chips: neutral, DM Mono `FONT_BUTTON_SMALL`, `TEXT_DIM`, no user color. Maximum 3 tag chips unchanged.
- Row action icon buttons (`_flat_icon_button`, plain Tk): square, `BG_PANEL_RAISED` fill, white glyph, hover background `BTN_SURFACE_HOVER` for neutral actions (📷, ⏩, 🎙, ✎, 📼), `VIOLET_HOVER` for 🎬, and `RED_HOVER` for destructive ✕; take `■ Stop` uses `RED` fill with `RED_HOVER` hover. Disabled foreground `TEXT_DISABLED`. Keep `padx=3`, `pady=1`, `bd=0`, `highlightthickness=0`, `takefocus=0`, and glyph size logic.

### Footer, status line and microphone meter

- Footer transparent on black.
- Status label: `FONT_SMALL` DM Mono 10, default `TEXT_DIM`; runtime colors map to semantic tokens: success/completed/deletion → `GREEN`; warning/paused/screenshot issue/missing replay → `AMBER`; error/failure → `RED`; informational/neutral/playing/settings saved → `TEXT_SECONDARY`; replay logged → `VIOLET`. `CRIMSON`/`BLUE` status calls are re-pointed to these roles; status copy unchanged.
- Mic meter frame (recording only): `🎤` functional glyph `TEXT_DIM`, mic bar square (`corner_radius=0`), 10px tall, black track with 1px `DIVIDER` border, fill `GREEN` (current fixed level color; no new thresholds), 120px width unchanged.
- Meter poll cadence (120 ms) and discard behavior unchanged.

### Recent-projects popup

- Borderless `Toplevel`, black `BG_SURFACE`, square (`corner_radius=0`), 1px `DIVIDER` border; sizing/placement/anchoring unchanged.
- Header "Recent projects" `FONT_SMALL` `TEXT_DIM`.
- Rows: project button black/`BG_PANEL_RAISED`, 1px `DIVIDER`, `FONT_SMALL`, `TEXT_BRIGHT` normal / `TEXT_DIM` folder missing, hover `#141414`; rename ✎ secondary icon button, delete 🗑 destructive icon button (red border/text, red hover fill with black glyph via helper), square 34px buttons. Counts/copy unchanged.

### Overlay dialogs (shared chrome)

- Backdrop: `BG_WINDOW` black (opaque; existing blocking/grab behavior), card black `BG_SURFACE`, `corner_radius=0`, 2px `TEXT_BRIGHT` frame with existing desired sizes/clamping/centering.
- Titles `FONT_SUBTITLE`/`FONT_TITLE` depending on existing token; body/labels `FONT_SMALL`/`FONT_BODY`; all buttons via shared button model; entries via shared input treatment; scrollable regions transparent/black with styled scrollbars.
- Escape/Return routing, overlay stack, grab, focus and rebuild behavior unchanged.

### Tag manager

- Title/hint: existing copy, `FONT_SUBTITLE`/`FONT_SMALL`, `TEXT_BRIGHT`/`TEXT_DIM`; card square black.
- Tag list: `BG_PANEL_RAISED` neutral rows, 1px `DIVIDER`; color display becomes a 16px square marker (`corner_radius=0`) with the user color plus a neutral label `#name` in `FONT_BODY` `TEXT_BRIGHT`; Edit secondary, Delete destructive outlined/red hover; empty state unchanged copy, `TEXT_DIM`.
- Form: name entry shared input; Add/Save primary; palette swatches are square color choices with 1px `DIVIDER` border and selected indicator `2px TEXT_BRIGHT` border plus a check/selection mark (not color alone); "Custom…" secondary. Swatch grid positions/sizes unchanged.
- Feedback label `FONT_SMALL` red on error / dim clear.
- Footer: Cancel edit secondary; Close secondary. Copy/behavior unchanged.

### Unified settings

- Header "Settings" `FONT_SUBTITLE` `TEXT_BRIGHT`; `✕` close secondary, red hover + black glyph via helper only if treated destructive; square.
- Tabs General/OBS: square secondary/segmented treatment; selected tab uses `ACCENT` fill with black `ON_ACCENT` label, unselected black with `TEXT_DIM`, hover `BG_PANEL_RAISED`; update tab label colors on selection through a small helper (CTkButton single-text-color workaround). Keep 100×26 sizes, packing and show/hide save-button behavior.
- General: labels `FONT_SMALL` `TEXT_DIM`; device menu shared select; Refresh/Browse/hotkey secondary outlined; folder path `FONT_SMALL`/DM Mono with existing wrap/truncation; hint labels `TEXT_DIM`; all currently default-blue buttons converted.
- OBS: status label uses the OBS state colors (`GREEN`/`AMBER`/`RED`) and square `■` marker; Connect/Disconnect secondary outlined (Disconnect uses secondary/red text treatment, not filled red); Host/Port/Password shared inputs; Show/Hide secondary; auto-connect checkbox square; footer feedback `RED` error / `GREEN` saved; "Save OBS settings" shown only on OBS tab uses primary treatment.
- Scrollable bodies transparent black with styled scrollbars; geometry/modal behavior unchanged.

### Timestamp edit and takes dialog

- Header title `FONT_SUBTITLE` `TEXT_BRIGHT` (copy unchanged); Screenshot button secondary outlined, 118×22, square, disabled `TEXT_DISABLED`/`DIVIDER` (no blue hover).
- Labels/hints/entries shared input treatment; time feedback `RED`; entries keep widths/heights and heights.
- Tags header `＋ New tag` secondary; chips: neutral `BG_PANEL_RAISED` chips with user tag color only as a 3px leading rule; chip text `TEXT_BRIGHT`; selected chip uses `ACCENT_TINT` fill, 2px `ACCENT` border and `TEXT_BRIGHT` text (not the user color as fill); hover `BTN_SURFACE_HOVER`. 4-column grid, chip heights and padding unchanged.
- Audio takes header `🎙 Re-record` secondary; when recording `■ Stop` destructive outlined/red hover; keep text/state lock behavior.
- Takes list: rows neutral `BG_PANEL_RAISED`/black with 1px `DIVIDER` border, square (no 6px radius); active take marker square `■` `GREEN` + `TEXT_BRIGHT`, inactive `TEXT_BRIGHT`; duration `TEXT_DIM`; play/Use/delete secondary icons, delete destructive hover; rows newest-first unchanged.
- Footer: Save primary white/black label/red hover; Cancel secondary outlined; sizes/order/copy unchanged. No green fills, no `#000000` literal text outside tokens.

### Manual timestamp dialog

- Title "Time position" `FONT_SUBTITLE` `TEXT_BRIGHT`; hint `FONT_SMALL` `TEXT_DIM`; time entry shared input; Cancel secondary; Create primary white fill/black label/red hover; square, existing 360×190 size and placement.

### Native dialogs

Native Tk `messagebox`, `filedialog` and `colorchooser` stay native and are out of scope; parents and copy do not change. Windows title bars/window controls are out of scope.

### Scrollbars

`CTkScrollableFrame` scrollbars use black track, `DIVIDER` thumb, `BORDER_STRONG` hover across timestamp list, tag manager list, settings tabs and takes list. Square thumb ends are not exposed by CTk (see limits).

## Screens

1. **Main window:** black header with square REC/OBS markers, white mono clock, secondary Tags/Settings; project entry + primary/secondary Set project; two-row toolbar with square filter/checkbox and primary/secondary/destructive actions; black square list with square row markers, neutral chips with colored tag markers, violet replay rules and plain-tk square icons; footer status line + square green mic meter when recording.
2. **Recent projects popup:** black square borderless panel with neutral rows, secondary rename, destructive delete, counts preserved.
3. **Tag manager:** black square 430×540 card; neutral tag list with small color markers; shared inputs/primary/secondary/destructive buttons; square palette swatches with non-color-alone selection.
4. **Settings:** black square 540×450 card; red-selected tabs; shared inputs/checkbox; neutral OBS status marker; primary Save OBS settings only on OBS tab.
5. **Timestamp edit/takes:** black square 440×540 card; neutral tag chips with user-color markers and accent selection; neutral square take rows; primary Save / secondary Cancel.
6. **Manual timestamp:** black square 360×190 card; shared input; primary Create / secondary Cancel.
7. **Minimum size (600×460):** same layout/metrics and no new overlap/clipping; overlay cards clamp to window minus 24px as today; list rows keep ellipsis rules and action icons in place.

## Accessibility contract

Normal-text pairs meet 4.5:1 or better on black:

- white on black `21.00:1`; `TEXT_SECONDARY` `#B8B8B8` on black `10.59:1`; `TEXT_DIM` `#949494` on black `6.92:1`.
- black on white `21.00:1`; black on `ACCENT` `#FF2D2D` `5.67:1`; black on `ACCENT_HOVER` `#FF5A5A` `6.86:1`.
- `GREEN` on black `13.44:1`; `AMBER` on black `11.46:1`; `RED` on black `5.67:1`; `VIOLET` on black `7.88:1`; white on `VIOLET_HOVER` `8.26:1`.
- `ACCENT_TINT` `#260707` with white text `18.8:1`; with `TEXT_SECONDARY` `9.49:1`; `ACCENT_LINE` is decorative only, not text.
- `TEXT_DISABLED` (`#5C5C5C` on black, `3.14:1`) is below 4.5:1 and is limited to disabled labels; it never carries instructions, active states or required guidance.

- Color is never the only signal: OBS states, REC/PAUSED, row status, replay identity, take active state, tag selection and disabled controls all carry text/glyph markers; tag and replay identity add a shape (marker/rule) as well as color.
- Keyboard focus remains visible (2px red Tk highlight) on focusable controls; plain-tk icon buttons that intentionally stay out of the tab path are not made tabbable by the restyle.
- User tag colors may fail contrast as text/background; the design forbids using them for text or text backgrounds, so no contrast requirement depends on user data.
- Native dialogs keep OS/Tk accessibility.

## Non-goals

- No personalization: no signal hue presets, density modes, identity settings, theme picker or `keybinds.json` appearance schema.
- No light theme, free color picker for chrome, themes, transparency or glass.
- No layout, bounds, copy, persistence, keyboard, flow or behavior changes; window stays `720x560` with `600x460` minimum, dialogs keep their current desired sizes and clamping.
- No ambient grid, animation, transitions, shadows, gradients or rounded corners.
- No restyling of native `messagebox`, `filedialog`, `colorchooser` or Windows title bars.
- No new controls, separators with behavior, tooltips, shortcuts or dialogs.

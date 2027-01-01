# UX audit: current GUI vs Teleprompter target

Read-only snapshot of the Clickable Timestamp Recorder GUI appearance before the Teleprompter restyle, prepared as a gap register for [UX-DESIGN.md](UX-DESIGN.md) and [UX-RESTYLE-PLAN.md](UX-RESTYLE-PLAN.md). **This is historical current-state evidence, not the target specification and not a description of the current GUI.** It records the working tree as audited, including uncommitted changes; later GUI changes must update this document rather than treating it as live documentation.

> **Post-restyle status:** the Teleprompter restyle described in [UX-RESTYLE-PLAN.md](UX-RESTYLE-PLAN.md) is implemented and verified; see that document's outcome section. The evidence below remains the pre-restyle audit.

Scope: the visual styling of `timestamp_gui.py` (main window, timestamp list, footer, recent-projects popup and the four in-window modal overlays) plus the native dialogs it invokes. Non-visual behavior is out of scope except where it constrains a restyle.

## Summary

**Status (historical, pre-restyle):** the GUI used an inline, near-black palette with crimson, green, blue and violet accents, mixed rounded geometry, Segoe UI typography and a mix of explicit `Theme` colors, hard-coded literals and unconfigured CustomTkinter defaults. The Teleprompter target is specified only in [UX-DESIGN.md](UX-DESIGN.md); it had not been applied at audit time.

The app already centralizes most colors and font tuples in an inline `Theme` class, and its dense timestamp rows are deliberately plain Tk for performance. It is functionally complete and keyboard-operable, but has no shared focus-ring helper, no bundled fonts, no duplicated-accent system, and several widgets that fall back to CTk's default blue theme.

## Current implementation facts

### Runtime and token source (`timestamp_gui.py`)

- `main()` calls `ctk.set_appearance_mode("Dark")` and `ctk.set_default_color_theme("blue")` before creating `ctk.CTk()`.
- The root window is configured with `fg_color=Theme.BG_DARKEST`; geometry is `720x560`, minimum `600x460`.
- `Theme` is an inline class in `timestamp_gui.py` (lines 83–112). There is no `ui_theme.py`, no asset directory and no font registration.
- Hard-coded literals remain outside `Theme`: `DEFAULT_TAGS` (`#FF5252`, `#FFAB00`, `#448AFF`), the `TagManagerDialog.PALETTE` swatch list, swatch borders `#000000`/`#FFFFFF`, and `text_color="#000000"` on green primary buttons.
- Icons are emoji/text glyphs: `🔍`, `🏷`, `⚙`, `＋`, `▶`, `■`, `⏸`, `🎤`, `🎙`, `📷`, `⏩`, `📼`, `🎬`, `✎`, `✕`, `🗑`, `★`, `●`.

### Token values (`Theme`)

| Token | Current value | Current use |
| --- | --- | --- |
| `BG_DARKEST` | `#0A0A0A` | Root and overlay backdrop |
| `BG_SURFACE` | `#141414` | Header, list frame, overlay card, recent popup |
| `BG_ENTRY` | `#1A1A1A` | Timestamp list canvas, plain-tk row/header/footer fill, recent-row buttons, tag list, mic meter track |
| `CRIMSON` | `#DC143C` | Clock digits, New timestamp button, Manual Create button, recent-project deletion status |
| `CRIMSON_HOVER` | `#B8112F` | New timestamp hover, recent delete-recent hover, Manual Create hover |
| `GREEN` | `#00E676` | REC indicator, OBS connected, completed markers/text, timer Start fill, dialog Save/Add fills, mic meter fill, success status |
| `GREEN_HOVER` | `#00C853` | Timer Start hover, dialog Save/Add hover |
| `BLUE` | `#448AFF` | Informational status text (project ready, saved, playing, manual created, deleted take, OBS settings saved) and playing-row marker/text |
| `BLUE_HOVER` | `#2962FF` | Screenshot button hover in edit dialog; plain-tk 📷 hover uses `Theme.BLUE_HOVER` |
| `RED` | `#FF5252` | Error text/markers, OBS failure states, recording rows, destructive Stop fill, overlay close hover, error feedback |
| `RED_HOVER` | `#D32F2F` | Stop/Delete hover fills |
| `AMBER` | `#FFAB00` | Paused indicator, OBS connecting/waiting, warnings, pending replay rows |
| `GREY` | `#616161` | Pause, Manual, Cancel/Close fills; `TAG_COLOR_FALLBACK`; pending timestamp row marker |
| `GREY_HOVER` | `#424242` | Pause/Manual/Cancel/Close hover |
| `VIOLET` | `#AB47BC` | Replay-saved status text |
| `VIOLET_HOVER` | `#8E24AA` | Replay 🎬 icon hover |
| `TEXT_DIM` | `#AAAAAA` | Labels, hints, status default, footer stop text, disabled icon foreground, tag-manager hint |
| `TEXT_BRIGHT` | `#FFFFFF` | Primary text, row labels, chips, button labels |
| `BTN_SURFACE` | `#1C1C1E` | Secondary button fills, plain-tk icon button fill, take rows, tag rows/buttons, edit chips |
| `BTN_SURFACE_HOVER` | `#2C2C2E` | Secondary button hover, plain-tk icon hover, recent-row hover |
| `DIVIDER` | `#2A2A2A` | Overlay card 1px border (only explicit border in the UI) |
| `FONT_FAMILY` | `"Segoe UI"` | Base family for all font tokens |
| `FONT_TITLE` | `("Segoe UI", 16, "bold")` | Defined, not used in the current GUI |
| `FONT_SUBTITLE` | `("Segoe UI", 13, "bold")` | Dialog titles |
| `FONT_BODY` | `("Segoe UI", 12)` | Project entry, empty-state text, dialog entries, tag names |
| `FONT_ROW` | `("Segoe UI", 11)` | Timestamp-row main line |
| `FONT_SMALL` | `("Segoe UI", 10)` | Labels, hints, buttons, chips, status, footer, plain-tk icons and section headers |
| `FONT_BUTTON` | `("Segoe UI", 12, "bold")` | Main toolbar/action buttons and dialog primary/cancel buttons |
| `FONT_BUTTON_SMALL` | `("Segoe UI", 11)` | Defined, not used in the current GUI |

Font overrides outside the tokens: `rec_indicator_label` uses `(Theme.FONT_FAMILY, 11, "bold")` and `clock_label` uses `(Theme.FONT_FAMILY, 18, "bold")`. No `Consolas` family is used in this app.

### CTk default-theme widgets

Many widgets pass no color parameters and therefore render the CTk `blue` dark-theme defaults instead of `Theme` values (dark values shown):

| Widget | Where it falls back to defaults | Dark-theme default values |
| --- | --- | --- |
| `CTkButton` | "Set project"; Settings tabs/Refresh/Browse/hotkey/Save OBS settings/Connect OBS/Show; some dialog buttons | radius `6`, fill `#1F6AA5`, hover `#144870`, text `#DCE4EE`, disabled `gray60` |
| `CTkEntry` | Project entry, filter entry, tag name entry, all settings entries, edit/manual entries | radius `6`, 2px border `#565B5E`, fill `#343638`, text `#DCE4EE`, placeholder `gray62` |
| `CTkCheckBox` | "Missing audio" toggle, "Auto-connect & reconnect" | radius `6`, fill `#1F6AA5`, border `#949A9F`, text `#DCE4EE` |
| `CTkOptionMenu` | Settings microphone menu | radius `6`, fill `#1F6AA5`, arrow block `#144870`, text `#DCE4EE` |
| `CTkProgressBar` | Mic meter inherits default radius despite explicit colors | radius `1000` (pill) |
| `CTkScrollableFrame` scrollbar | Timestamp list, tag list, settings tabs, takes list | default CTk scrollbar colors/radius |
| `CTkFrame` | Transparent helper frames and any frame without `fg_color` | radius `6` (transparent is unaffected visually) |

### Hard-coded radii

| Value | Location |
| --- | --- |
| `12` | Header frame, list frame, `OverlayDialog.card` |
| `10` | Recent-projects popup |
| `8` | Timestamp scrollable frame |
| `6` | Tag color swatches, take rows |
| `5` | Tag-manager color square label |
| `1000` (default) | Mic progress bar |
| `6` (default) | All unconfigured CTk buttons, entries, checkboxes, option menus and frames |
| none (square) | Plain-tk row frames/labels/buttons/headers/footer, which set `bd=0`/`highlightthickness=0` and have no rounded corners |

### Typography, geometry and focus

| Area | Current treatment | Target mismatch |
| --- | --- | --- |
| Fonts | Segoe UI only; title/subtitle/body/row/small/button roles; two ad-hoc header tuples; no bundled fonts | Target is Inter display/body and DM Mono technical/labels/controls/time/status, bundled with fallbacks |
| Window | `720x560`, min `600x460` | Target keeps these exact metrics |
| Overlay cards | Desired sizes fixed per dialog, clamped to window minus 24px; centered with `place` | Target keeps sizes/placement |
| Focus | No shared focus helper; CTk/Tk defaults; plain-tk icon buttons use `takefocus=0` and never take keyboard focus | Target adds a 2px red focus contract for controls that can take focus, without changing tab behavior |
| Elevation | Near-black `BG_SURFACE` frames on `BG_DARKEST` root with 12px rounding; only overlay cards have a 1px border | Target is pure black stages, `#0A0A0A` raised strips and `#262626` 1px rules |
| Scrollbars | CTk defaults | Target is black track, `#262626` thumb, `#999999` hover |

## Surface inventory

### Main window header (`_create_header`)

- Rounded `BG_SURFACE` frame (`corner_radius=12`), row 0 of root, padding 14/6.
- `rec_indicator_label`: `● REC N` / `● PAUSED N`, 11 bold, green/amber; text set by `_update_clock`.
- `clock_label`: `HH:MM:SS`, 18 bold, crimson.
- `obs_status_label`: `●` marker plus OBS status text, `FONT_SMALL`; colors driven by `_obs_display` (green connected, amber connecting/waiting, red disconnected/auth/error).
- `tags_manage_button`: `🏷 Tags`, 64×26, `BTN_SURFACE`/`BTN_SURFACE_HOVER`, `FONT_SMALL`.
- `obs_settings_button`: `⚙ Settings`, 80×26, same secondary treatment.

### Project controls (`_create_controls`)

- Transparent row with a "Project" label (`FONT_SMALL`, `TEXT_DIM`), `project_name_entry` (CTk default entry styling, height 28, `FONT_BODY`) and "Set project" button (CTk default blue theme, 86×28, `FONT_BUTTON`).
- Clicking the entry opens the recent-projects popup; typing/escape closes it.

### Search/filter/action toolbar (`_create_timestamp_list`)

- Rounded `BG_SURFACE` list frame (`corner_radius=12`), row 2 of root.
- Filter row: `🔍` label (`FONT_SMALL`, `TEXT_DIM`) + `filter_entry` (CTk defaults, height 26, width 200, `FONT_SMALL`, placeholder "Filter by label, tag, time…").
- `missing_audio_checkbox`: CTk default checkbox, label `FONT_SMALL`, box 16×16, text "Missing audio".
- Action row: `timer_toggle_button` (`▶ Start timer` / `■ Stop timer`, 104×28, `FONT_BUTTON`, green fill/green-hover when stopped, red fill/red-hover when running, disabled without session); `pause_button` (`⏸ Pause` / `▶ Resume`, 80×28, grey when OBS-driven/disabled, `BTN_SURFACE` when available, green when resuming); `new_timestamp_button` (`＋ New timestamp [hotkey]`, 186×28, `FONT_BUTTON`, crimson fill, disabled without a running unpaused timer); `manual_timestamp_button` (`＋ Manual`, 84×28, `FONT_BUTTON`, grey fill, disabled without session).
- Buttons use explicit `Theme` fills/hovers but CTk default corner radius (6).

### Timestamp list, section headers and rows

- `timestamp_list`: `CTkScrollableFrame`, `BG_ENTRY` fill (`corner_radius=8`), default CTk scrollbar; internal canvas `yscrollincrement=4` for wider wheel scrolling.
- Empty placeholder: `CTkLabel`, `FONT_BODY`, `TEXT_DIM`, centered, wraplength 520.
- Section headers (`_create_header_widgets`): plain `tk.Frame`/`tk.Label` on `BG_ENTRY`; label uses `FONT_SMALL`, text color `GREEN` with `● ` prefix when live recording, else `TEXT_DIM`; optional `📼` plain-tk icon button (`BTN_SURFACE` fill, green hover, white glyph, disabled `TEXT_DIM` foreground).
- Recording stop footer: plain `tk.Label` on `BG_ENTRY`, `FONT_SMALL`, `TEXT_DIM`, text `■ Recording stopped — MM:SS`.
- Timestamp/replay rows (`_create_row_widgets`): plain `tk.Frame`/`tk.Label` on `BG_ENTRY`, no borders/highlight, clickable as a whole. Column 0 status dot is a `●` `tk.Label` (`FONT_SMALL`); column 1 main line uses `FONT_ROW`; column 2 inline chips; column 3 plain-tk icon buttons (`_flat_icon_button`: `FONT_SMALL`, `BTN_SURFACE` fill, white glyph, active background per action, disabled foreground `TEXT_DIM`, `takefocus=0`, square with no hover relief).
- Row actions: timestamps show 📷 (blue hover), ⏩ (green hover), 🎙 (secondary hover, hidden until audio exists; `■ Stop` red while recording), ✎ (secondary hover), ✕ (red hover); replays show 🎬 (violet hover), 🎙, ✎, ✕.
- Inline chips (`_rebuild_meta_chips`): plain `tk.Label`, `FONT_SMALL`. Label chip is `TEXT_BRIGHT` on `BG_ENTRY`; tag chips use `TEXT_BRIGHT` on the **user-defined tag color**; `+N` overflow and `🎙 N takes` use `TEXT_DIM` on `BG_ENTRY`. Maximum 3 visible tag chips.
- Row state colors (`_entry_state_colors`): timestamp pending `(GREY, TEXT_DIM)`, recording `(RED, RED)`, error `(RED, RED)`, completed `(GREEN, TEXT_BRIGHT)`, playing `(BLUE, BLUE)`; replay pending `(AMBER, AMBER)`, recording/error `(RED, RED)`, completed `(GREEN, TEXT_BRIGHT)`, playing `(BLUE, BLUE)`.

### Footer, status line and microphone meter (`_create_footer`)

- Transparent footer row, padding 16/14.
- `status_label`: left-aligned, `FONT_SMALL`, default `TEXT_DIM`; recolored at runtime with `_set_status(message, color)` using `GREEN`, `BLUE`, `AMBER`, `RED`, `CRIMSON`, theme default `TEXT_DIM`.
- `mic_meter_frame` (shown only while recording): `🎤` label (`FONT_SMALL`, `TEXT_DIM`) + `mic_meter_bar` (`CTkProgressBar`, 120×10, track `BG_ENTRY`, fill `GREEN`; inherits pill radius; polled every 120 ms).

### Recent-projects popup (`_open_recent_popup`, `_render_recent_rows`)

- Borderless `CTkToplevel` (`overrideredirect(True)`), `BG_SURFACE`, `corner_radius=10`; anchored under the project entry, width max(430, entry width), height 48 + rows×38 + 10.
- Header "Recent projects" (`FONT_SMALL`, `TEXT_DIM`).
- Rows: project button (height 34, `FONT_SMALL`, `BG_ENTRY` fill, `BTN_SURFACE_HOVER` hover, `TEXT_BRIGHT` normal / `TEXT_DIM` when folder missing, text shows counts), ✎ rename button (34×34) and 🗑 delete button (34×34, `CRIMSON_HOVER` hover). All CTk default radius (6).

### Overlay dialog base (`OverlayDialog`)

- `CTkFrame` covering the main window as a dimmed-looking backdrop using `BG_DARKEST`; card is `BG_SURFACE`, `corner_radius=12`, 1px `DIVIDER` border, fixed desired width/height clamped to the window.
- No shadows, no title bar; Escape/Return are routed through the app overlay stack. Card descendants mostly use transparent CTk frames with CTk default radii where not specified.

### Tag manager (`TagManagerDialog`, 430×540)

- Title "Tag library" (`FONT_SUBTITLE`, `TEXT_BRIGHT`), explanatory hint (`FONT_SMALL`, `TEXT_DIM`, wrap 380).
- Scrollable tag list: `BG_ENTRY` fill, default radius/scrollbar; rows are transparent frames with a 22×22 color square (`corner_radius=5`, fill = user tag color), "#name" (`FONT_BODY`), Edit/Delete secondary buttons (`FONT_SMALL`, `BTN_SURFACE`; Delete hover `RED_HOVER`), and an empty-state label.
- Form: "Name" label, `name_entry` (CTk default entry styling, `FONT_BODY`), `primary_button` ("Add tag"/"Save changes", green fill, `#000000` text, `FONT_BUTTON`), "Color" label, 12-swatch palette grid (`PALETTE`, 26×26 buttons, `corner_radius=6`, 2px black border, white border when selected) plus "Custom…" secondary button.
- Feedback label (`FONT_SMALL`, `RED` on error, `TEXT_DIM` when clear).
- Footer: cancelled-edit button (`Cancel edit`, grey fill) and Close button (`Close`, grey fill, `FONT_BUTTON`).

### Unified settings (`SettingsDialog`, 540×450)

- Header "Settings" (`FONT_SUBTITLE`, default text color) and `✕` close button (28×28, `BTN_SURFACE`, `RED_HOVER`).
- Tabs General/OBS: two CTk default-blue buttons (100×26); active tab is shown by packing one scrollable frame; no selected-tab color styling.
- General tab: labels via `_label` (`FONT_SMALL`, `TEXT_DIM`); `device_menu` (`CTkOptionMenu`, CTk default blue theme) + Refresh button (default blue); `folder_label` (default CTk label); Browse button (default blue); `hotkey_button` (default blue, disabled while capturing); explanatory labels.
- OBS tab: status label (`refresh_obs_status` uses app `_obs_display` text/color) + `obs_connect_button` (default blue, text Connect OBS/Disconnect/Connecting...); Host/Port entries (CTk defaults); Password entry (CTk defaults, `show="•"`) + Show button (default blue); Auto-connect checkbox (CTk default blue theme).
- Footer: `feedback_label` (`FONT_SMALL`, red error / green saved), `save_button` ("Save OBS settings", default blue, shown only on OBS tab).
- Scrollable tab bodies: transparent `CTkScrollableFrame` with default scrollbars.

### Timestamp edit and takes dialog (`TimestampEditDialog`, 440×540)

- Header title `Timestamp R##-### — HH:MM:SS` (`FONT_SUBTITLE`, `TEXT_BRIGHT`); Screenshot button on the right (118×22, `BTN_SURFACE`, blue hover, disabled without screenshot).
- Label entry (`FONT_BODY`), "Label" hint; time field with "Time (HH:MM:SS, MM:SS, or SS)" hint, `FONT_BODY`, `time_feedback` red text.
- Tags header with optional `＋ New tag` button (92×22, secondary); chip grid 4 columns: CTk buttons (`FONT_SMALL`, height 28). Unselected chips are `BTN_SURFACE`; selected chips take the **user tag color as both fill and hover** with `TEXT_BRIGHT` text.
- Audio takes header with `rerecord_button` (`🎙 Re-record`, 104×22, secondary; becomes `■ Stop` red fill while recording).
- Takes list `CTkScrollableFrame` (height 110, transparent): rows use `BTN_SURFACE` fill, `corner_radius=6`; active take label `● Take N` in `GREEN`, others `TEXT_BRIGHT`; duration `TEXT_DIM`; play/stop `▶`/`■` button, `★ Use` button for inactive takes, `🗑` delete button with `RED_HOVER` hover.
- Footer: Cancel (`GREY`, `FONT_BUTTON`) and Save (green fill, `#000000` text, `FONT_BUTTON`), right-aligned.

### Manual timestamp dialog (`ManualTimestampDialog`, 360×190)

- Title "Time position" (`FONT_SUBTITLE`, `TEXT_BRIGHT`), format hint (`FONT_SMALL`, `TEXT_DIM`), time entry (CTk default entry, `FONT_BODY`, placeholder `00:00:00`).
- Buttons: Cancel (`GREY` fill, `FONT_BUTTON`) and Create (`CRIMSON` fill, `FONT_BUTTON`), right-aligned.

### Native dialogs and pickers

- `messagebox.askyesno/showwarning/showinfo/error`: delete timestamp, delete take, delete tag, recording-active warnings, project-name required, rename/delete confirmations — native Tk dialogs, no styling.
- `filedialog.askdirectory/askopenfilename`: output folder choice, moved-video relink picker.
- `colorchooser.askcolor`: custom tag color picker.
- Windows title bar and window controls remain OS-native.

## Current state and dynamic color map

| Condition | Current color(s) | Notes |
| --- | --- | --- |
| Timer REC | `GREEN` prefix + indicator text | Uses `● REC N` |
| Timer paused | `AMBER` prefix + indicator text | Uses `● PAUSED N` |
| Clock | `CRIMSON` | Constant clock color regardless of state |
| OBS connected | `GREEN` | `● OBS connected` in header/settings |
| OBS connecting/waiting | `AMBER` | `● OBS connecting`, `● Waiting for OBS…` |
| OBS disconnected/auth failed/error | `RED` | `● OBS disconnected`, `● OBS auth failed`, `● OBS error` |
| Status success/saved/complete/delete timestamp/take active | `GREEN` | `_set_status` call sites |
| Status info/ready/playing/rename/deleted take/settings saved | `BLUE` | `_set_status` call sites |
| Status warning/paused/screenshot failed/missing unsaved replay | `AMBER` | `_set_status` call sites |
| Status error/failure | `RED` | `_set_status` call sites |
| Recent project deleted | `CRIMSON` | Only CRIMSON status call site |
| Replay saved | `VIOLET` | Status text |
| Row playing | `BLUE` marker + `BLUE` label | Timestamp and replay rows |
| Replay pending | `AMBER` marker + `AMBER` label | Reviewed by smoke test |
| Recording/error rows | `RED` marker + `RED` label | Recording and error entries |
| Completed rows | `GREEN` marker + `TEXT_BRIGHT` label | Playing overrides with BLUE |
| Pending timestamp row | `GREY` marker + `TEXT_DIM` label | Smoke test does not assert pending timestamp color |
| Mic level | `GREEN` fill on `BG_ENTRY` track | Meter never changes color by level |
| Timer toggle | `GREEN` fill stopped, `RED` fill running | Green/red semantic pull on an action button |

## Mismatch table against target

| Area | Current | Target mismatch |
| --- | --- | --- |
| Surfaces | `BG_DARKEST #0A0A0A`, `BG_SURFACE #141414`, `BG_ENTRY #1A1A1A`, `BTN_SURFACE #1C1C1E` | Target is `#000000` stage/inputs, `#0A0A0A` raised strips, `#262626` rules; current filename/raised tokens differ |
| Accent | `CRIMSON #DC143C`, green/blue/violet actions | Target has one `ACCENT #FF2D2D` with `#FF5A5A` hover and fixed semantic green/amber/red plus separate replay violet; blue/crimson removed |
| Secondary controls | `BTN_SURFACE #1C1C1E`, `BTN_SURFACE_HOVER #2C2C2E`, `GREY #616161` fills; many CTk default-blue buttons | Target secondary is black fill, 1px `#999999` border, white label, `#141414` hover |
| Text | `TEXT_DIM #AAAAAA`, no secondary/disabled tokens | Target `#FFFFFF` bright, `#B8B8B8` secondary, `#949494` dim, `#5C5C5C` disabled |
| Semantics | `GREEN #00E676`, `AMBER #FFAB00`, `RED #FF5252`, `BLUE #448AFF`, `VIOLET #AB47BC`, `CRIMSON` status | Target fixed `#6EE787`, `#FFB000`, `#FF2D2D`, `#FF5A5A`; blue removed (info neutral, playing active accent); replay violet fixed app-specific token |
| Typography | `Segoe UI` tokens; two ad-hoc header tuples; no bundled fonts; no DM Mono | Target Inter display/body + DM Mono technical/labels/controls/time/path/status; bundled with fallbacks; timer token |
| Radii | 12 header/list/cards, 10 popup, 8 list, 6 swatches/takes + CTk defaults 6, progress bar pill | Target `RADIUS_PANEL = 0`, `RADIUS_CONTROL = 0` everywhere |
| Elevation | Rounded near-black frames on `#0A0A0A` root; only overlay card has a border | Target black stages with 1px `#262626` rules and 2px white accents |
| Focus | No shared focus contract; plain-tk icon buttons excluded from focus | Target 2px `#FF2D2D` Tk highlight on focusable controls; existing non-focusable plain-tk action icons may stay out of the tab order |
| Status marks | Round `●` glyphs in header, OBS status, REC, rows | Target square markers; rows must keep the `dot` widget and its `fg` contract |
| Replay marker | Violet only on 🎬 hover and replay-saved status text; rows state-colored | Target adds a dedicated fixed violet replay marker while preserving state colors |
| User tag colors | Tag chips fill with user color and white text; selected edit chips fill with user color | Target user colors appear only as small markers/rules on neutral black chips; selection uses accent border/fill, not user color |
| Timer/OBS action semantic fills | Timer button green/red, New timestamp crimson, Save/Add green, Cancel/Close grey | Target shared primary (white fill), secondary (black outlined), destructive (red outlined) model; semantic colors remain for indicators |
| Scrollbars | CTk defaults | Target black track, `#262626` thumb, `#999999` hover |
| Empty/placeholder states | Plain CTk labels/entries with defaults | Target black framed states, dim text, styled square entries |
| Header title | No product title shown; only state/status/buttons | Target keeps current header content (no new title copy) but flat black with rule |
| Dialog buttons | Mixed explicit green/grey/crimson and default blue | Target shared primary/secondary/destructive button treatments; sizes unchanged |
| Native dialogs | Tk native | Out of scope; unchanged |

## What already works and should be preserved

- **Single token source:** `Theme` in `timestamp_gui.py` holds the color/font vocabulary. Moving it to `ui_theme.py` must keep `timestamp_gui.Theme` available (the GUI smoke test reads `Theme.AMBER/RED/GREEN` and row dot `fg` values).
- **Plain-tk timestamp list:** rows, headers, footers, chips and icon buttons are intentionally plain Tk to keep OS window count and repaint cost low. Restyling must not reintroduce CTk wrappers in list rows. Preserve `_flat_icon_button` sizing via `padx`/`pady`, `takefocus=0`, click forwarding, cached-widget in-place updates and signature skips.
- **Scroll behavior:** `WHEEL_STEP_PX=4`, smart-follow scrolling near bottom, forced scroll on project switch, synchronous layout settling, and filtered-out row caching (`grid_remove`) must stay unchanged.
- **List data contracts:** rows expose `frame`, `dot`, `label`, `meta_frame`, `take_button`, `footage_button`, `shot_button`, `grid_row`, etc.; smoke tests assert `dot.cget("fg")` and `take_button.cget("text")`. Use a square glyph (`■`) in the same `dot` label rather than replacing the label with a frame.
- **Fixed layout metrics:** root `720x560` / min `600x460`; overlay desired sizes Tag 430×540, Settings 540×450, Edit 440×540, Manual 360×190; recent popup sizing formula; control widths/heights; panel padding; root grid weights.
- **Emoji action glyphs:** `🔍 🏷 ⚙ ＋ ▶ ■ ⏸ 🎤 🎙 📷 ⏩ 📼 🎬 ✎ ✕ 🗑 ★` are functional controls and labels, not decoration; keep them (emoji rendering may vary by platform font).
- **User-defined tag colors:** tag colors are data saved in `keybinds.json` and referenced by `DEFAULT_TAGS`; the tag manager palette and custom picker remain. Restyling changes presentation of those colors, not storage or selection logic.
- **Dynamic state mapping:** OBS states, timer REC/PAUSED, row state colors, replay states, and status color call sites are behavior-relevant. Preserve the state-to-color roles (including smoke-tested replay amber/red/green), changing only the token values/semantics documented in UX-DESIGN.
- **Event threading:** OBS/pynput callbacks marshal GUI work through `root.after(0, ...)`; screenshot attach and meter polling use `after`. Theme/font/restyle helpers must remain UI-thread-only and must not add timers or cross-thread widget calls.
- **Copy and workflows:** every label, hint, dialog message, confirmation text and button wording stays unchanged; chrome styling may change font/family/weight but must not rewrite copy.

## Constraints discovered in code and tests

- `scripts/smoke_gui_features.py` imports `timestamp_gui`, instantiates `TimestampApp`, inspects `Theme` colors and row widget attributes (`dot`, `label`, `take_button`, `frame`), and drives real dialogs. Any restyle must keep those attribute names and state contracts.
- `tests/test_timestamp_audio.py` and `tests/test_timestamp_obs.py` are UI-free; `py_compile` covers all four top-level modules.
- `timestamp_gui.py` currently defines `Theme` inline; extracting it must not create circular imports or Tk side effects at import time.
- CTk default `blue` theme provides many current colors (`#1F6AA5` fills, `#343638` entry fills, `#565B5E` entry borders); leaving widgets unconfigured is a mismatch source, not a neutral choice.
- Plain-tk widgets do not support `corner_radius`; square geometry is already native for rows, but hover/focus/active styling must be done through Tk options (`activebackground`, `highlightthickness`, `highlightcolor`) and token values.
- `CTkButton` has a single `text_color` across normal/hover; primary white-fill/black-label buttons and destructive red-outline/red-label buttons that hover to a red fill need a small `<Enter>`/`<Leave>` label swap helper.
- `CTkFrame` has uniform borders; top rules and selected/replay row left rules must be thin strip frames or plain-tk strips. `CTkProgressBar` corner radius is settable to 0; `CTkScrollbar` thumb radius is not exposed.
- `CTkOptionMenu`, `CTkCheckBox` and `CTkEntry` expose limited color options; remaining platform shapes are documented in the target's CTk/Tk limits rather than replaced with custom canvases.
- Fonts are not bundled today: no `assets/fonts`, no startup loader, and `timestamp_gui.spec` `datas` includes only customtkinter, obsws-python metadata and `_sounddevice_data`.

## Gaps the restyle plan addresses

1. Replace inline `Theme` with dependency-light `ui_theme.py`, move to the black/white/red/0px Teleprompter tokens, add missing semantic/disabled/focus/violet tokens, and preserve `timestamp_gui.Theme`.
2. Configure every currently default-blue CTk widget and remove hard-coded literals outside the theme module.
3. Bundle and register Inter + DM Mono with system fallbacks and PyInstaller data, including timer/section/label fonts.
4. Add shared focus, button-model and status-marker helpers without changing tab order, behavior or geometry.
5. Restyle header, project controls, toolbar, timestamp list/rows/chips, footer/meter, recent popup and all four overlay dialogs; handle plain-tk list widgets with the same tokens.
6. Rework tag and replay color presentation so user tag colors and replay violet never control text contrast.
7. Verify at 720×560 and 600×460, update audit status after implementation, and keep the audit historical rather than live.

# Architecture

## Runtime shape

The app is a small single-process CustomTkinter application with background OBS and pynput callbacks.

```text
main()
  └─ TimestampApp (timestamp_gui.py)
       ├─ TimestampSession (timestamp_audio.py)
       ├─ AudioRecorder / PlaybackController (timestamp_audio.py)
       ├─ OBSManager (timestamp_obs.py)
       └─ Screenshot worker threads (timestamp_screenshot.py, one per new timestamp)
```

## Module responsibilities

### `timestamp_gui.py`

Owns the window, project controls (including the recent-projects popup bound to the project-name field), unified Settings (General microphone/output/hotkey controls with immediate persistence, and OBS saved edits, status, and connection controls), two-row main toolbar with manual timestamp and pause controls, manual ▶/■ timer toggle, timestamp list, the tag-library manager dialog (header **🏷 Tags** button plus a **＋ New tag** shortcut inside the timestamp edit dialog whose chips refresh live), OBS callbacks, and user-facing state messages. All callbacks from background listeners are routed to Tk using `root.after(0, ...)`.

### `timestamp_audio.py`

Contains GUI-independent functionality:

- `TimestampEntry`: persisted timestamp state (`kind` distinguishes regular timestamps from automatic replay-buffer entries; replay entries carry `replay_file`).
- `TimestampSession`: project timer, IDs, JSON persistence, Markdown generation, and safe filenames; `rename_tag()`/`remove_tag()` propagate tag-library edits across entries (case-insensitive, bypassing the recording-row edit lock) and persist like any other change.
- Watch-from-here resolution: `footage_offset_seconds()` (in-video offset with clamping), `detect_footage_players()` (mpv on `PATH`, VLC under `%ProgramFiles%`; injectable probes), `build_footage_command()` (`{start}`/`{path}` template substitution), and `TimestampSession.get_entry_footage()` — the single source of truth behind the GUI's ⏩ launcher. `RecordingInfo.video_start_elapsed` (set via `set_recording_video_start()`) records where an OBS video begins when the recording joined an already-running segment timer.
- `sanitize_recent_projects` / `update_recent_projects` / `remove_recent_project`: pure helpers behind the five-slot recent-projects list stored in `keybinds.json`.
- `read_project_stats`: reads one project's `session.json` defensively and returns its timestamp/segment counts for the recent-projects popup rows (zeros on missing or corrupt data).
- `sanitize_tag_definitions` / `normalize_tag_name` / `is_valid_hex_color`: pure helpers validating the `tags` key and normalizing tag names everywhere (config load and the tag manager share them).
- `AudioRecorder`: one active `sounddevice.RawInputStream` and WAV writer.
- `PlaybackController`: Windows-native WAV playback and stop behavior.

### `timestamp_obs.py`

Wraps `obsws-python` request and event clients. It exposes connection state and `is_recording`, queries recording state on connect, listens for recording transitions and `ReplayBufferSaved` events (resolving the path via the event payload or a `GetLastReplayBufferReplay` fallback), and emits callbacks without importing Tkinter.

An optional watchdog (`enable_auto_reconnect`) runs as a daemon thread: while enabled and not user-suppressed it attempts a connection immediately and then roughly every 5 seconds, firing a `"waiting"` status instead of error spam on failed retries. While connected it passively inspects the event client's underlying socket (defensive attribute access; no extra WebSocket requests, avoiding concurrent-request races) so an OBS exit is detected, torn down internally, and retried. Connection attempts carry an epoch counter so an attempt in flight during a disconnect goes stale silently. Explicit `disconnect()` sets a suppression flag paused until the next explicit `connect()`; internal teardown never touches it.

On the GUI side the repeated `"waiting"` status is *not* a session-ending signal: `TimestampApp._obs_was_up` records whether a connection was actually up, and `_stop_obs_timer()` runs only when that flag flips — a real connected→dropped transition (or an explicit disconnect while up). While OBS is merely unreachable, retry passes leave any manual ▶ timer and active microphone recording untouched, so voiceover work without OBS runs indefinitely.

### `timestamp_screenshot.py`

Captures the context snapshot saved next to each new timestamp. `capture_to_path` lazily imports mss and Pillow (so tests run without them), grabs the OS primary display in physical pixels (identified by its virtual-screen origin `(0, 0)` via `select_primary_monitor`, since mss's monitor order is not guaranteed to put the primary first; falls back to `monitors[1]`), converts BGRA→RGB, scales to at most 720 px height without upscaling, and writes JPEG quality 100. `compute_target_size` is a pure function so the scaling rule is unit-testable. Failures raise `ScreenshotError`; callers keep the timestamp valid.

### `timestamp_gui.spec`

Builds the windowed PyInstaller executable and bundles the `_sounddevice_data` PortAudio DLL required by microphone capture plus the mss/Pillow runtime used by screenshot capture (`mss` is listed as a hidden import).

## Event flow

### OBS start

```text
OBS output-start event or initial record-status query
  → OBSManager._recording_active = True (main) or _vertical_recording_active = True
    (Aitum Vertical vendor event / vendor status query)
  → combined-state transition detected in _recompute_recording_activity()
  → on_recording_started callback (carries the recording file path from
    RecordStateChanged.outputPath when OBS reported it, or the path queried
    from the vertical recording output's settings)
  → root.after(0, TimestampApp._start_obs_timer)
  → TimestampSession.start_timer(recording_name)   # opens a numbered segment
  → TimestampSession.set_recording_path(number, path)   # when OBS reported one
  → timestamp button enabled, segment header appears in the list
```

The segment name is derived from the OBS recording file name (basename without extension). When the app connects while OBS is already recording, no file path is available yet; the segment starts unnamed and is renamed via `TimestampSession.name_recording` when the stop event reveals the final path. The full video path is kept on the segment (`RecordingInfo.path`) via `set_recording_path` — the start event fills it immediately, and the stop event confirms or corrects it.

Main and Aitum Vertical recordings are independent output objects that are merged by the combined-state transition logic: the started/stopped callbacks fire only when the merged (main OR vertical) recording state flips, so overlapping recordings share one segment and the timer runs until both have stopped.

### Manual timer (OBS-free sessions)

```text
▶ Start timer click
  → TimestampSession.start_timer()          # same call as OBS start; opens "Recording N"
  → clock/REC indicator run; New timestamp enabled
...normal timestamp creation...
■ Stop timer click (or an OBS stop event)
  → TimestampSession.stop_timer()           # segment closed, creation locked
```

Both entry points share the model methods, so segments, per-segment indices, locking, and Markdown sections behave identically regardless of who started the timer. If a manual timer is already running when OBS starts, `start_timer` no-ops and the live segment continues; the eventual OBS stop still backfills its file name and video path before locking.

Row clicks are never gated on the timer: pending/error rows record, recording rows stop, completed rows play — only *creating* timestamps requires a running timer.

### Timestamp recording

```text
New timestamp button/hotkey
  → TimestampSession.create_timestamp()   # stamped with the current segment
  → pending row appears under the live segment header
  → click row
  → AudioRecorder.start()
  → recording row appears
  → click row again
  → AudioRecorder.stop()
  → WAV file + session.json + Markdown link
```

### Screenshot capture

```text
New timestamp created (button/hotkey/manual)
  → TimestampSession.screenshot_path()    # unique JPEG path reserved on the Tk thread
  → daemon thread: mss grab of monitor 1 → Pillow BGRA→RGB → fit to ≤720p height → JPEG
  → root.after(0): attach relative path as entry.screenshot_file
  → session.json save + Markdown regenerates with the embedded image line
```

Capture failure only shows an amber status message; the timestamp stays valid and its entry simply has no image line.

Each timestamp row carries a 📷 button (`_open_screenshot`) that opens `entry.screenshot_file` (stored relative to the project folder) with the OS default image viewer, mirroring a replay row's 🎬 button. The button renders disabled until the asynchronous capture attaches the JPEG, so in-flight, failed, and pre-screenshot entries stay greyed out; a click on a missing file reports an error in the status bar. Replay rows capture no screenshot and keep no 📷 button.

### Watch-from-here (⏩)

```text
⏩ click on a timestamp row
  → TimestampSession.get_entry_footage(entry_id)
     # (video_path, seconds_into_video) or None; None also for replay-kind entries
  → file check + player resolution (_footage_player, resolved once and cached):
      playback_settings.player_path → mpv on PATH → VLC under %ProgramFiles%
  → found: subprocess.Popen([player, seek-args…]) with seconds rounded to 0.5
     and the video path normalized to native separators
  → none found: os.startfile from the start + offset HH:MM:SS on the clipboard
     + an amber status hint naming playback_settings.player_path
```

The Markdown log writes no video links. A segment with a known video path is headed by that video's file name (`RecordingInfo.markdown_header()`: `os.path.basename(path)`, falling back to the segment header when no path or no usable name is stored); timestamp and replay rows carry only WAV links, screenshot embeds, and the replay clip's name. Player seek flags come from the detection result (mpv `--start={start}`, VLC `--no-one-instance --start-time={start}`) or a hand-set `playback_settings.player_args` template; a configured player without a template opens from the start like the fallback. Two details keep the seek working on Windows:

- `build_footage_command` substitutes `{path}` with `normalize_footage_path(path)` — native separators via `os.path.normpath`. OBS reports recording paths with forward slashes (`C:/Videos/clip.mp4`); players parse such an argument as a URI with a bogus one-letter scheme and silently load nothing, so VLC started with an empty playlist while 📼 (ShellExecute, which normalizes the same stored path) worked. Values already carrying a scheme (`file:///…`) pass through untouched.
- VLC's auto-detected template leads with `--no-one-instance`: with "one instance" mode enabled a new input can be forwarded to the running instance and the start time dropped, degrading the jump to open-at-`0:00`.
- Because each launch is therefore a fresh instance, `_open_footage_at` keeps the Popen handle in `self._footage_process` and `_close_footage_process()` terminates it before the next launch — at most one ⏩-launched player window exists at a time. Windows the user opened directly are untracked and never closed, and `_on_close` deliberately leaves the player running so a moment being watched outlives the app.

Segments joined mid-recording stay approximate: the app cannot know when OBS's video actually began, and offsets simply clamp at zero. When an OBS recording joins an already-running segment timer, the GUI stores the in-segment elapsed where the video begins (`set_recording_video_start`), keeping those offsets exact. A segment that recorded through both outputs points at the **main** OBS recording: `OBSManager` caches the path each output last reported and `_recompute_recording_activity` prefers the main one, so Aitum Vertical's start-first or stop-last events cannot leave the segment (⏩, 📼, Markdown header) pointing at the vertical video nondeterministically. Both caches clear when the combined session ends, so a later vertical-only session reports its own file.

Each recording section header carries a 📼 button (`_open_recording_video`) that opens that segment's main OBS recording video with the OS default player, sharing the same open-with-default-app helper as 🎬 and 📷 (`_open_with_default_app`). The button renders disabled while the segment has no stored video path: segments recorded by older app versions, events without a reported output path, and in-app ▶/■ timer-only segments never get one. A missing file reports an error in the status bar; nothing is ever deleted.

### OBS stop

```text
OBS output-stop event
  → on_recording_stopped callback
  → root.after(0, TimestampApp._stop_obs_timer)
  → active microphone note finalized
  → TimestampSession.stop_timer()
  → timestamp button disabled
```

### Replay-buffer save

```text
OBS ReplayBufferSaved event
  → OBSManager.on_replay_buffer_saved      # savedReplayPath, or
                                           # GetLastReplayBufferReplay fallback
  → on_replay_saved callback
  → root.after(0, TimestampApp._on_obs_replay_saved)
  → TimestampSession.create_replay_entry(path)
     # deduplicates by path; attaches to the live segment, else the most
     # recent one, else ungrouped — never gated on a running timer
  → violet 🎬 REPLAY row appears inline between timestamps
```

Without a selected project the save is announced but not logged. Replay rows reuse the timestamp click state machine (pending → record, recording → stop, completed → play); their extra 🎬 button opens the linked video with the OS default player. No screenshot is captured for replay entries.

## Persistence

Each project folder contains:

- `<Project Name>.md`: readable log with one section per recording segment, headed by the segment's video file name when its path is known (plain `###` segment header otherwise), relative links to completed WAV files, and an embedded screenshot line under each captured timestamp (an Obsidian wikilink embed using the bare filename: `![[R##-###_HH-MM-SS.jpg]]`). No video links are written.
- `session.json`: project name, timer metadata, recording segments (including their OBS video paths and the optional `video_start_elapsed` where a video joined an already-running segment timer), timestamp states, file paths, durations, and relative screenshot filenames.
- `R##-###_HH-MM-SS.wav`: microphone recordings, named after their segment and per-segment index.
- `Screenshots/R##-###_HH-MM-SS.jpg`: per-timestamp main-monitor snapshots (720p-height JPEG).

A temporary JSON file is atomically replaced during saves. Active recording/timer states are normalized on the next process launch because hardware streams cannot be resumed safely.

## Threading rules

- OBS connection and event callbacks run outside the Tk main loop.
- The OBS auto-reconnect watchdog is another daemon thread; its status callbacks reach Tk through the same `root.after` marshaling as every other OBS callback.
- Global hotkeys run through daemon pynput keyboard and mouse listeners.
- Never mutate Tk widgets directly from those callbacks; schedule work with `root.after`.
- Screenshot capture runs on short-lived daemon threads; they never touch Tk or session state directly — results are attached through `root.after` like every other callback.
- Audio callback threads only append raw audio blocks; WAV finalization occurs when the user stops recording.

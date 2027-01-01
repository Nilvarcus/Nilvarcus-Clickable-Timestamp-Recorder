# User guide

## Install

```bash
python -m pip install customtkinter pynput obsws-python sounddevice mss pillow send2trash
```

OBS Studio and a microphone are required for normal use.

## Start

From the project root:

```bash
python timestamp_gui.py
```

Or launch the latest packaged build at `dist/timestamp_gui_lite.exe`.

## First project

1. Open **⚙ Settings → General** and choose an output folder.
2. Enter a project name and click **Set project**.
3. In **Settings → General**, select a microphone. Use **Refresh** to rescan devices.
4. In the same tab, click the current **Timestamp hotkey** and press a replacement key if desired. General changes save immediately.
5. Connect OBS. Connecting is automatic: while OBS is closed the header shows amber `● Waiting for OBS…` and the app retries every few seconds, so this step is just "have OBS running" — and if OBS restarts later, the app follows on its own. Use **Settings → OBS** to save connection edits, see status, or connect and disconnect manually.
6. Start the main OBS recording.

The header retains recording/clock and OBS status, **Tags**, and **Settings**. The main toolbar uses two rows, retaining manual timestamp and pause controls.

The timer starts automatically when OBS starts recording. The **New timestamp** button and configured hotkey become available. To work without OBS, click **▶ Start timer** instead — see [Timer without OBS](#timer-without-obs).

Clicking the **project name field** opens a popup listing your five most recent projects; picking one reopens it instantly (output folder and session load together).

Each row shows:

- The project's activity — `12 timestamps · 3 recordings`, read live from its log — instead of the folder path.
- A 🗑 delete button: after a confirmation, the project's folder moves to the Recycle Bin and the entry disappears from the list. The project you currently have open can't be deleted until you switch to another one; a failed recycle keeps the entry; an entry whose folder is already gone shows `(folder missing)` and removes itself from the list without touching anything.
- An ✎ rename button that renames the project (folder, markdown file, and session metadata) and is blocked for the currently open project.

Typing a fresh name works as usual — any keypress dismisses the popup.

## Timer without OBS

OBS is optional:

1. Set a project as usual.
2. Click **▶ Start timer** (it turns into ■ Stop timer and turns red). The header clock runs and the `● REC N` indicator appears, exactly like an OBS-driven session.
3. Create timestamps with the hotkey or button; each one captures its screenshot and records microphone notes normally.
4. Click **■ Stop timer** to lock new-timestamp creation — identical to an OBS stop.
5. Starting again opens the next numbered segment (`Recording 2`, `Recording 3`, …).

If OBS starts while the manual timer already runs, the live segment simply continues; when that OBS recording stops, its file name still names the segment before locking.

## Capture a timestamp note

1. Press the timestamp hotkey or click **New timestamp**. Each new timestamp also saves a small (720p-height) JPEG snapshot of your main monitor into the project's `Screenshots` folder — no preview pops up; the file just appears in the folder, in the Markdown log, and behind the row's **📷** button, which opens it in your default image viewer.
2. Find the new pending timestamp in the list.
3. Click it to start microphone recording.
4. Speak your note.
5. Click the recording row again to stop and save the WAV file.
6. Click the completed row to play or stop the recording.

While a recording runs, a small 🎤 level bar appears beside the status bar so you can see the microphone is actually picking you up.

If no audio comes through at all, the silence watchdog steps in:

- The app stops the capture by itself, throws the silent take away, and shows **No microphone input detected — check the selected mic and try again.**
- Any real input at any point in the take permanently disarms the auto-stop — pausing during speech never deletes recorded audio.
- A first recording goes back to its grey record-me state; an aborted retake on an already-saved timestamp keeps its previous audio and stays green.
- The threshold and timeout are adjustable under `mic_settings` in `keybinds.json` (see [configuration.md](configuration.md)).

When the timer stops — from OBS or the in-app button — the app finalizes an active note and locks only *creating new* timestamps. Existing rows stay usable: pending notes can still record audio and saved notes play back anytime.

### Reading the timestamp list

Each timestamp is one compact row. A colored dot shows the state: grey pending, red recording (or error), green saved, blue while playing; replay entries are amber until an audio take is recorded, then green (red while recording/failed). The row itself is the button — clicking anywhere on it records, stops, or plays exactly as before. After the `R##-###` reference and time you'll see the entry's label in quotes and up to three tag chips (more tags collapse into a `+N` chip). The small icons at the end open the timestamp's footage at that moment (**⏩**, timestamps only), open the screenshot (📷), record another take (🎙, completed timestamps only — see *Retakes* below), open the replay video (🎬, replays only), edit label/tags (✎), and delete the entry (✕).

The **⏩** button is the watch-from-here jump: it opens the timestamp's segment video **seeked to the entry's position** instead of from the start. It works in every clickable state (even pending rows — watching the moment does not need recorded audio) and stays greyed for entries without footage (in-app timer-only segments, ungrouped entries, sessions from older app versions). Replay rows keep their 🎬 button, which opens the clip itself. The **📷** icon stays greyed out until the snapshot has finished saving (and on older entries created before screenshots existed); if the JPEG was moved or deleted, clicking it shows an error in the status bar instead.

The list follows you while you work: as long as you're already near the bottom, every new timestamp (hotkey, ＋ button, manual entry, or OBS replay save) scrolls itself into view. Scroll up to read older entries and it stops following — scroll back down and it picks up where it left off. Opening or switching a project always lands you on the latest segment.

### Which player does ⏩ use?

The app resolves a seek-capable player on first use, in this order:

1. `playback_settings.player_path` in `keybinds.json` (optionally with a `playback_settings.player_args` template — see [configuration.md](configuration.md));
2. **mpv** found on `PATH`;
3. **VLC** under `%ProgramFiles%\VideoLAN\VLC`;
4. none of them: the video opens in your default player **from the start**, the offset `HH:MM:SS` is copied to the clipboard, and the status bar explains how to get proper seeks.

VLC is launched with `--no-one-instance` so the seek always applies — the seek cannot be handed to an already-running VLC, which may drop the start time. To keep windows from piling up, every ⏩ click **closes the player window the app opened last** before starting the new one, so at most one ⏩-launched player exists at a time while each jump still seeks correctly. Player windows you opened yourself are never closed, and closing the app leaves the running player alone. The video path is passed in native separators — OBS reports Windows paths with forward slashes, which players misread as a URI and never load (a blank player window).

Timestamps in segments the app joined mid-recording (OBS was already rolling when the app connected) are approximate: the app cannot know exactly when OBS's video began, so late-joined entries may sit a little early in the footage. Segments started by an OBS event are exact; when an OBS recording joins an already-running manual timer, the app notes where the video began and offsets stay exact.

### Moved your videos? Click the dead link once

OBS paths are absolute, so moving or renaming a recording folder breaks them. Instead of just reporting the failure, every video opener repairs itself:

- Clicking **📼** (segment video), **⏩** (watch-from-here) or **🎬** (replay clip) when the file is gone turns the status amber (`Recording video not found: … — choose its new location.`) and opens the OS file picker with the missing file's name prefilled. It starts in the video's old folder when that still exists, otherwise in the folder you picked last this session, otherwise the project folder.
- Pick the file and it opens right away — and the choice is **remembered**: the path is saved to `session.json`, and the regenerated Markdown log names that segment with the video's file name. There is no separate relink button or setting.
- **One pick repairs the whole moved folder.** Any other segment or replay in this project whose file name exists next to the file you picked is relinked at the same time, and the status bar says how many were repaired (plus how many are still missing, if any). Matching is by exact file name in that one folder — non-recursive, case-insensitive. If two missing videos share a file name the app skips both rather than guess; click either one and pick its file to relink it directly.
- Cancelling the picker leaves everything untouched and restores the plain red "not found" message. Paths that still work are never modified, and segments the app never had a path for stay greyed out as before.
- Screenshots are stored inside the project folder (project-relative) and are not part of relinking; a missing **📷** JPEG still only reports the error.

## Retakes: multiple takes per timestamp

A saved note is never final. Every timestamp can hold several **takes**; the newest one is active, and earlier ones stay on disk:

- Completed timestamps show a quick **🎙** icon right on the row: one click starts recording the next take without opening any dialog — the row turns red as usual and clicking the row or its **■ Stop** button saves the file as the new active take. If another recording is already running you get an amber "Stop the current timestamp recording first" hint instead.
- Alternatively, click **✎** on a completed timestamp to open the edit dialog's **Audio takes** section. Press **🎙 Re-record** to record a new take right there — the button turns into **■ Stop** and the rest of the dialog locks while you speak. Stopping saves the new file as the active take and rebuilds the list; closing the dialog mid-recording is also fine, then clicking the row stops it as usual.
- Each take row offers **▶** to audition it and, on non-active takes, **★ Use** to make it the headline audio again. **🗑** permanently deletes a single take (with confirmation); deleting the last take returns the timestamp to its grey record-me state.
- Rows show a `🎙 N takes` chip once a timestamp has more than one take, and the Markdown log lists the non-active takes as indented links below the entry.
- File names stay unique (`R01-001_00-12-34.wav`, `_2`, `_3`, …), so retaking never overwrites old audio.

## Replay-buffer saves

If OBS has its replay buffer enabled, every time you save a replay (OBS default hotkey) while the app is connected, a **🎬 REPLAY** entry appears automatically between your timestamps, named after the replay file (for example `replay- [21-08][17-44-10]`).

- Treat it like any timestamp: click to record a microphone note, click again to stop, then click to play.
- The row shows its audio state at a glance: an **amber** dot and `· no audio — click to record` while it has no saved take, **red** while recording or after a failed take, and **green** with `· audio N.Ns` once a take exists (blue with a ■ stop suffix while playing).
- The **🎬** button on the row opens the replay video in your default video player; if the file was moved, the same file picker as 📼/⏩ appears so you can point it at the clip's new location (see *Moved your videos?* above).
- Completed replays also carry the 🎙 quick-take button for recording another take without opening the edit dialog.
- The **Missing audio** checkbox next to the 🔍 filter box shows only replay entries without a saved take (pending or failed) — handy for finding which of a burst of clips still need a note. A replay you are currently recording is hidden until the take finishes; combine it with the text filter freely. It resets when you switch projects.
- Use **✎** to add a label and tags, and **✕** to delete the entry (its microphone-note WAV is deleted with it, while the replay video is never touched).
- Saves are logged even when the timer is stopped — they attach to the most recent recording segment. A project must be selected, otherwise the save is announced in the status bar only.
- Saving the same replay twice never creates two entries.
- Replays are detected from the moment OBS connects; earlier saves are not backfilled.

The Markdown log names each replay's clip in the entry itself (`🎬 Replay: <clip name>`); it writes no video links, so the clip name is the log's only reference to the file.

## Label, tag, delete, and manual timestamps

- **Label and tags**: click **✎** on any timestamp to open a dialog with an optional short label and tag chips (defaults: `kill`, `bug`, `idea`). Labels and tags appear in the timestamp list and in the Markdown log as `"label" #tag`. The actively recording row cannot be edited.
- **Tag library**: click **🏷 Tags** in the header — or **＋ New tag** inside the timestamp edit dialog — to open the tag manager. Add tags (name plus a palette or custom color), rename, recolor, or delete them; names are capped at 24 characters and must be unique. Renaming a tag updates it on every timestamp in the open project (list, Markdown log, and `session.json`); deleting a tag that timestamps use asks for confirmation first and then strips it from them. Changes are saved to `keybinds.json` immediately, and the edit dialog's chips refresh live while the manager is open.
- **Delete**: click **✕** and confirm. The entry is removed from the list, Markdown, and `session.json`, and every audio take plus the screenshot are deleted from disk; if a file cannot be deleted (for example it is still open in another program) it stays put and the status bar says so. The actively recording row cannot be deleted.
- **Manual timestamps**: click **＋ Manual** while a project is open — even when OBS is stopped — and type a time position as SS, MM:SS, or HH:MM:SS. The entry is created at that position so you can attach a note afterwards for a moment you missed live.
- **Tag storage**: the library lives in `keybinds.json` under `tags` as `{"name": ..., "color": "#RRGGBB"}` entries and is shared across projects; see [configuration.md](configuration.md). Hand-editing works too, but the dialog is the normal way.

## Project files

The selected project folder contains:

```text
Project/
├── Project.md
├── session.json
├── 001_00-12-34.wav
└── Screenshots/
    └── 001_00-12-34.jpg
```

`Project.md` is human-readable and links directly to completed audio; each captured timestamp embeds its screenshot right below its entry. `session.json` restores the list and statuses when the project is selected again.

## Hotkey setting

Click the key button beside **Timestamp hotkey**, then press a keyboard key or an auxiliary mouse button (Mouse 4, Mouse 5, or middle click) and it becomes active immediately. Left/right clicks are deliberately excluded so everyday clicking can never fire a timestamp. Press `Esc` to cancel. The selection is saved in `keybinds.json` and displayed on the **New timestamp** button.

## Safe shutdown

Close the app normally. It saves project metadata, finalizes an active microphone note, stops playback, disconnects OBS, and stops listeners. An interrupted note is restored as pending on the next launch rather than pretending the hardware stream continued.

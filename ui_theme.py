"""Visual tokens and shared styling helpers for the Teleprompter UI.

This module is intentionally dependency-light: importing it never creates Tk
objects, touches the filesystem, registers fonts or opens windows. Runtime
font registration is opt-in through :func:`ensure_bundled_fonts`, called once
from ``TimestampApp.__init__`` before widgets are built.

The values here mirror ``doc/UX-DESIGN.md``. Widgets should reference
``Theme.*`` tokens and the helpers below instead of colour/font literals.
"""

from __future__ import annotations

import atexit
import ctypes
import logging
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

LOGGER = logging.getLogger(__name__)


class Theme:
    # ── Surfaces and rules ───────────────────────────────────────────────
    BG_WINDOW = "#000000"
    BG_SURFACE = "#000000"
    BG_PANEL_RAISED = "#0A0A0A"
    BG_ENTRY = "#000000"
    DIVIDER = "#262626"
    BORDER_STRONG = "#999999"
    BTN_SURFACE = "#000000"
    BTN_SURFACE_HOVER = "#141414"
    GREY = "#0A0A0A"
    GREY_HOVER = "#141414"
    ACCENT_TINT = "#260707"
    ACCENT_LINE = "#991B1B"

    # ── Text ─────────────────────────────────────────────────────────────
    TEXT_BRIGHT = "#FFFFFF"
    TEXT_SECONDARY = "#B8B8B8"
    TEXT_DIM = "#949494"
    TEXT_DISABLED = "#5C5C5C"

    # ── Accent, focus and selection ──────────────────────────────────────
    ACCENT = "#FF2D2D"
    ACCENT_HOVER = "#FF5A5A"
    FOCUS = "#FF2D2D"
    ON_ACCENT = "#000000"

    # ── Semantic indicators ──────────────────────────────────────────────
    GREEN = "#6EE787"
    AMBER = "#FFB000"
    RED = "#FF2D2D"
    RED_HOVER = "#FF5A5A"

    # ── App-specific fixed colours ───────────────────────────────────────
    VIOLET = "#B388FF"
    VIOLET_HOVER = "#5E3A99"

    # ── Geometry ─────────────────────────────────────────────────────────
    RADIUS_PANEL = 0
    RADIUS_CONTROL = 0

    # ── Typography ───────────────────────────────────────────────────────
    # Fallback-safe defaults. ``ensure_bundled_fonts`` swaps these to the
    # registered Inter + DM Mono faces before the first widget is built.
    FONT_FAMILY = "Segoe UI"
    FONT_MONO_FAMILY = "Consolas"
    FONT_MONO_STRONG_FAMILY = "Consolas"
    FONT_TITLE = (FONT_FAMILY, 16, "bold")
    FONT_SUBTITLE = (FONT_MONO_STRONG_FAMILY, 11, "bold")
    FONT_SMALL = (FONT_MONO_FAMILY, 10)
    FONT_BODY = (FONT_FAMILY, 12)
    FONT_ROW = (FONT_MONO_FAMILY, 11)
    FONT_BUTTON = (FONT_MONO_STRONG_FAMILY, 11, "bold")
    FONT_BUTTON_SMALL = (FONT_MONO_STRONG_FAMILY, 10, "bold")
    FONT_TIMER = (FONT_MONO_STRONG_FAMILY, 20, "bold")


# ── Font registration ────────────────────────────────────────────────────

_EXPECTED_FONT_FILES = {
    "inter": ("Inter-Regular.ttf", "Inter-Bold.ttf"),
    "mono": ("DMMono-Regular.ttf", "DMMono-Medium.ttf"),
}
_FR_PRIVATE = 0x10
_registered_font_paths: list[Path] = []
_registration_cached: FontResolution | None = None
_atexit_registered = False


@dataclass(frozen=True)
class FontResolution:
    """Families and strong-weight strategy resolved for this process."""

    inter_family: str = "Segoe UI"
    mono_family: str = "Consolas"
    mono_strong_family: str = "Consolas"
    strong_weight: str | None = "bold"
    inter_loaded: bool = False
    mono_loaded: bool = False


def font_tokens(resolution: FontResolution) -> dict[str, Any]:
    """Pure mapping from a resolution to the Theme font-role attributes."""

    def strong(size: int) -> tuple:
        if resolution.strong_weight:
            return (resolution.mono_strong_family, size, resolution.strong_weight)
        return (resolution.mono_strong_family, size)

    return {
        "FONT_FAMILY": resolution.inter_family,
        "FONT_MONO_FAMILY": resolution.mono_family,
        "FONT_MONO_STRONG_FAMILY": resolution.mono_strong_family,
        "FONT_TITLE": (resolution.inter_family, 16, "bold"),
        "FONT_SUBTITLE": strong(11),
        "FONT_SMALL": (resolution.mono_family, 10),
        "FONT_BODY": (resolution.inter_family, 12),
        "FONT_ROW": (resolution.mono_family, 11),
        "FONT_BUTTON": strong(11),
        "FONT_BUTTON_SMALL": strong(10),
        "FONT_TIMER": strong(20),
    }


def apply_font_resolution(resolution: FontResolution) -> None:
    """Write resolved families into the shared Theme token class."""
    for attribute, value in font_tokens(resolution).items():
        setattr(Theme, attribute, value)


def bundled_font_dir() -> Path:
    """Directory holding the vendored fonts in source and frozen builds."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass) / "assets" / "fonts"
        return Path(sys.executable).resolve().parent / "assets" / "fonts"
    return Path(__file__).resolve().parent / "assets" / "fonts"


def _win_gdi():
    """Return (AddFontResourceExW, RemoveFontResourceExW) or (None, None)."""
    if sys.platform != "win32":
        return None, None
    try:
        from ctypes import wintypes

        gdi = ctypes.WinDLL("gdi32", use_last_error=True)
        add = gdi.AddFontResourceExW
        add.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
        add.restype = ctypes.c_int
        remove = gdi.RemoveFontResourceExW
        remove.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_void_p]
        remove.restype = ctypes.c_int
        return add, remove
    except Exception:  # pragma: no cover - defensive platform fallback
        return None, None


def _register_face(path: Path) -> bool:
    if path in _registered_font_paths:
        return True
    add, _remove = _win_gdi()
    if add is None:
        return False
    try:
        added = int(add(str(path), _FR_PRIVATE, None))
    except Exception:
        return False
    if added <= 0:
        return False
    _registered_font_paths.append(path)
    return True


def _unregister_face(path: Path) -> None:
    _add, remove = _win_gdi()
    if remove is not None:
        try:
            remove(str(path), _FR_PRIVATE, None)
        except Exception:
            pass
    try:
        _registered_font_paths.remove(path)
    except ValueError:
        pass


def _release_registered_fonts() -> None:
    for path in list(_registered_font_paths):
        _unregister_face(path)


def _ensure_atexit_registered() -> None:
    global _atexit_registered
    if not _atexit_registered:
        _atexit_registered = True
        atexit.register(_release_registered_fonts)


def register_bundled_fonts(font_dir: Path | str | None = None) -> FontResolution:
    """Register bundled Inter + DM Mono, falling back cleanly when missing.

    Side-effectful: adds fonts to the current process on Windows. Returns a
    pure :class:`FontResolution` even when files or GDI registration are
    unavailable. Callers that need the global Theme updated should use
    :func:`ensure_bundled_fonts`.
    """
    directory = Path(font_dir) if font_dir is not None else bundled_font_dir()
    _ensure_atexit_registered()

    loaded: dict[str, bool] = {}
    for family, names in _EXPECTED_FONT_FILES.items():
        family_ok = True
        newly_added: list[Path] = []
        for name in names:
            path = directory / name
            if not path.is_file():
                family_ok = False
                continue
            already = path in _registered_font_paths
            if not _register_face(path):
                family_ok = False
                continue
            if not already:
                newly_added.append(path)
        if not family_ok:
            for path in newly_added:
                _unregister_face(path)
            loaded[family] = False
            LOGGER.warning(
                "Bundled %s fonts unavailable in %s; using fallback family.",
                "Inter" if family == "inter" else "DM Mono",
                directory,
            )
        else:
            loaded[family] = True

    if loaded.get("inter"):
        inter_family = "Inter"
    else:
        inter_family = "Segoe UI"

    if loaded.get("mono"):
        mono_family = "DM Mono"
        # Upstream DM Mono has no 700 weight. Its Medium face registers with
        # the dedicated family name "DM Mono Medium", so strong roles use
        # that face directly instead of relying on a synthetic bold request.
        mono_strong_family = "DM Mono Medium"
        strong_weight = None
    else:
        mono_family = "Consolas"
        mono_strong_family = "Consolas"
        strong_weight = "bold"

    return FontResolution(
        inter_family=inter_family,
        mono_family=mono_family,
        mono_strong_family=mono_strong_family,
        strong_weight=strong_weight,
        inter_loaded=bool(loaded.get("inter")),
        mono_loaded=bool(loaded.get("mono")),
    )


def ensure_bundled_fonts() -> FontResolution:
    """Register fonts once per process and apply their roles to Theme."""
    global _registration_cached
    if _registration_cached is None:
        _registration_cached = register_bundled_fonts()
        apply_font_resolution(_registration_cached)
    return _registration_cached


# ── Shared widget styling helpers ────────────────────────────────────────


def _widget_state(widget) -> str:
    try:
        return str(widget.cget("state"))
    except Exception:
        return "normal"


def _button_colors(kind: str, enabled: bool) -> dict[str, str | None]:
    disabled = {
        "fg": Theme.BTN_SURFACE,
        "hover": Theme.BTN_SURFACE,
        "border": Theme.DIVIDER,
        "text": Theme.TEXT_DISABLED,
        "hover_text": None,
    }
    if not enabled:
        return disabled
    if kind == "primary":
        return {
            "fg": Theme.TEXT_BRIGHT,
            "hover": Theme.ACCENT,
            "border": Theme.TEXT_BRIGHT,
            "text": Theme.ON_ACCENT,
            "hover_text": None,
        }
    if kind == "secondary":
        return {
            "fg": Theme.BTN_SURFACE,
            "hover": Theme.BTN_SURFACE_HOVER,
            "border": Theme.BORDER_STRONG,
            "text": Theme.TEXT_BRIGHT,
            "hover_text": None,
        }
    if kind == "secondary_danger":
        return {
            "fg": Theme.BTN_SURFACE,
            "hover": Theme.RED_HOVER,
            "border": Theme.BORDER_STRONG,
            "text": Theme.RED,
            "hover_text": Theme.ON_ACCENT,
        }
    if kind == "secondary_danger_hover":
        return {
            "fg": Theme.BTN_SURFACE,
            "hover": Theme.RED_HOVER,
            "border": Theme.BORDER_STRONG,
            "text": Theme.TEXT_BRIGHT,
            "hover_text": Theme.ON_ACCENT,
        }
    if kind == "destructive":
        return {
            "fg": Theme.BTN_SURFACE,
            "hover": Theme.RED_HOVER,
            "border": Theme.RED,
            "text": Theme.RED,
            "hover_text": Theme.ON_ACCENT,
        }
    raise ValueError(f"Unknown button style kind: {kind!r}")


def button_kwargs(kind: str, enabled: bool = True) -> dict[str, Any]:
    """Constructor kwargs for a CTkButton following the shared button model.

    Callers supply text, size, font, command and state separately. When
    ``enabled`` is false the disabled contract (black fill, divider border,
    disabled label) is applied directly, not left to CTk defaults.
    """
    colors = _button_colors(kind, enabled)
    return {
        "corner_radius": Theme.RADIUS_CONTROL,
        "border_width": 1,
        "fg_color": colors["fg"],
        "hover_color": colors["hover"],
        "border_color": colors["border"],
        "text_color": colors["text"],
        "text_color_disabled": Theme.TEXT_DISABLED,
    }


def attach_hover_text_color(widget, normal: str | None, hover: str | None) -> None:
    """Swap a CTk button's label + fill on hover, additively.

    CTkButton paints its hover fill with cheap canvas item updates. Reconfiguring
    only ``text_color`` inside our handler triggers a full CTk redraw using the
    normal fill, erasing that hover fill. So the enter/leave handlers swap both
    the label colour and the fill together (restoring the normal pair on leave).
    Existing bindings are preserved and disabled buttons never enter the hover
    state. Passing ``None`` for either colour clears the swap for widgets whose
    style kind changed dynamically.
    """
    if normal is None or hover is None:
        try:
            widget._restyle_hover_colors = None
        except Exception:
            pass
        return
    try:
        normal_fill = widget.cget("fg_color")
        hover_fill = widget.cget("hover_color")
    except Exception:
        normal_fill = None
        hover_fill = None
    try:
        widget._restyle_hover_colors = (normal, hover, normal_fill, hover_fill)
    except Exception:
        return
    if getattr(widget, "_restyle_hover_bound", False):
        return
    try:
        widget._restyle_hover_bound = True
    except Exception:
        pass

    def apply_colors(text_color, fill_color) -> None:
        changes = {"text_color": text_color}
        if fill_color is not None:
            changes["fg_color"] = fill_color
        try:
            widget.configure(**changes)
        except Exception:
            pass

    def on_enter(_event=None) -> None:
        colors = getattr(widget, "_restyle_hover_colors", None)
        if not colors or _widget_state(widget) == "disabled":
            return
        normal_text, hover_text, _normal_fill, hover_fill = colors
        apply_colors(hover_text, hover_fill)

    def on_leave(_event=None) -> None:
        colors = getattr(widget, "_restyle_hover_colors", None)
        if not colors:
            return
        normal_text, _hover_text, normal_fill, _hover_fill = colors
        apply_colors(normal_text, normal_fill)

    try:
        widget.bind("<Enter>", on_enter, add="+")
        widget.bind("<Leave>", on_leave, add="+")
    except Exception:
        pass


def apply_button_style(widget, kind: str, enabled: bool = True) -> None:
    """Apply the shared button model to an existing CTkButton."""
    colors = _button_colors(kind, enabled)
    try:
        widget.configure(
            corner_radius=Theme.RADIUS_CONTROL,
            border_width=1,
            fg_color=colors["fg"],
            hover_color=colors["hover"],
            border_color=colors["border"],
            text_color=colors["text"],
            text_color_disabled=Theme.TEXT_DISABLED,
            state="normal" if enabled else "disabled",
        )
    except Exception:
        return
    attach_hover_text_color(widget, colors["text"], colors["hover_text"])


def input_kwargs() -> dict[str, Any]:
    """Constructor kwargs for CTkEntry inputs."""
    return {
        "corner_radius": Theme.RADIUS_CONTROL,
        "border_width": 1,
        "fg_color": Theme.BG_ENTRY,
        "border_color": Theme.DIVIDER,
        "text_color": Theme.TEXT_BRIGHT,
        "placeholder_text_color": Theme.TEXT_DIM,
    }


def checkbox_kwargs() -> dict[str, Any]:
    """Constructor kwargs for square CTkCheckBox controls."""
    return {
        "corner_radius": Theme.RADIUS_CONTROL,
        "border_width": 1,
        "fg_color": Theme.ACCENT,
        "hover_color": Theme.ACCENT_HOVER,
        "border_color": Theme.BORDER_STRONG,
        "checkmark_color": Theme.ON_ACCENT,
        "text_color": Theme.TEXT_SECONDARY,
        "text_color_disabled": Theme.TEXT_DISABLED,
    }


def option_menu_kwargs() -> dict[str, Any]:
    """Constructor kwargs for CTkOptionMenu selects."""
    return {
        "corner_radius": Theme.RADIUS_CONTROL,
        "fg_color": Theme.BG_ENTRY,
        "button_color": Theme.GREY,
        "button_hover_color": Theme.GREY_HOVER,
        "text_color": Theme.TEXT_BRIGHT,
        "text_color_disabled": Theme.TEXT_DISABLED,
        "dropdown_fg_color": Theme.BG_ENTRY,
        "dropdown_hover_color": Theme.BG_PANEL_RAISED,
        "dropdown_text_color": Theme.TEXT_BRIGHT,
    }


def scrollable_kwargs(fg_color: str = Theme.BG_WINDOW) -> dict[str, Any]:
    """Constructor kwargs for CTkScrollableFrame surfaces and scrollbars."""
    return {
        "corner_radius": Theme.RADIUS_PANEL,
        "fg_color": fg_color,
        "scrollbar_fg_color": Theme.BG_WINDOW,
        "scrollbar_button_color": Theme.DIVIDER,
        "scrollbar_button_hover_color": Theme.BORDER_STRONG,
    }


def progressbar_kwargs() -> dict[str, Any]:
    """Constructor kwargs for the microphone level meter."""
    return {
        "corner_radius": Theme.RADIUS_CONTROL,
        "border_width": 1,
        "border_color": Theme.DIVIDER,
        "fg_color": Theme.BG_ENTRY,
        "progress_color": Theme.GREEN,
    }


def contrast_text_color(background: str) -> str:
    """Return a token ink (black or white) readable on a user colour.

    Used only for the tag-palette selection tick drawn on a user-colour
    swatch; ordinary tag chips never put text on a user colour.
    """
    value = background.lstrip("#")
    if len(value) != 6:
        return Theme.TEXT_BRIGHT
    try:
        red, green, blue = (int(value[index : index + 2], 16) / 255 for index in (0, 2, 4))
    except ValueError:
        return Theme.TEXT_BRIGHT

    def channel(component: float) -> float:
        if component <= 0.04045:
            return component / 12.92
        return ((component + 0.055) / 1.055) ** 2.4

    luminance = (
        0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)
    )
    black_contrast = (luminance + 0.05) / 0.05
    white_contrast = 1.05 / (luminance + 0.05)
    return Theme.ON_ACCENT if black_contrast >= white_contrast else Theme.TEXT_BRIGHT


def _focus_ring_target(widget):
    inner = getattr(widget, "_entry", None)
    if inner is not None:
        return inner
    canvas = getattr(widget, "_canvas", None)
    if canvas is not None:
        return canvas
    return widget


def _set_focus_ring(target, active: bool, surround: str) -> None:
    try:
        if active:
            target.configure(
                highlightthickness=2,
                highlightcolor=Theme.FOCUS,
                highlightbackground=Theme.FOCUS,
            )
        else:
            target.configure(highlightthickness=0, highlightbackground=surround)
    except Exception:
        pass


def refresh_focus_ring(widget) -> None:
    """Re-assert the ring after a CTkEntry redraw resets inner colours."""
    target = _focus_ring_target(widget)
    surround = getattr(widget, "_restyle_focus_surround", Theme.BG_WINDOW)
    try:
        focused = target.focus_get() is target
    except Exception:
        focused = False
    _set_focus_ring(target, focused, surround)


def apply_focus(widget, surround: str = Theme.BG_WINDOW) -> None:
    """Add a visible 2px red focus ring without creating tab stops.

    CTkEntry focus lives on its internal ``tk.Entry`` and other CTk controls
    (e.g. CTkCheckBox) paint on an internal ``tk.Canvas``; the ring is applied
    to whichever inner widget actually receives focus (outer frame fallback).
    The helper preserves existing bindings, adds no tab stops, and only
    allocates the 2 px ring while the control is focused.
    """
    target = _focus_ring_target(widget)
    try:
        widget._restyle_focus_surround = surround
    except Exception:
        pass

    def on_focus_in(_event=None) -> None:
        _set_focus_ring(target, True, surround)

    def on_focus_out(_event=None) -> None:
        _set_focus_ring(target, False, surround)

    try:
        widget.bind("<FocusIn>", on_focus_in, add="+")
        widget.bind("<FocusOut>", on_focus_out, add="+")
    except Exception:
        pass
    _set_focus_ring(target, False, surround)


def apply_input_style(widget, surround: str = Theme.BG_WINDOW) -> None:
    """Apply the shared input treatment plus focus ring and hover border."""
    try:
        widget.configure(**input_kwargs())
    except Exception:
        pass
    apply_focus(widget, surround)

    def on_enter(_event=None) -> None:
        if _widget_state(widget) == "disabled":
            return
        try:
            widget.configure(border_color=Theme.BORDER_STRONG)
        except Exception:
            pass
        refresh_focus_ring(widget)

    def on_leave(_event=None) -> None:
        try:
            widget.configure(border_color=Theme.DIVIDER)
        except Exception:
            pass
        refresh_focus_ring(widget)

    try:
        widget.bind("<Enter>", on_enter, add="+")
        widget.bind("<Leave>", on_leave, add="+")
    except Exception:
        pass


def sync_tab_buttons(
    buttons: Mapping[str, Any], active: str, enabled: bool = True
) -> None:
    """Style Settings General/OBS tabs, including their label colours."""
    for name, button in buttons.items():
        if not enabled:
            apply_button_style(button, "secondary", enabled=False)
            continue
        try:
            button.configure(
                corner_radius=Theme.RADIUS_CONTROL,
                border_width=1,
                state="normal",
                fg_color=Theme.ACCENT if name == active else Theme.BTN_SURFACE,
                hover_color=Theme.ACCENT_HOVER if name == active else Theme.BG_PANEL_RAISED,
                border_color=Theme.ACCENT if name == active else Theme.DIVIDER,
                text_color=Theme.ON_ACCENT if name == active else Theme.TEXT_DIM,
                text_color_disabled=Theme.TEXT_DISABLED,
            )
        except Exception:
            pass

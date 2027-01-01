import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ui_theme import (
    FontResolution,
    Theme,
    _focus_ring_target,
    attach_hover_text_color,
    button_kwargs,
    checkbox_kwargs,
    contrast_text_color,
    font_tokens,
    input_kwargs,
    option_menu_kwargs,
    progressbar_kwargs,
    register_bundled_fonts,
    scrollable_kwargs,
)


def channel(value: int) -> float:
    srgb = value / 255.0
    if srgb <= 0.04045:
        return srgb / 12.92
    return ((srgb + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    red, green, blue = (int(value[index : index + 2], 16) for index in (0, 2, 4))
    return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)


def contrast(foreground: str, background: str) -> float:
    lighter = max(luminance(foreground), luminance(background))
    darker = min(luminance(foreground), luminance(background))
    return (lighter + 0.05) / (darker + 0.05)


class ThemeTokenTests(unittest.TestCase):
    def test_palette_matches_design(self):
        expected = {
            "BG_WINDOW": "#000000",
            "BG_SURFACE": "#000000",
            "BG_PANEL_RAISED": "#0A0A0A",
            "BG_ENTRY": "#000000",
            "DIVIDER": "#262626",
            "BORDER_STRONG": "#999999",
            "BTN_SURFACE": "#000000",
            "BTN_SURFACE_HOVER": "#141414",
            "GREY": "#0A0A0A",
            "GREY_HOVER": "#141414",
            "ACCENT_TINT": "#260707",
            "ACCENT_LINE": "#991B1B",
            "TEXT_BRIGHT": "#FFFFFF",
            "TEXT_SECONDARY": "#B8B8B8",
            "TEXT_DIM": "#949494",
            "TEXT_DISABLED": "#5C5C5C",
            "ACCENT": "#FF2D2D",
            "ACCENT_HOVER": "#FF5A5A",
            "FOCUS": "#FF2D2D",
            "ON_ACCENT": "#000000",
            "GREEN": "#6EE787",
            "AMBER": "#FFB000",
            "RED": "#FF2D2D",
            "RED_HOVER": "#FF5A5A",
            "VIOLET": "#B388FF",
            "VIOLET_HOVER": "#5E3A99",
        }
        for name, value in expected.items():
            with self.subTest(token=name):
                self.assertEqual(getattr(Theme, name), value)

    def test_all_radii_are_square(self):
        self.assertEqual(Theme.RADIUS_PANEL, 0)
        self.assertEqual(Theme.RADIUS_CONTROL, 0)
        for kind in (
            "primary",
            "secondary",
            "destructive",
            "secondary_danger",
            "secondary_danger_hover",
        ):
            with self.subTest(kind=kind):
                self.assertEqual(button_kwargs(kind)["corner_radius"], 0)
        self.assertEqual(input_kwargs()["corner_radius"], 0)
        self.assertEqual(checkbox_kwargs()["corner_radius"], 0)
        self.assertEqual(option_menu_kwargs()["corner_radius"], 0)
        self.assertEqual(scrollable_kwargs()["corner_radius"], 0)
        self.assertEqual(progressbar_kwargs()["corner_radius"], 0)

    def test_documented_contrast_pairs(self):
        pairs = [
            (Theme.TEXT_BRIGHT, Theme.BG_WINDOW),
            (Theme.TEXT_SECONDARY, Theme.BG_WINDOW),
            (Theme.TEXT_DIM, Theme.BG_WINDOW),
            (Theme.ON_ACCENT, Theme.TEXT_BRIGHT),
            (Theme.ON_ACCENT, Theme.ACCENT),
            (Theme.ON_ACCENT, Theme.ACCENT_HOVER),
            (Theme.GREEN, Theme.BG_WINDOW),
            (Theme.AMBER, Theme.BG_WINDOW),
            (Theme.RED, Theme.BG_WINDOW),
            (Theme.VIOLET, Theme.BG_WINDOW),
            (Theme.TEXT_BRIGHT, Theme.VIOLET_HOVER),
            (Theme.TEXT_BRIGHT, Theme.ACCENT_TINT),
            (Theme.TEXT_SECONDARY, Theme.ACCENT_TINT),
        ]
        for foreground, background in pairs:
            with self.subTest(fg=foreground, bg=background):
                self.assertGreaterEqual(contrast(foreground, background), 4.5)

    def test_disabled_text_is_reserved_for_disabled_labels(self):
        self.assertLess(contrast(Theme.TEXT_DISABLED, Theme.BG_WINDOW), 4.5)

    def test_shared_control_kwargs_never_leave_ctk_defaults_blue(self):
        disabled = button_kwargs("primary", enabled=False)
        self.assertEqual(disabled["fg_color"], Theme.BTN_SURFACE)
        self.assertEqual(disabled["border_color"], Theme.DIVIDER)
        self.assertEqual(disabled["text_color"], Theme.TEXT_DISABLED)
        primary = button_kwargs("primary")
        self.assertEqual(primary["fg_color"], Theme.TEXT_BRIGHT)
        self.assertEqual(primary["hover_color"], Theme.ACCENT)
        self.assertEqual(primary["text_color"], Theme.ON_ACCENT)
        secondary = button_kwargs("secondary")
        self.assertEqual(secondary["border_color"], Theme.BORDER_STRONG)
        destructive = button_kwargs("destructive")
        self.assertEqual(destructive["border_color"], Theme.RED)
        self.assertEqual(destructive["hover_color"], Theme.RED_HOVER)
        entry = input_kwargs()
        self.assertEqual(entry["fg_color"], Theme.BG_ENTRY)
        self.assertEqual(entry["border_color"], Theme.DIVIDER)
        self.assertNotIn("#1F6AA5", entry.values())

    def test_swatch_tick_ink_contrasts_with_user_color(self):
        self.assertEqual(contrast_text_color("#FFFFFF"), Theme.ON_ACCENT)
        self.assertEqual(contrast_text_color("#000000"), Theme.TEXT_BRIGHT)
        # Mid-luminance user colours pick whichever ink actually has more contrast.
        self.assertEqual(contrast_text_color("#448AFF"), Theme.ON_ACCENT)
        self.assertEqual(contrast_text_color("#FF5252"), Theme.ON_ACCENT)
        self.assertEqual(contrast_text_color("#AB47BC"), Theme.TEXT_BRIGHT)
        self.assertEqual(contrast_text_color("#FFE082"), Theme.ON_ACCENT)
        self.assertEqual(contrast_text_color("not-a-color"), Theme.TEXT_BRIGHT)


class HoverAndFocusHelperTests(unittest.TestCase):
    class FakeWidget:
        def __init__(self):
            self.props = {
                "fg_color": Theme.BTN_SURFACE,
                "hover_color": Theme.RED_HOVER,
                "text_color": Theme.RED,
                "state": "normal",
            }
            self.bindings = {}

        def cget(self, key):
            return self.props[key]

        def configure(self, **kwargs):
            self.props.update(kwargs)

        def bind(self, sequence, func, add=None):
            self.bindings[sequence] = func

    def test_hover_swaps_fill_and_label_then_restores(self):
        widget = self.FakeWidget()
        attach_hover_text_color(widget, Theme.RED, Theme.ON_ACCENT)
        widget.bindings["<Enter>"]()
        self.assertEqual(widget.props["fg_color"], Theme.RED_HOVER)
        self.assertEqual(widget.props["text_color"], Theme.ON_ACCENT)
        widget.bindings["<Leave>"]()
        self.assertEqual(widget.props["fg_color"], Theme.BTN_SURFACE)
        self.assertEqual(widget.props["text_color"], Theme.RED)

    def test_disabled_button_does_not_enter_hover_style(self):
        widget = self.FakeWidget()
        widget.props["state"] = "disabled"
        attach_hover_text_color(widget, Theme.RED, Theme.ON_ACCENT)
        widget.bindings["<Enter>"]()
        self.assertEqual(widget.props["fg_color"], Theme.BTN_SURFACE)
        self.assertEqual(widget.props["text_color"], Theme.RED)

    def test_focus_ring_target_prefers_entry_then_canvas(self):
        class Widget:
            pass

        widget = Widget()
        self.assertIs(_focus_ring_target(widget), widget)
        canvas = object()
        widget._canvas = canvas
        self.assertIs(_focus_ring_target(widget), canvas)
        entry = object()
        widget._entry = entry
        self.assertIs(_focus_ring_target(widget), entry)


class FontResolutionTests(unittest.TestCase):
    def test_font_tokens_follow_design_roles(self):
        resolution = FontResolution(
            inter_family="Inter",
            mono_family="DM Mono",
            mono_strong_family="DM Mono Medium",
            strong_weight=None,
            inter_loaded=True,
            mono_loaded=True,
        )
        tokens = font_tokens(resolution)
        self.assertEqual(tokens["FONT_TITLE"], ("Inter", 16, "bold"))
        self.assertEqual(tokens["FONT_SUBTITLE"], ("DM Mono Medium", 11))
        self.assertEqual(tokens["FONT_SMALL"], ("DM Mono", 10))
        self.assertEqual(tokens["FONT_BODY"], ("Inter", 12))
        self.assertEqual(tokens["FONT_ROW"], ("DM Mono", 11))
        self.assertEqual(tokens["FONT_BUTTON"], ("DM Mono Medium", 11))
        self.assertEqual(tokens["FONT_BUTTON_SMALL"], ("DM Mono Medium", 10))
        self.assertEqual(tokens["FONT_TIMER"], ("DM Mono Medium", 20))

    def test_missing_fonts_fall_back_without_raising(self):
        missing = Path(tempfile.mkdtemp(prefix="cts-no-fonts-"))
        with self.assertLogs("ui_theme", level="WARNING") as logs:
            resolution = register_bundled_fonts(missing)
        self.assertEqual(resolution.inter_family, "Segoe UI")
        self.assertEqual(resolution.mono_family, "Consolas")
        self.assertEqual(resolution.mono_strong_family, "Consolas")
        self.assertEqual(resolution.strong_weight, "bold")
        self.assertFalse(resolution.inter_loaded)
        self.assertFalse(resolution.mono_loaded)
        tokens = font_tokens(resolution)
        self.assertEqual(tokens["FONT_TITLE"], ("Segoe UI", 16, "bold"))
        self.assertEqual(tokens["FONT_SUBTITLE"], ("Consolas", 11, "bold"))
        self.assertEqual(tokens["FONT_TIMER"], ("Consolas", 20, "bold"))
        self.assertTrue(any("Inter" in line for line in logs.output))
        self.assertTrue(any("DM Mono" in line for line in logs.output))

    def test_font_tokens_do_not_change_theme_until_applied(self):
        original = Theme.FONT_TITLE
        resolution = FontResolution(
            inter_family="Inter",
            mono_family="DM Mono",
            mono_strong_family="DM Mono Medium",
            strong_weight=None,
            inter_loaded=True,
            mono_loaded=True,
        )
        tokens = font_tokens(resolution)
        self.assertEqual(tokens["FONT_TITLE"], ("Inter", 16, "bold"))
        self.assertEqual(Theme.FONT_TITLE, original)
        # Applying is intentionally not exercised here: app/smoke startup owns
        # the one real resolution so tests stay free of Tk/font side effects.

    def test_ui_theme_import_has_no_tk_side_effects(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-c", "import ui_theme"],
            cwd=root,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(root)},
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_timestamp_gui_reexports_the_same_theme(self):
        import timestamp_gui

        self.assertIs(timestamp_gui.Theme, Theme)
        self.assertTrue(hasattr(timestamp_gui.Theme, "AMBER"))
        self.assertTrue(hasattr(timestamp_gui.Theme, "RED"))
        self.assertTrue(hasattr(timestamp_gui.Theme, "GREEN"))


if __name__ == "__main__":
    unittest.main()

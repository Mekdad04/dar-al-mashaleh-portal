"""
Theme constants for Dar Al-Mashaleh Management Portal.
Centralized style tokens: colors, radii, spacing, typography, shadows.
Use these constants everywhere instead of hard-coded values.
"""

import flet as ft


# ---------------------------------------------------------------------------
# Color Palette — light + dark, swappable at runtime
# ---------------------------------------------------------------------------
# Each palette defines the same set of tokens. The active palette is selected
# by `set_theme_mode("light"|"dark")`. Reading any attribute on `Colors` (e.g.
# `Colors.BACKGROUND`) goes through the metaclass and returns the value from
# the active palette — so views that are rebuilt after a toggle will pick up
# the new colors automatically.

_LIGHT_PALETTE = {
    "PRIMARY":         "#0F172A",   # Deep Slate-Midnight (header/sidebar)
    "SECONDARY":       "#334155",   # Muted Slate-Blue
    "ACCENT":          "#0EA5E9",   # Crisp Sky-Blue
    "BACKGROUND":      "#F1F5F9",   # Soft neutral gray
    "CARD":            "#FFFFFF",   # Pure white card surface
    "TEXT_MAIN":       "#1E293B",   # Dark slate text
    "TEXT_MUTED":      "#64748B",   # Soft slate label/helper text
    "BORDER":          "#E2E8F0",
    "INPUT_BORDER":    "#CBD5E1",
    "DIVIDER":         "#E5E7EB",
    "SHADOW":          "#E2E8F0",   # subtle card elevation
    "SUCCESS":         "#10B981",
    "WARNING":         "#F59E0B",
    "DANGER":          "#EF4444",
    # Foreground on the PRIMARY (header) surface — always near-white so
    # the brand text + theme-toggle icon stay legible in both modes.
    "ON_PRIMARY":      "#F8FAFC",
    "ON_PRIMARY_MUTED":"#94A3B8",
    # Translucent pill backgrounds, theme-tuned.
    "PILL_PRIMARY":    "#0F172A14",  # primary @ 8% — on light surfaces
    "PILL_ACCENT":     "#0EA5E914",  # accent  @ 8% — on light surfaces
    # Toggle button background tint on the header bar.
    "TOGGLE_BG":       "#FFFFFF14",
    "TOGGLE_BG_HOVER": "#FFFFFF26",
}

_DARK_PALETTE = {
    "PRIMARY":         "#020617",   # near-black for top bar
    "SECONDARY":       "#94A3B8",
    "ACCENT":          "#38BDF8",   # brighter sky-blue for contrast
    "BACKGROUND":      "#0F172A",   # Deep navy app background
    "CARD":            "#1E293B",   # Lighter navy for cards
    "TEXT_MAIN":       "#F8FAFC",   # Off-white text
    "TEXT_MUTED":      "#94A3B8",   # Slate-300 helper text
    "BORDER":          "#334155",
    "INPUT_BORDER":    "#475569",
    "DIVIDER":         "#1F2A3C",
    "SHADOW":          "#020617",
    "SUCCESS":         "#34D399",
    "WARNING":         "#FBBF24",
    "DANGER":          "#F87171",
    "ON_PRIMARY":      "#F8FAFC",
    "ON_PRIMARY_MUTED":"#94A3B8",
    # On a dark card surface, primary-tinted pills disappear — use a
    # light tint instead so order/badge chips remain readable.
    "PILL_PRIMARY":    "#F8FAFC1A",  # off-white @ 10%
    "PILL_ACCENT":     "#38BDF826",  # accent    @ 15%
    "TOGGLE_BG":       "#FFFFFF14",
    "TOGGLE_BG_HOVER": "#FFFFFF26",
}


class _ColorsMeta(type):
    """
    Metaclass that resolves `Colors.X` lookups against the active palette.
    Use `set_theme_mode()` to swap palettes at runtime.
    """
    _mode: str = "light"
    _palettes = {"light": _LIGHT_PALETTE, "dark": _DARK_PALETTE}

    def __getattr__(cls, name: str) -> str:
        try:
            return cls._palettes[cls._mode][name]
        except KeyError as exc:
            raise AttributeError(name) from exc


class Colors(metaclass=_ColorsMeta):
    """
    Dynamic palette façade. Reading any token attribute (`Colors.CARD`,
    `Colors.BACKGROUND`, ...) returns the value from the **active**
    palette — so theme switching just works as long as views are
    re-rendered after `set_theme_mode()`.

    The explicit `get_*_color()` helpers below accept an optional
    `theme_mode` argument for callers that need to resolve a color in a
    specific mode regardless of the global state (e.g. previews,
    inline-styled controls that bypass the metaclass).
    """

    # ------------------------------------------------------------------
    # Explicit mode-aware getters
    # ------------------------------------------------------------------
    @classmethod
    def _resolve(cls, token: str, theme_mode=None) -> str:
        mode = _normalize_mode(theme_mode)
        return _ColorsMeta._palettes[mode][token]

    @classmethod
    def get_bg_color(cls, theme_mode=None) -> str:
        return cls._resolve("BACKGROUND", theme_mode)

    @classmethod
    def get_card_color(cls, theme_mode=None) -> str:
        return cls._resolve("CARD", theme_mode)

    @classmethod
    def get_text_color(cls, theme_mode=None) -> str:
        return cls._resolve("TEXT_MAIN", theme_mode)

    @classmethod
    def get_muted_text_color(cls, theme_mode=None) -> str:
        return cls._resolve("TEXT_MUTED", theme_mode)

    @classmethod
    def get_border_color(cls, theme_mode=None) -> str:
        return cls._resolve("BORDER", theme_mode)


def _normalize_mode(theme_mode) -> str:
    """
    Accept either our internal string ('light'/'dark'), a Flet
    `ft.ThemeMode`, or None (== current active mode).
    """
    if theme_mode is None:
        return _ColorsMeta._mode
    # Flet enum compatibility
    name = getattr(theme_mode, "name", None) or getattr(theme_mode, "value", None)
    if isinstance(name, str):
        lowered = name.lower()
        if lowered in _ColorsMeta._palettes:
            return lowered
    if isinstance(theme_mode, str) and theme_mode.lower() in _ColorsMeta._palettes:
        return theme_mode.lower()
    return _ColorsMeta._mode


def set_theme_mode(mode: str) -> None:
    """Switch the active palette. `mode` is either 'light' or 'dark'."""
    if mode not in _ColorsMeta._palettes:
        raise ValueError(f"Unknown theme mode: {mode!r}")
    _ColorsMeta._mode = mode


def current_theme_mode() -> str:
    return _ColorsMeta._mode


def is_dark() -> bool:
    return _ColorsMeta._mode == "dark"


# ---------------------------------------------------------------------------
# Radii / Spacing / Sizing
# ---------------------------------------------------------------------------
class Radius:
    SM = 4
    MD = 8     # default card radius
    LG = 12
    XL = 16
    PILL = 999


class Spacing:
    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32


class FontSize:
    XS = 11
    SM = 12
    MD = 14    # default body
    LG = 16
    XL = 18
    H3 = 20
    H2 = 24
    H1 = 30


class FontWeight:
    REGULAR = ft.FontWeight.W_400
    MEDIUM = ft.FontWeight.W_500
    SEMIBOLD = ft.FontWeight.W_600
    BOLD = ft.FontWeight.W_700


# ---------------------------------------------------------------------------
# Shadows
# ---------------------------------------------------------------------------
def subtle_shadow() -> ft.BoxShadow:
    """
    Very subtle elevation. Uses the active palette's SHADOW token so cards
    elevate correctly in both light (soft gray) and dark (deep navy) modes.
    """
    return ft.BoxShadow(
        spread_radius=0,
        blur_radius=8,
        color=Colors.SHADOW,
        offset=ft.Offset(0, 2),
    )


def hover_shadow() -> ft.BoxShadow:
    return ft.BoxShadow(
        spread_radius=0,
        blur_radius=14,
        color=Colors.BORDER,
        offset=ft.Offset(0, 4),
    )


# ---------------------------------------------------------------------------
# Typography defaults (Arabic-friendly)
# ---------------------------------------------------------------------------
FONT_FAMILY = "Cairo, Tajawal, Segoe UI, Roboto, Arial, sans-serif"

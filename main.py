"""
دار المشالح الخاصة — Management Portal
Entry point. Configures the Flet page, RTL direction, theme, and mounts
the root layout with a tiny in-app router (clients list <-> client file).

Supports a Light/Dark theme toggle with persistent user preference.
"""

import flet as ft

from theme import (
    Colors,
    Spacing,
    FontSize,
    FontWeight,
    FONT_FAMILY,
    set_theme_mode,
    current_theme_mode,
    is_dark,
)
from models.database import init_db
from services import preferences
from ui.views.clients_view import ClientsView
from ui.views.client_detail_view import ClientDetailView


APP_TITLE = "دار المشالح الخاصة"
THEME_PREF_KEY = "theme_mode"  # "light" | "dark"


# ---------------------------------------------------------------------------
# Header (rebuilt on every theme change so the colors refresh)
# ---------------------------------------------------------------------------
def _header(on_toggle_theme) -> ft.Control:
    """
    Minimalist institutional header.

    Layout (visually, RTL):
        [ theme-toggle ] ........................ [ logo + brand name ]

    The outer Row is `rtl=True`, so `MainAxisAlignment.SPACE_BETWEEN`
    places the first source control on the right (branding) and the
    last on the left (toggle button).
    """
    branding = ft.Row(
        spacing=Spacing.MD,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        rtl=True,
        alignment=ft.MainAxisAlignment.START,
        controls=[
            ft.Icon(ft.Icons.ACCOUNT_BALANCE, color=Colors.ACCENT, size=28),
            ft.Text(
                APP_TITLE,
                rtl=True,
                # ON_PRIMARY is "near-white" in BOTH palettes so the title
                # stays legible on the dark PRIMARY header bar.
                color=Colors.ON_PRIMARY,
                size=FontSize.LG,
                weight=FontWeight.BOLD,
            ),
        ],
    )

    # Theme toggle — state-driven icon (sun in dark mode, moon in light).
    toggle_icon = ft.Icons.LIGHT_MODE if is_dark() else ft.Icons.DARK_MODE
    toggle_tooltip = "تبديل إلى الوضع الفاتح" if is_dark() else "تبديل إلى الوضع الداكن"

    theme_toggle = ft.Container(
        padding=ft.Padding.symmetric(horizontal=Spacing.SM),
        content=ft.IconButton(
            icon=toggle_icon,
            icon_color=Colors.ON_PRIMARY,
            icon_size=22,
            tooltip=toggle_tooltip,
            on_click=on_toggle_theme,
            style=ft.ButtonStyle(
                bgcolor={
                    ft.ControlState.DEFAULT: Colors.TOGGLE_BG,
                    ft.ControlState.HOVERED: Colors.TOGGLE_BG_HOVER,
                },
                shape=ft.RoundedRectangleBorder(radius=999),
                padding=ft.Padding.all(8),
            ),
        ),
    )

    return ft.Container(
        bgcolor=Colors.PRIMARY,
        padding=ft.Padding.only(
            right=Spacing.XL,
            left=Spacing.LG,
            top=Spacing.MD,
            bottom=Spacing.MD,
        ),
        content=ft.Row(
            rtl=True,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[branding, theme_toggle],
        ),
    )


# ---------------------------------------------------------------------------
# AppShell — tiny router that can remember its current route so it can
# re-render itself after theme changes.
# ---------------------------------------------------------------------------
class AppShell:
    """Main app container with header and routing."""

    def __init__(self, page: ft.Page):
        self.page = page
        self.body = ft.Container(expand=True, padding=ft.Padding.all(Spacing.XL))
        self.header_container = ft.Container(content=_header(self.toggle_theme))
        # Current route: ("clients",) or ("client_detail", client_id)
        self._route: tuple = ("clients",)

    # ---- root tree -----------------------------------------------------
    def root(self) -> ft.Control:
        return ft.Column(
            expand=True,
            spacing=0,
            controls=[self.header_container, self.body],
        )

    # ---- routes --------------------------------------------------------
    def show_clients(self):
        self._route = ("clients",)
        self.body.content = ClientsView(on_open_client=self.show_client_detail)
        self.page.update()

    def show_client_detail(self, client_id: int):
        self._route = ("client_detail", client_id)
        self.body.content = ClientDetailView(
            client_id=client_id, on_back=self.show_clients
        )
        self.page.update()

    # ---- theme toggle --------------------------------------------------
    def toggle_theme(self, e=None):
        new_mode = "light" if is_dark() else "dark"
        _apply_theme(self.page, new_mode)
        preferences.set(THEME_PREF_KEY, new_mode)
        self._rebuild()

    def _rebuild(self):
        """Re-render the header and current view so they pick up new colors."""
        # 1) Rebuild the header (its bgcolor/text/icon colors are baked in
        #    at construction time, so a fresh instance is needed).
        self.header_container.content = _header(self.toggle_theme)
        # 2) Re-mount the active view from scratch — that re-evaluates every
        #    `Colors.X` reference against the now-active palette.
        if self._route[0] == "client_detail":
            self.show_client_detail(self._route[1])
        else:
            self.show_clients()
        # 3) Force a full repaint of the whole tree (belt + suspenders —
        #    `show_*` already calls `page.update()`, but doing it once more
        #    here guarantees the header_container reassignment is flushed).
        self.page.update()


# ---------------------------------------------------------------------------
# Theme application (page-level styling driven by the active palette)
# ---------------------------------------------------------------------------
def _apply_theme(page: ft.Page, mode: str) -> None:
    """Switch the palette + apply page-level theme styling for `mode`."""
    set_theme_mode(mode)
    page.theme_mode = ft.ThemeMode.DARK if mode == "dark" else ft.ThemeMode.LIGHT
    page.bgcolor = Colors.BACKGROUND

    common_theme_args = dict(
        color_scheme_seed=Colors.ACCENT,
        font_family=FONT_FAMILY,
        use_material3=True,
        visual_density=ft.VisualDensity.COMFORTABLE,
    )
    scheme = ft.ColorScheme(
        primary=Colors.PRIMARY,
        secondary=Colors.SECONDARY,
        surface=Colors.CARD,
    )
    page.theme = ft.Theme(color_scheme=scheme, **common_theme_args)
    page.dark_theme = ft.Theme(color_scheme=scheme, **common_theme_args)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main(page: ft.Page) -> None:
    init_db()

    # Restore user's saved theme preference (defaults to light).
    saved_mode = preferences.get(THEME_PREF_KEY, "light")
    if saved_mode not in ("light", "dark"):
        saved_mode = "light"

    # Page meta
    page.title = APP_TITLE
    page.rtl = True
    page.padding = 0
    page.spacing = 0

    # Window sizing — compatible with Flet >= 0.70 (page.window) and older.
    try:
        page.window.min_width = 1024
        page.window.min_height = 680
        page.window.width = 1320
        page.window.height = 820
    except Exception:
        pass

    # Apply the saved/initial theme BEFORE building views so first paint
    # already uses the correct palette.
    _apply_theme(page, saved_mode)

    shell = AppShell(page)
    page.add(shell.root())
    shell.show_clients()
    page.update()


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")

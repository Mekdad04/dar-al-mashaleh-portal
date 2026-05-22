"""BaseCard — standard white card surface used across the portal."""

from __future__ import annotations

from typing import Optional

import flet as ft

from theme import Colors, Radius, Spacing, subtle_shadow


class BaseCard(ft.Container):
    """
    A standardized card container.

    - White background (#FFFFFF)
    - 8px rounded corners
    - Very subtle elevation shadow
    - Sensible default padding

    Use this as the building block for every panel/section to keep
    visual consistency across the dashboard.
    """

    def __init__(
        self,
        content: Optional[ft.Control] = None,
        padding: int | ft.Padding = Spacing.LG,
        margin: int | ft.Margin | None = None,
        expand: bool | int | None = None,
        col: dict | int | None = None,
        width: int | float | None = None,
        height: int | float | None = None,
        bgcolor: Optional[str] = None,
        border: Optional[ft.Border] = None,
        on_click=None,
        **kwargs,
    ):
        # IMPORTANT: resolve palette tokens at *call* time so theme toggles
        # work. Using `Colors.CARD` as a default argument would freeze the
        # value at module-import time (always light-mode white).
        super().__init__(
            content=content,
            padding=padding,
            margin=margin,
            bgcolor=bgcolor if bgcolor is not None else Colors.CARD,
            border_radius=Radius.MD,
            shadow=subtle_shadow(),
            border=border or ft.Border.all(1, Colors.BORDER),
            expand=expand,
            col=col,
            width=width,
            height=height,
            on_click=on_click,
            animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
            **kwargs,
        )

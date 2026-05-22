"""RTLField — TextField pre-configured for Arabic (Right-to-Left) input."""

from __future__ import annotations

from typing import Optional

import flet as ft

from theme import Colors, Radius, FontSize


class RTLField(ft.TextField):
    """
    A TextField optimized for Arabic input:

    - `rtl=True` so text flows right-to-left
    - `text_align=RIGHT` for natural Arabic reading
    - Themed colors: TEXT_MAIN for value, TEXT_MUTED for labels/hints
    - Consistent borders and 8px radius matching BaseCard
    """

    def __init__(
        self,
        label: Optional[str] = None,
        hint_text: Optional[str] = None,
        value: Optional[str] = None,
        password: bool = False,
        can_reveal_password: bool = False,
        multiline: bool = False,
        min_lines: int = 1,
        max_lines: int = 1,
        prefix_icon: Optional[str] = None,
        suffix_icon: Optional[str] = None,
        helper: Optional[str] = None,
        error: Optional[str] = None,
        read_only: bool = False,
        expand: bool | int | None = None,
        col: dict | int | None = None,
        width: int | float | None = None,
        on_change=None,
        on_submit=None,
        **kwargs,
    ):
        super().__init__(
            label=label,
            hint_text=hint_text,
            value=value,
            password=password,
            can_reveal_password=can_reveal_password,
            multiline=multiline,
            min_lines=min_lines,
            max_lines=max_lines,
            prefix_icon=prefix_icon,
            suffix_icon=suffix_icon,
            helper=helper,
            error=error,
            read_only=read_only,
            expand=expand,
            col=col,
            width=width,
            on_change=on_change,
            on_submit=on_submit,
            # RTL configuration
            rtl=True,
            text_align=ft.TextAlign.RIGHT,
            # Theming
            color=Colors.TEXT_MAIN,
            label_style=ft.TextStyle(color=Colors.TEXT_MUTED, size=FontSize.SM),
            hint_style=ft.TextStyle(color=Colors.TEXT_MUTED, size=FontSize.MD),
            helper_style=ft.TextStyle(color=Colors.TEXT_MUTED, size=FontSize.XS),
            text_style=ft.TextStyle(color=Colors.TEXT_MAIN, size=FontSize.MD),
            cursor_color=Colors.ACCENT,
            selection_color=Colors.ACCENT,
            bgcolor=Colors.CARD,
            filled=True,
            border_color=Colors.BORDER,
            focused_border_color=Colors.ACCENT,
            border_radius=Radius.MD,
            border_width=1,
            focused_border_width=2,
            content_padding=ft.Padding.symmetric(horizontal=12, vertical=12),
            **kwargs,
        )

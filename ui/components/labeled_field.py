"""
LabeledField — "Form-Builder" aesthetic input.

Renders a Column containing:
  - a small muted label (size=12, TEXT_MUTED) on top
  - a `TextField` directly below with outlined border, comfortable
    internal padding, and a bold-medium value style.

Designed for the Edit Order modal (and any other dense form). Replaces
the inline `label=` of `TextField` so the label and value never overlap.

Public API mirrors a TextField for the most-used props, plus a `.value`
property that proxies to the inner field so existing form code that does
`ctrl.value = ""` keeps working.
"""

from __future__ import annotations

from typing import Optional

import flet as ft

from theme import Colors, Radius, FontSize, FontWeight


class LabeledField(ft.Column):
    def __init__(
        self,
        label: str,
        hint_text: Optional[str] = None,
        value: Optional[str] = None,
        multiline: bool = False,
        min_lines: int = 1,
        max_lines: int = 1,
        prefix_icon: Optional[str] = None,
        suffix_icon: Optional[str] = None,
        read_only: bool = False,
        col: dict | int | None = None,
        expand: bool | int | None = None,
        on_change=None,
        on_submit=None,
        keyboard_type: Optional[ft.KeyboardType] = None,
    ):
        # --- Label (Text, size=12, TEXT_MUTED) --------------------------
        # The Column uses STRETCH (below) so this Text fills the column
        # cell width; `text_align=RIGHT` anchors the glyphs to the right
        # edge — equivalent to CrossAxisAlignment.END for the label, but
        # without shrinking the host control (which would also shrink the
        # input below it).
        self._label_text = ft.Text(
            label,
            rtl=True,
            text_align=ft.TextAlign.RIGHT,
            size=12,
            color=Colors.TEXT_MUTED,
            weight=FontWeight.MEDIUM,
        )

        # --- Field (TextField, outlined, padded) ------------------------
        self._field = ft.TextField(
            value=value or "",
            hint_text=hint_text,
            multiline=multiline,
            min_lines=min_lines,
            max_lines=max_lines,
            prefix_icon=prefix_icon,
            suffix_icon=suffix_icon,
            read_only=read_only,
            on_change=on_change,
            on_submit=on_submit,
            keyboard_type=keyboard_type,
            # RTL configuration
            rtl=True,
            text_align=ft.TextAlign.RIGHT,
            # Outlined border, subtle stroke
            border=ft.InputBorder.OUTLINE,
            border_color=Colors.INPUT_BORDER,
            focused_border_color=Colors.ACCENT,
            border_radius=Radius.MD,
            border_width=1,
            focused_border_width=2,
            # Internal padding so text never touches the borders
            content_padding=ft.Padding.all(10),
            # Surface + colors
            bgcolor=Colors.CARD,
            filled=True,
            color=Colors.TEXT_MAIN,
            cursor_color=Colors.ACCENT,
            # Value typography (bold-medium, dark slate)
            text_style=ft.TextStyle(
                color=Colors.TEXT_MAIN,
                size=FontSize.MD,
                weight=ft.FontWeight.W_500,
            ),
            hint_style=ft.TextStyle(color=Colors.TEXT_MUTED, size=FontSize.MD),
        )

        super().__init__(
            spacing=6,           # tight gap between label and input
            tight=True,
            col=col,
            expand=expand,
            # STRETCH so both label and field fill the column cell's full
            # width. Right-anchoring is handled by `text_align=RIGHT` on
            # both the label and the input.
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            rtl=True,
            controls=[self._label_text, self._field],
        )

    # ------------------------------------------------------------------
    # Value proxy — keeps existing form code (`ctrl.value = ""`) working.
    # ------------------------------------------------------------------
    @property
    def value(self) -> str:
        return self._field.value or ""

    @value.setter
    def value(self, v: str) -> None:
        self._field.value = v or ""

    @property
    def field(self) -> ft.TextField:
        """Direct access to the inner TextField if needed."""
        return self._field

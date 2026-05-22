"""
Client detail / file view: shows client identity, all their orders,
and an order editor (order fields + measurements).
"""

from __future__ import annotations

from typing import Callable, Optional

import flet as ft

from theme import Colors, Spacing, FontSize, FontWeight, Radius
from ui.components import BaseCard, RTLField, LabeledField
from services import client_service
from services.order_state import OrderStateManager
from models.entities import (
    Order,
    Measurements,
    ORDER_LABELS,
    MEASUREMENT_LABELS,
)


class ClientDetailView(ft.Column):
    def __init__(self, client_id: int, on_back: Callable[[], None]):
        super().__init__(expand=True, spacing=Spacing.LG)
        self.client_id = client_id
        self.on_back = on_back
        self.client = client_service.get_client(client_id)

        self.orders_list = ft.Column(spacing=Spacing.MD)

        self.controls = [
            self._header(),
            self._client_card(),
            self._orders_section(),
        ]

    def did_mount(self):
        self._reload_orders()

    # ------------------------------------------------------------------
    # Sections
    # ------------------------------------------------------------------
    def _header(self) -> ft.Control:
        back_btn = ft.TextButton(
            content=ft.Text("رجوع", rtl=True),
            icon=ft.Icons.ARROW_FORWARD,  # visual "back" in RTL points right
            on_click=lambda e: self.on_back(),
            style=ft.ButtonStyle(color=Colors.SECONDARY),
        )
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(
                    f"ملف العميل #{self.client.id} — {self.client.name}",
                    rtl=True,
                    size=FontSize.H3,
                    weight=FontWeight.BOLD,
                    color=Colors.TEXT_MAIN,
                ),
                back_btn,
            ],
        )

    def _client_card(self) -> ft.Control:
        return BaseCard(
            content=ft.ResponsiveRow(
                columns=12,
                spacing=Spacing.LG,
                run_spacing=Spacing.MD,
                controls=[
                    _info_block("الاسم", self.client.name, col={"xs": 12, "md": 5}),
                    _info_block("رقم الموبايل", self.client.phone, col={"xs": 12, "md": 4}),
                    _info_block("رقم السجل", str(self.client.id), col={"xs": 6, "md": 2}),
                    _info_block("تاريخ الإضافة", self.client.created_at, col={"xs": 12, "md": 12}),
                ],
            ),
        )

    def _orders_section(self) -> ft.Control:
        header = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    "طلبات العميل",
                    rtl=True,
                    size=FontSize.LG,
                    weight=FontWeight.SEMIBOLD,
                    color=Colors.TEXT_MAIN,
                ),
                ft.FilledButton(
                    content=ft.Text("إضافة طلب جديد", rtl=True),
                    icon=ft.Icons.ADD,
                    on_click=lambda e: self._open_order_dialog(),
                    style=ft.ButtonStyle(
                        bgcolor=Colors.ACCENT,
                        color=Colors.CARD,
                        shape=ft.RoundedRectangleBorder(radius=Radius.MD),
                        padding=ft.Padding.symmetric(horizontal=Spacing.LG, vertical=Spacing.MD),
                    ),
                ),
            ],
        )
        return BaseCard(
            expand=True,
            content=ft.Column(
                expand=True,
                spacing=Spacing.MD,
                controls=[
                    header,
                    ft.Divider(height=1, color=Colors.DIVIDER),
                    ft.Container(
                        expand=True,
                        content=ft.Column(
                            expand=True,
                            scroll=ft.ScrollMode.AUTO,
                            controls=[self.orders_list],
                        ),
                    ),
                ],
            ),
        )

    # ------------------------------------------------------------------
    # Orders rendering
    # ------------------------------------------------------------------
    def _reload_orders(self):
        orders = client_service.list_orders(self.client_id)
        self.orders_list.controls = (
            [self._order_card(o) for o in orders] if orders else [self._empty_orders()]
        )
        self.update()

    def _empty_orders(self) -> ft.Control:
        return ft.Container(
            padding=ft.Padding.all(Spacing.XL),
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.SM,
                controls=[
                    ft.Icon(ft.Icons.INVENTORY_2_OUTLINED, size=44, color=Colors.TEXT_MUTED),
                    ft.Text(
                        "لا توجد طلبات لهذا العميل بعد",
                        rtl=True,
                        size=FontSize.MD,
                        color=Colors.TEXT_MUTED,
                    ),
                ],
            ),
        )

    def _order_card(self, order: Order) -> ft.Control:
        # Header row: order id, date, actions
        head = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=Spacing.MD,
                    controls=[
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                            bgcolor=Colors.PILL_PRIMARY,
                            border_radius=Radius.PILL,
                            content=ft.Text(
                                f"طلب #{order.id}",
                                rtl=True,
                                size=FontSize.XS,
                                color=Colors.TEXT_MAIN,
                                weight=FontWeight.SEMIBOLD,
                            ),
                        ),
                        ft.Text(order.created_at, size=FontSize.SM, color=Colors.TEXT_MUTED),
                    ],
                ),
                ft.Row(
                    spacing=Spacing.XS,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.EDIT_OUTLINED,
                            icon_color=Colors.SECONDARY,
                            tooltip="تعديل الطلب",
                            on_click=lambda e, o=order: self._open_order_dialog(o),
                        ),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=Colors.DANGER,
                            tooltip="حذف الطلب",
                            on_click=lambda e, oid=order.id: self._confirm_delete_order(oid),
                        ),
                    ],
                ),
            ],
        )

        # Order fields grid
        order_grid = ft.ResponsiveRow(
            columns=12,
            spacing=Spacing.MD,
            run_spacing=Spacing.SM,
            controls=[
                _info_block(label, getattr(order, key) or "—", col={"xs": 12, "sm": 6, "md": 4})
                for key, label in ORDER_LABELS.items()
                if key != "notes"
            ] + [
                _info_block("الملاحظات", order.notes or "—", col={"xs": 12}),
            ],
        )

        # Measurements grid
        measurements_grid = ft.ResponsiveRow(
            columns=12,
            spacing=Spacing.MD,
            run_spacing=Spacing.SM,
            controls=[
                _info_block(
                    label,
                    getattr(order.measurements, key) or "—",
                    col={"xs": 6, "sm": 4, "md": 3, "lg": 2},
                )
                for key, label in MEASUREMENT_LABELS.items()
            ],
        )

        return ft.Container(
            padding=ft.Padding.all(Spacing.LG),
            border=ft.Border.all(1, Colors.BORDER),
            border_radius=Radius.MD,
            bgcolor=Colors.CARD,
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    head,
                    ft.Divider(height=1, color=Colors.DIVIDER),
                    _section_label("تفاصيل الطلب"),
                    order_grid,
                    ft.Divider(height=1, color=Colors.DIVIDER),
                    _section_label("المقاسات"),
                    measurements_grid,
                ],
            ),
        )

    # ------------------------------------------------------------------
    # Order dialog (add/edit) — driven by OrderStateManager
    # ------------------------------------------------------------------
    def _open_order_dialog(self, order: Optional[Order] = None):
        page = self.page

        # --- 1. Initialize state ----------------------------------------
        state = OrderStateManager()
        if order is not None and order.id:
            state.load_order(order.id)
        else:
            state.start_new(self.client_id)

        # --- 2. Build field controls bound to state ---------------------
        # Order details: 3 per row on desktop (md=4 of 12). The "notes"
        # field is special — full-width, tall multiline textarea, always
        # rendered last in the section.
        def _order_field(key: str, label: str) -> LabeledField:
            if key == "notes":
                return LabeledField(
                    label=label,
                    value=state.get(key),
                    multiline=True,
                    min_lines=3,
                    max_lines=6,
                    col={"xs": 12, "sm": 12, "md": 12, "lg": 12},
                    on_change=lambda e, k=key: state.set_field(k, e.control.value),
                )
            return LabeledField(
                label=label,
                value=state.get(key),
                col={"xs": 12, "sm": 6, "md": 4},
                on_change=lambda e, k=key: state.set_field(k, e.control.value),
            )

        # Build non-notes first, then append notes at the bottom of the section.
        order_fields = {
            key: _order_field(key, label)
            for key, label in ORDER_LABELS.items()
            if key != "notes"
        }
        order_fields["notes"] = _order_field("notes", ORDER_LABELS["notes"])
        # Measurements: dense — 4 per row on desktop (md=3), 3 on tablet (sm=4),
        # 2 on phones (xs=6) — keeps the form readable, not stretched.
        measurement_fields = {
            key: LabeledField(
                label=label,
                value=state.get(key),
                col={"xs": 6, "sm": 4, "md": 3, "lg": 3},
                on_change=lambda e, k=key: state.set_field(k, e.control.value),
            )
            for key, label in MEASUREMENT_LABELS.items()
        }

        # --- 3. Dynamic header parts (title + edit badge) ---------------
        title_text = ft.Text(
            "",  # filled by _refresh_header()
            rtl=True,
            size=FontSize.H3,
            weight=FontWeight.BOLD,
        )
        edit_badge = ft.Container(
            visible=False,
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
            bgcolor=Colors.ACCENT,
            border_radius=Radius.PILL,
            content=ft.Text(
                "وضع التعديل",
                rtl=True,
                size=FontSize.XS,
                color=Colors.CARD,
                weight=FontWeight.SEMIBOLD,
            ),
        )

        # --- 4. Primary + Cancel buttons (style varies by mode) ---------
        primary_label = ft.Text("", rtl=True, color=Colors.CARD, weight=FontWeight.SEMIBOLD)
        primary_btn = ft.FilledButton(
            content=primary_label,
            icon=ft.Icons.SAVE_OUTLINED,
            style=ft.ButtonStyle(
                bgcolor=Colors.ACCENT,
                color=Colors.CARD,
                shape=ft.RoundedRectangleBorder(radius=Radius.MD),
                padding=ft.Padding.symmetric(horizontal=Spacing.LG, vertical=Spacing.MD),
            ),
        )
        cancel_btn = ft.OutlinedButton(
            content=ft.Text("إلغاء", rtl=True),
            icon=ft.Icons.CLOSE,
            style=ft.ButtonStyle(
                color=Colors.SECONDARY,
                side=ft.BorderSide(1, Colors.BORDER),
                shape=ft.RoundedRectangleBorder(radius=Radius.MD),
                padding=ft.Padding.symmetric(horizontal=Spacing.LG, vertical=Spacing.MD),
            ),
        )

        # --- 5. Header row (RTL: badge top-right via reversed row) ------
        header_row = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[title_text, edit_badge],
        )

        # --- 6. Refresh function: re-applies UI from state --------------
        def refresh_header_and_buttons():
            if state.is_edit_mode:
                title_text.value = f"تعديل الطلب رقم #{state.active_order_id}"
                title_text.color = Colors.ACCENT
                edit_badge.visible = True
                primary_label.value = "تحديث الطلب"
                primary_btn.style.bgcolor = Colors.SECONDARY
                primary_btn.icon = ft.Icons.UPDATE
            else:
                title_text.value = "إضافة طلب جديد"
                title_text.color = Colors.TEXT_MAIN
                edit_badge.visible = False
                primary_label.value = "حفظ"
                primary_btn.style.bgcolor = Colors.ACCENT
                primary_btn.icon = ft.Icons.SAVE_OUTLINED

        def clear_form():
            for k, ctrl in order_fields.items():
                ctrl.value = ""
            for k, ctrl in measurement_fields.items():
                ctrl.value = ""

        # --- 7. Handlers ------------------------------------------------
        def save_or_update(_):
            try:
                state.save_or_update()
            except Exception as ex:  # noqa: BLE001
                page.show_dialog(
                    ft.SnackBar(
                        content=ft.Text(str(ex), rtl=True, color=Colors.CARD),
                        bgcolor=Colors.DANGER,
                    )
                )
                return
            page.pop_dialog()
            self._reload_orders()

        def cancel(_):
            # Reset edit mode + clear the form snapshot, then close.
            state.reset()
            clear_form()
            page.pop_dialog()

        primary_btn.on_click = save_or_update
        cancel_btn.on_click = cancel

        # --- 8. Dialog body --------------------------------------------
        # Title gets extra bottom margin (header_block) to clearly separate
        # it from the first row of inputs.
        header_block = ft.Container(
            margin=ft.Margin.only(bottom=Spacing.SM),
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    header_row,
                    ft.Divider(height=1, color=Colors.DIVIDER),
                ],
            ),
        )
        body = ft.Column(
            tight=False,
            scroll=ft.ScrollMode.AUTO,
            spacing=Spacing.LG,
            controls=[
                header_block,
                _section_label("تفاصيل الطلب"),
                ft.ResponsiveRow(
                    columns=12,
                    spacing=Spacing.MD,
                    run_spacing=Spacing.MD,
                    rtl=True,
                    controls=list(order_fields.values()),
                ),
                ft.Divider(height=1, color=Colors.DIVIDER),
                _section_label("المقاسات"),
                ft.ResponsiveRow(
                    columns=12,
                    spacing=Spacing.MD,
                    run_spacing=Spacing.MD,
                    rtl=True,
                    controls=list(measurement_fields.values()),
                ),
            ],
        )

        dialog = ft.AlertDialog(
            modal=True,
            content=ft.Container(
                width=min(900, (_window_size(page, "width") or 1200) - 120),
                height=min(640, (_window_size(page, "height") or 800) - 140),
                content=body,
            ),
            actions=[cancel_btn, primary_btn],
            actions_alignment=ft.MainAxisAlignment.START,
        )

        # Apply initial state-driven UI, then open.
        refresh_header_and_buttons()
        page.show_dialog(dialog)

    def _confirm_delete_order(self, order_id: int):
        page = self.page

        def do_delete(_):
            client_service.delete_order(order_id)
            page.pop_dialog()
            self._reload_orders()

        def cancel(_):
            page.pop_dialog()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("تأكيد حذف الطلب", rtl=True, color=Colors.TEXT_MAIN),
            content=ft.Text(
                "سيتم حذف هذا الطلب ومقاساته نهائياً. هل تريد المتابعة؟",
                rtl=True,
                color=Colors.TEXT_MAIN,
            ),
            actions=[
                ft.TextButton("إلغاء", on_click=cancel),
                ft.FilledButton(
                    "حذف",
                    on_click=do_delete,
                    style=ft.ButtonStyle(bgcolor=Colors.DANGER, color=Colors.CARD),
                ),
            ],
        )
        page.show_dialog(dialog)


# ---------------------------------------------------------------------------
# Small helpers (local to this view)
# ---------------------------------------------------------------------------
def _info_block(label: str, value: str, col=None) -> ft.Control:
    """
    A "data cell": thin bordered box that groups a small muted label
    above a bold value. Used for client identity, order details, and
    measurement values to deliver high-density readability.
    """
    return ft.Container(
        col=col,
        padding=ft.Padding.symmetric(horizontal=Spacing.MD, vertical=Spacing.SM),
        border=ft.Border.all(1, Colors.BORDER),
        border_radius=Radius.MD,
        bgcolor=Colors.CARD,
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Text(
                    label,
                    rtl=True,
                    size=FontSize.XS,
                    color=Colors.TEXT_MUTED,
                    weight=FontWeight.MEDIUM,
                ),
                ft.Text(
                    value or "—",
                    rtl=True,
                    size=FontSize.MD,
                    color=Colors.TEXT_MAIN,
                    weight=FontWeight.BOLD,
                    selectable=True,
                ),
            ],
        ),
    )


def _window_size(page, dim: str):
    """Best-effort read of window width/height across Flet versions."""
    try:
        return getattr(page.window, dim)
    except Exception:
        return getattr(page, f"window_{dim}", None)


def _section_label(text: str) -> ft.Control:
    """
    Section heading with a thin underline divider — visually separates
    the label from the data fields beneath it.
    """
    return ft.Column(
        spacing=Spacing.XS,
        controls=[
            ft.Text(
                text,
                rtl=True,
                size=FontSize.MD,
                weight=FontWeight.SEMIBOLD,
                color=Colors.SECONDARY,
            ),
            ft.Container(height=1, bgcolor=Colors.DIVIDER),
        ],
    )

"""
Clients list view: search, add, export, open client file.
"""

from __future__ import annotations

from typing import Callable
from pathlib import Path
import tkinter as tk
from tkinter import filedialog

import flet as ft

from theme import Colors, Spacing, FontSize, FontWeight, Radius
from ui.components import BaseCard, RTLField
from services import client_service
from services.export_service import export_clients_csv


class ClientsView(ft.Column):
    def __init__(self, on_open_client: Callable[[int], None]):
        super().__init__(expand=True, spacing=Spacing.LG)
        self.on_open_client = on_open_client
        self.search_field = RTLField(
            hint_text="ابحث بالاسم أو رقم الهاتف...",
            prefix_icon=ft.Icons.SEARCH,
            expand=True,
        )
        self.search_field.on_change = self._on_search_change

        self.results_column = ft.Column(spacing=Spacing.SM, expand=True)
        self.count_text = ft.Text("", size=FontSize.SM, color=Colors.TEXT_MUTED, rtl=True)

        self.controls = [
            self._toolbar(),
            self._results_card(),
        ]

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def did_mount(self):
        self._reload()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _toolbar(self) -> ft.Control:
        add_btn = ft.FilledButton(
            content=ft.Text("إضافة عميل", rtl=True),
            icon=ft.Icons.PERSON_ADD_ALT_1,
            on_click=self._open_add_dialog,
            style=ft.ButtonStyle(
                bgcolor=Colors.ACCENT,
                color=Colors.CARD,
                shape=ft.RoundedRectangleBorder(radius=Radius.MD),
                padding=ft.Padding.symmetric(horizontal=Spacing.LG, vertical=Spacing.MD),
            ),
        )

        export_btn = ft.OutlinedButton(
            content=ft.Text("تصدير الأسماء والأرقام", rtl=True),
            icon=ft.Icons.FILE_DOWNLOAD_OUTLINED,
            on_click=self._export_clicked,
            style=ft.ButtonStyle(
                color="#ECFDF5",  # soft off-white/pale green
                bgcolor="#065F46",  # deep emerald
                side=ft.BorderSide(1, "#065F46"),
                shape=ft.RoundedRectangleBorder(radius=Radius.MD),
                padding=ft.Padding.symmetric(horizontal=Spacing.LG, vertical=Spacing.MD),
                # Hover state: slightly lighter shade
                animation_duration=150,
                overlay_color={
                    ft.ControlState.HOVERED: "#047857",
                },
            ),
        )

        return BaseCard(
            content=ft.Row(
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.MD,
                controls=[
                    self.search_field,
                    add_btn,
                    export_btn,
                ],
            ),
        )

    def _results_card(self) -> ft.Control:
        header = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(
                    "العملاء",
                    rtl=True,
                    size=FontSize.LG,
                    weight=FontWeight.SEMIBOLD,
                    color=Colors.TEXT_MAIN,
                ),
                self.count_text,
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
                            controls=[self.results_column],
                        ),
                    ),
                ],
            ),
        )

    # ------------------------------------------------------------------
    # Data loading + rendering
    # ------------------------------------------------------------------
    def _reload(self):
        query = self.search_field.value or ""
        clients = client_service.list_clients(query)
        self.results_column.controls = [self._row(c) for c in clients] or [self._empty()]
        self.count_text.value = f"عدد النتائج: {len(clients)}"
        self.update()

    def _row(self, c) -> ft.Control:
        orders_count = client_service.count_orders(c.id)
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=Spacing.MD, vertical=Spacing.MD),
            border_radius=Radius.MD,
            bgcolor=Colors.CARD,
            ink=True,
            on_click=lambda e, cid=c.id: self.on_open_client(cid),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    # Right side (visually first in RTL): identity
                    ft.Row(
                        spacing=Spacing.MD,
                        controls=[
                            ft.CircleAvatar(
                                content=ft.Text(
                                    (c.name[:1] or "?").upper(), color=Colors.CARD
                                ),
                                bgcolor=Colors.PRIMARY,
                                radius=18,
                            ),
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text(
                                        c.name,
                                        rtl=True,
                                        size=FontSize.MD,
                                        weight=FontWeight.SEMIBOLD,
                                        color=Colors.TEXT_MAIN,
                                    ),
                                    ft.Text(
                                        c.phone,
                                        size=FontSize.SM,
                                        color=Colors.TEXT_MUTED,
                                    ),
                                ],
                            ),
                        ],
                    ),
                    # Left side: meta + actions
                    ft.Row(
                        spacing=Spacing.SM,
                        controls=[
                            ft.Container(
                                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                                bgcolor=Colors.PILL_ACCENT,
                                border_radius=Radius.PILL,
                                content=ft.Text(
                                    f"{orders_count} طلب",
                                    rtl=True,
                                    size=FontSize.XS,
                                    color=Colors.ACCENT,
                                    weight=FontWeight.SEMIBOLD,
                                ),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.EDIT_OUTLINED,
                                icon_color=Colors.SECONDARY,
                                tooltip="تعديل",
                                on_click=lambda e, client=c: self._open_edit_dialog(client),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color=Colors.DANGER,
                                tooltip="حذف",
                                on_click=lambda e, cid=c.id, nm=c.name: self._confirm_delete(cid, nm),
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CHEVRON_LEFT,
                                icon_color=Colors.TEXT_MUTED,
                                tooltip="فتح الملف",
                                on_click=lambda e, cid=c.id: self.on_open_client(cid),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def _empty(self) -> ft.Control:
        return ft.Container(
            padding=ft.Padding.all(Spacing.XL),
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.SM,
                controls=[
                    ft.Icon(ft.Icons.FOLDER_OPEN, size=48, color=Colors.TEXT_MUTED),
                    ft.Text(
                        "لا توجد سجلات بعد",
                        rtl=True,
                        size=FontSize.MD,
                        color=Colors.TEXT_MUTED,
                    ),
                ],
            ),
        )

    # ------------------------------------------------------------------
    # Handlers
    # ------------------------------------------------------------------
    def _on_search_change(self, e):
        self._reload()

    def _open_add_dialog(self, e):
        self._open_client_dialog(title="إضافة عميل")

    def _open_edit_dialog(self, client):
        self._open_client_dialog(title="تعديل بيانات العميل", client=client)

    def _open_client_dialog(self, title: str, client=None):
        page = self.page
        name_field = RTLField(label="اسم العميل", value=client.name if client else "")
        phone_field = RTLField(
            label="رقم الموبايل",
            value=client.phone if client else "",
            keyboard_type=ft.KeyboardType.PHONE,
        )
        error_text = ft.Text("", color=Colors.DANGER, size=FontSize.SM, rtl=True)

        def save(_):
            try:
                if client:
                    client_service.update_client(client.id, name_field.value, phone_field.value)
                else:
                    client_service.create_client(name_field.value, phone_field.value)
            except ValueError as ex:
                error_text.value = str(ex)
                error_text.update()
                return
            page.pop_dialog()
            self._reload()

        def cancel(_):
            page.pop_dialog()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(title, rtl=True, color=Colors.TEXT_MAIN),
            content=ft.Container(
                width=420,
                content=ft.Column(
                    tight=True,
                    spacing=Spacing.MD,
                    controls=[name_field, phone_field, error_text],
                ),
            ),
            actions=[
                ft.TextButton("إلغاء", on_click=cancel),
                ft.FilledButton(
                    "حفظ",
                    on_click=save,
                    style=ft.ButtonStyle(bgcolor=Colors.ACCENT, color=Colors.CARD),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.START,
        )
        page.show_dialog(dialog)

    def _confirm_delete(self, client_id: int, name: str):
        page = self.page

        def do_delete(_):
            client_service.delete_client(client_id)
            page.pop_dialog()
            self._reload()

        def cancel(_):
            page.pop_dialog()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("تأكيد الحذف", rtl=True, color=Colors.TEXT_MAIN),
            content=ft.Text(
                f"سيتم حذف العميل «{name}» وجميع طلباته. هل تريد المتابعة؟",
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

    def _export_clicked(self, e):
        page = self.page

        # Use tkinter file dialog as workaround for Flet 0.85 FilePicker bug
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        root.attributes('-topmost', True)  # Bring dialog to front

        path = filedialog.asksaveasfilename(
            title="حفظ ملف العملاء",
            initialfile="clients.csv",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialdir=str(Path.home())
        )

        root.destroy()

        if not path:
            return

        if not path.lower().endswith(".csv"):
            path += ".csv"

        clients = client_service.list_clients(self.search_field.value or "")
        export_clients_csv(clients, path)

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(
                    f"تم التصدير بنجاح إلى:\n{path}",
                    rtl=True, color=Colors.CARD,
                ),
                bgcolor=Colors.SUCCESS,
            )
        )

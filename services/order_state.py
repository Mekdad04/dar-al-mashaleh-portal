"""
OrderStateManager — single source of truth for the order form.

Tracks whether we are creating a new order or editing an existing one,
owns the in-flight `current_data` snapshot, and exposes a
`save_or_update()` entry point that delegates to the right service call.

The UI layer should:
  1. Call `start_new(client_id)` or `load_order(order_id)` before opening
     the form.
  2. Render itself based on `is_edit_mode` / `active_order_id`.
  3. Push the latest field values into `current_data` (via `set_field` or
     bulk `update_data`) and call `save_or_update()` on submit.
  4. Call `reset()` on cancel.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Optional

from models.entities import (
    Order,
    Measurements,
    ORDER_LABELS,
    MEASUREMENT_LABELS,
)
from services import client_service


# Canonical list of editable keys, flat (order fields + measurement fields).
ORDER_KEYS = list(ORDER_LABELS.keys())
MEASUREMENT_KEYS = list(MEASUREMENT_LABELS.keys())
ALL_KEYS = ORDER_KEYS + MEASUREMENT_KEYS


def _blank_data() -> dict:
    return {k: "" for k in ALL_KEYS}


class OrderStateManager:
    def __init__(self) -> None:
        self.is_edit_mode: bool = False
        self.active_order_id: Optional[int] = None
        self.client_id: Optional[int] = None
        self.current_data: dict = _blank_data()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def start_new(self, client_id: int) -> None:
        """Prepare the manager for creating a new order."""
        self.is_edit_mode = False
        self.active_order_id = None
        self.client_id = client_id
        self.current_data = _blank_data()

    def load_order(self, order_id: int) -> None:
        """Fetch an existing order and populate `current_data` for editing."""
        order = client_service.get_order(order_id)
        if order is None:
            raise ValueError(f"الطلب رقم {order_id} غير موجود")
        self.is_edit_mode = True
        self.active_order_id = order_id
        self.client_id = order.client_id
        self.current_data = self._order_to_data(order)

    def reset(self) -> None:
        """Exit edit mode and clear the form snapshot."""
        self.is_edit_mode = False
        self.active_order_id = None
        # Keep client_id so a follow-up "new order" stays in the same file.
        self.current_data = _blank_data()

    # ------------------------------------------------------------------
    # Data accessors
    # ------------------------------------------------------------------
    def set_field(self, key: str, value: str) -> None:
        if key in ALL_KEYS:
            self.current_data[key] = value or ""

    def update_data(self, data: dict) -> None:
        for k, v in (data or {}).items():
            self.set_field(k, v)

    def get(self, key: str, default: str = "") -> str:
        return self.current_data.get(key, default) or default

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def save_or_update(self, form_data: Optional[dict] = None) -> int:
        """
        Persist the current form state.
        Returns the order id (new or existing).
        """
        if form_data:
            self.update_data(form_data)
        if self.client_id is None:
            raise ValueError("لا يوجد عميل مرتبط بهذا الطلب")

        order = self._data_to_order(
            client_id=self.client_id,
            order_id=self.active_order_id,
            data=self.current_data,
        )

        if self.is_edit_mode and self.active_order_id:
            client_service.update_order(order)
            return self.active_order_id

        new_id = client_service.create_order(order)
        # After a successful create we stay out of edit mode but remember the id.
        self.active_order_id = new_id
        return new_id

    # ------------------------------------------------------------------
    # Mapping helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _order_to_data(order: Order) -> dict:
        data = _blank_data()
        for k in ORDER_KEYS:
            data[k] = getattr(order, k, "") or ""
        for k in MEASUREMENT_KEYS:
            data[k] = getattr(order.measurements, k, "") or ""
        return data

    @staticmethod
    def _data_to_order(client_id: int, order_id: Optional[int], data: dict) -> Order:
        m = Measurements(order_id=order_id, **{k: data.get(k, "") or "" for k in MEASUREMENT_KEYS})
        return Order(
            id=order_id,
            client_id=client_id,
            measurements=m,
            **{k: data.get(k, "") or "" for k in ORDER_KEYS},
        )

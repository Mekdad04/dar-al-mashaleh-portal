"""Dataclasses representing rows in the archive."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional


# ---------- Field labels (Arabic) for UI rendering ----------
ORDER_LABELS = {
    "fabric_type":  "نوع القماش",
    "pattern":      "النقشة",
    "model_no":     "رقم الموديل",
    "installation": "التركيب",
    "kohl":         "التكحيل",
    "notes":        "الملاحظات",
}

MEASUREMENT_LABELS = {
    "hand":         "مقاس اليد",
    "matn":         "مقاس المتن",
    "hufra":        "مقاس الحفرة",
    "zari_length":  "طول الزري",
    "zari_width":   "عرض الزري",
    "front_pleat":  "خبانة أمام",
    "back_pleat":   "خبانة خلف",
    "perimeter":    "المحيط",
    "front_length": "الطول أمام",
    "back_length":  "الطول خلف",
    "chest":        "الصدر",
    "belly":        "البطن",
    "waist":        "الخصر",
    "shoulder":     "الكتف",
    "length":       "الطول",
}


@dataclass
class Client:
    id: Optional[int] = None
    name: str = ""
    phone: str = ""
    created_at: str = ""


@dataclass
class Measurements:
    order_id: Optional[int] = None
    hand: str = ""
    matn: str = ""
    hufra: str = ""
    zari_length: str = ""
    zari_width: str = ""
    front_pleat: str = ""
    back_pleat: str = ""
    perimeter: str = ""
    front_length: str = ""
    back_length: str = ""
    chest: str = ""
    belly: str = ""
    waist: str = ""
    shoulder: str = ""
    length: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Order:
    id: Optional[int] = None
    client_id: Optional[int] = None
    fabric_type: str = ""
    pattern: str = ""
    model_no: str = ""
    installation: str = ""
    kohl: str = ""
    notes: str = ""
    created_at: str = ""
    measurements: Measurements = field(default_factory=Measurements)

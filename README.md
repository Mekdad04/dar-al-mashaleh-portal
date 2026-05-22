# دار المشالح الخاصة — Management Portal

Internal institutional management dashboard built with **Python + Flet**, natively RTL and fully responsive.

## Stack
- Python 3.10+
- [Flet](https://flet.dev) (Material 3, RTL)

## Project Structure
```
.
├── main.py              # Flet entry point (page setup, root layout)
├── theme.py             # Color palette, spacing, radii, shadows, typography
├── ui/
│   └── components/      # Reusable Flet components (BaseCard, RTLField, ...)
├── services/            # Business logic / data access
├── models/              # Domain models / schemas
└── assets/              # Images, icons, fonts
```

## Design Tokens
| Token        | Value     | Purpose                  |
|--------------|-----------|--------------------------|
| PRIMARY      | `#0F172A` | Headers, sidebar         |
| SECONDARY    | `#334155` | Secondary surfaces       |
| ACCENT       | `#0EA5E9` | Highlights, CTAs         |
| BACKGROUND   | `#F1F5F9` | Page background          |
| CARD         | `#FFFFFF` | Card surfaces            |
| TEXT_MAIN    | `#1E293B` | Primary text             |
| TEXT_MUTED   | `#64748B` | Labels, helper text      |

## Layout Rules
- **No absolute positioning.** Use `Row`, `Column`, `ResponsiveRow` with `col` spans.
- `page.rtl = True` globally; components use `text_align=RIGHT` for Arabic.
- Cards use `BaseCard` (8px radius, subtle shadow, white surface).
- Inputs use `RTLField` for consistent Arabic-first UX.

## Features (Client Archive — Offline)
- Add / edit / delete clients (الاسم، رقم الموبايل).
- Each client has a **personal file** containing all of their orders.
- Per order fields: نوع القماش، النقشة، رقم الموديل، التركيب، التكحيل، الملاحظات.
- Per order measurements: مقاس اليد، المتن، الحفرة، طول/عرض الزري، خبانة أمام/خلف، المحيط، الطول أمام/خلف، الصدر، البطن، الخصر، الكتف، الطول.
- Search clients by **name or phone** (live).
- Export client names + phones to **CSV** (UTF-8 BOM, opens in Excel with Arabic).
- 100% offline: data lives in `./data/archive.db` (SQLite).

## Run
```bash
pip install -r requirements.txt
python main.py
```

## Data location
- Database file: `./data/archive.db`
- Override with the `DAR_DATA_DIR` env var if needed.

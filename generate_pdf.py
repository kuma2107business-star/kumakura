"""出荷案内書 PDF generator.

Reads shipment data from data.json and produces a PDF with one
shipping notice (出荷案内書) per page.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Table, TableStyle

FONT_PATH = "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf"
FONT_NAME = "JP"

pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))


def draw_shipment(c: Canvas, sender: dict, receiver: dict, shipment: dict) -> None:
    page_w, page_h = A5
    margin_x = 10 * mm
    y = page_h - 12 * mm

    c.setFont(FONT_NAME, 9)
    c.drawString(margin_x, y, sender["postal"])
    y -= 4.5 * mm
    c.drawString(margin_x, y, sender["address"])
    y -= 4.5 * mm
    c.drawString(margin_x, y, sender["name"] + "（buscb取引付する一戸）")
    y -= 4.5 * mm
    c.drawString(margin_x, y, sender["company"])

    right_x = page_w - margin_x
    ry = page_h - 12 * mm
    c.drawRightString(right_x, ry, f"伝票No.　{shipment['denpyo_no']}")
    ry -= 6 * mm
    c.drawRightString(right_x, ry, receiver["company"])
    ry -= 4.5 * mm
    c.drawRightString(right_x, ry, receiver["factory"])
    ry -= 4.5 * mm
    c.drawRightString(right_x, ry, receiver["address"])
    ry -= 4.5 * mm
    c.drawRightString(right_x, ry, f"TEL. {receiver['tel']}")
    ry -= 4.5 * mm
    c.drawRightString(right_x, ry, f"FAX. {receiver['fax']}")

    title_y = page_h - 50 * mm
    c.setFont(FONT_NAME, 20)
    c.drawCentredString(page_w / 2, title_y, "出　荷　案　内　書")

    y = title_y - 10 * mm
    c.setFont(FONT_NAME, 10)
    c.drawString(margin_x, y, "御中")
    c.drawRightString(right_x, y, f"処理日付：　{shipment['process_date']}")

    header = ["発注No.", "コードNo.", "Lot No.\n品目名", "入数", "個数", "数量", "摘要"]
    rows: list[list[str]] = [header]
    for it in shipment["items"]:
        rows.append([
            it["hachuu_no"],
            it["code_no"],
            f"{it['lot_no']}\n{it['hinmei']}",
            it["irisu"],
            it["kosuu"],
            it["suuryou"],
            "",
        ])
    while len(rows) < 8:
        rows.append(["", "", "", "", "", "", ""])

    col_widths = [
        20 * mm,
        18 * mm,
        38 * mm,
        14 * mm,
        14 * mm,
        16 * mm,
        15 * mm,
    ]
    table = Table(rows, colWidths=col_widths, rowHeights=[10 * mm] + [10 * mm] * (len(rows) - 1))
    table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), FONT_NAME, 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (3, 1), (5, -1), "RIGHT"),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))

    total_w = sum(col_widths)
    table_x = (page_w - total_w) / 2
    table_y = y - 10 * mm - (10 * mm * len(rows))
    table.wrapOn(c, page_w, page_h)
    table.drawOn(c, table_x, table_y)

    c.setFont(FONT_NAME, 9)
    c.drawString(margin_x, 15 * mm, "株式会社　ビアセラボ　　様")


def build_pdf(data: dict, out_path: Path) -> None:
    c = Canvas(str(out_path), pagesize=A5)
    c.setTitle("出荷案内書")
    for shipment in data["shipments"]:
        draw_shipment(c, data["sender"], data["receiver"], shipment)
        c.showPage()
    c.save()


def main() -> None:
    parser = argparse.ArgumentParser(description="出荷案内書 PDF generator")
    parser.add_argument("--data", default="data.json", help="Input JSON path")
    parser.add_argument("--out", default="出荷案内書.pdf", help="Output PDF path")
    args = parser.parse_args()

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    build_pdf(data, Path(args.out))
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()

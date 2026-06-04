import io
from datetime import datetime

import pandas as pd


def export_excel(df: pd.DataFrame, summary: dict) -> bytes:
    try:
        import openpyxl
        from openpyxl.styles import PatternFill, Font, Alignment
    except ImportError:
        return b""

    wb = openpyxl.Workbook()
    header_fill = PatternFill("solid", fgColor="1F3864")
    header_font = Font(color="FFFFFF", bold=True)

    # Summary sheet
    ws = wb.active
    ws.title = "Summary"
    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 20

    ws["A1"] = "Arrest Data Analysis Summary"
    ws["A1"].fill = header_fill
    ws["A1"].font = Font(color="FFFFFF", bold=True, size=13)
    ws.merge_cells("A1:B1")
    ws["A1"].alignment = Alignment(horizontal="center")

    rows = [
        ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Total Arrests", summary["total_arrests"]),
        ("Date Range", summary["date_range"]),
        ("Unique Charges", summary["unique_charges"]),
        ("Average Age", summary.get("avg_age") or "N/A"),
    ]
    for r, (k, v) in enumerate(rows, 2):
        ws.cell(row=r, column=1, value=k).font = Font(bold=True)
        ws.cell(row=r, column=2, value=v)

    # Category breakdown sheet
    from src.analytics import by_category, by_year, top_charges
    ws2 = wb.create_sheet("By Category")
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 12
    cat_df = by_category(df)
    for col, h in enumerate(["Category", "Count"], 1):
        c = ws2.cell(row=1, column=col, value=h)
        c.fill = header_fill
        c.font = header_font
    for r, row in enumerate(cat_df.itertuples(), 2):
        ws2.cell(row=r, column=1, value=row.charge_category)
        ws2.cell(row=r, column=2, value=row.count)

    # Year trend sheet
    ws3 = wb.create_sheet("By Year")
    ws3.column_dimensions["A"].width = 10
    ws3.column_dimensions["B"].width = 12
    year_df = by_year(df)
    for col, h in enumerate(["Year", "Count"], 1):
        c = ws3.cell(row=1, column=col, value=h)
        c.fill = header_fill
        c.font = header_font
    for r, row in enumerate(year_df.itertuples(), 2):
        ws3.cell(row=r, column=1, value=row.year)
        ws3.cell(row=r, column=2, value=row.count)

    # Top charges sheet
    ws4 = wb.create_sheet("Top Charges")
    ws4.column_dimensions["A"].width = 40
    ws4.column_dimensions["B"].width = 12
    top_df = top_charges(df, 20)
    for col, h in enumerate(["Charge", "Count"], 1):
        c = ws4.cell(row=1, column=col, value=h)
        c.fill = header_fill
        c.font = header_font
    for r, row in enumerate(top_df.itertuples(), 2):
        ws4.cell(row=r, column=1, value=row.charge)
        ws4.cell(row=r, column=2, value=row.count)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

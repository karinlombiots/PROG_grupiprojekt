from pathlib import Path

import pandas as pd

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side

from shift_sorting import get_daily_shifts, separate_employees


# Töövihiku loomine ja vormindamine
def create_workbook(month):
    wb = Workbook()
    ws = wb.active

    ws.title = month

    # Month heading
    ws.merge_cells("A1:D1")
    ws["A1"] = month.upper()
    ws["A1"].font = Font(bold=True, size=11)
    ws["A1"].alignment = Alignment(horizontal="center")

    # Column headings
    ws.merge_cells("A2:B2")
    ws["A2"] = "Päev"

    ws["D2"] = "Kell"
    ws["F2"] = "Kell"
    ws["G2"] = "Öö"
    ws["H2"] = "Kell"

    ws.merge_cells("I2:J2")
    ws["I2"] = "Assisteerimine"

    ws.merge_cells("K2:L2")
    ws["K2"] = "Taga/eri"

    # Center the column headings
    for cell in ws[2]:
        cell.alignment = Alignment(horizontal="center")

    for cell in ["A1", "A2", "I2", "K2"]:
        ws[cell].alignment = Alignment(horizontal="center")

    return wb, ws


def write_day(ws, start_row, day, weekday, shifts):
    # Separate employees into their categories
    regular, compounding, other_special, night = separate_employees(shifts)

    # Clean up the weekday abbreviation
    weekday = str(weekday).strip().upper()[0]

    # Determine how many rows the day needs
    num_rows = max(1, (len(regular) + 1) // 2)

    # Write the day and date
    ws.cell(start_row, 1, weekday)
    ws.cell(start_row, 2, int(day))

    # Center weekday and date
    ws.cell(start_row, 1).alignment = Alignment(horizontal="center")
    ws.cell(start_row, 2).alignment = Alignment(horizontal="center")

    # Convert dictionaries into lists
    regular_list = list(regular.items())
    night_list = list(night.items())
    compounding_list = list(compounding.items())
    special_list = list(other_special.items())

    # Write employees into their respective columns
    for i in range(num_rows):
        row = start_row + i

        # Regular employees: two per row
        first = i * 2
        second = first + 1

        if first < len(regular_list):
            ws.cell(row, 3, regular_list[first][0])
            ws.cell(
                row, 4,
                regular_list[first][1].replace("--", "-").replace(".", ":")
            )

        if second < len(regular_list):
            ws.cell(row, 5, regular_list[second][0])
            ws.cell(
                row, 6,
                regular_list[second][1].replace("--", "-").replace(".", ":")
            )

        # Night shift
        if i < len(night_list):
            ws.cell(row, 7, night_list[i][0])
            ws.cell(
                row, 8,
                night_list[i][1].replace("--", "-").replace(".", ":")
            )

        # Compounding employees
        if i < len(compounding_list):
            ws.cell(row, 9, compounding_list[i][0])
            ws.cell(
                row, 10,
                compounding_list[i][1].replace("--", "-").replace(".", ":")
            )

        # Special employees
        if i < len(special_list):
            ws.cell(row, 11, special_list[i][0])
            ws.cell(
                row, 12,
                special_list[i][1].replace("--", "-").replace(".", ":")
            )

    # Return the starting row for the next day
    return start_row + num_rows


def format_day(ws, start_row, end_row):
    thin = Side(style="thin")

    for row in range(start_row, end_row + 1):
        for col in range(1, 13):
            cell = ws.cell(row, col)

            cell.border = Border(
                left=thin if col == 1 else Side(style=None),
                right=thin if col in (2, 4, 6, 8, 10, 12) else Side(style=None),
                top=thin if row == start_row else Side(style=None),
                bottom=thin if row == end_row else Side(style=None)
            )


def format_headers(ws):
    thin = Side(style="thin")
    no_side = Side(style=None)

    # Fix the border around the merged month heading
    ws.unmerge_cells("A1:D1")

    for col in range(1, 5):
        ws.cell(1, col).border = Border(
            left=thin if col == 1 else no_side,
            right=thin if col == 4 else no_side,
            top=thin,
            bottom=thin
        )

    ws.merge_cells("A1:D1")
    ws["A1"].alignment = Alignment(horizontal="center")

    # Borders around row 2
    for col in range(1, 13):
        cell = ws.cell(2, col)

        cell.border = Border(
            left=thin if col == 1 else no_side,
            right=thin if col in (2, 4, 6, 8, 10, 12) else no_side,
            top=thin,
            bottom=thin
        )

    # Heading alignment rules
    ws["G2"] = "ÖÖ"
    ws["G2"].alignment = Alignment(horizontal="left")

    for cell in ["D2", "F2", "H2"]:
        ws[cell].alignment = Alignment(horizontal="right")


def format_schedule(ws):
    ws.column_dimensions["A"].width = 3.30
    ws.column_dimensions["B"].width = 3.30

    for row in ws.iter_rows(min_row=3, max_col=12):
        for cell in row:
            if cell.column in (4, 6, 8, 10, 12):
                cell.alignment = Alignment(
                    horizontal="right", vertical="center"
                )
            elif cell.column in (3, 5, 7, 9, 11):
                cell.alignment = Alignment(
                    horizontal="left", vertical="center"
                )
            else:
                cell.alignment = Alignment(
                    horizontal="center", vertical="center"
                )


def generate_schedule(df, aasta, kuu):
    # Create the workbook
    wb, ws = create_workbook(kuu)

    # The schedule starts on row 3
    current_row = 3

    # Go through every day in the original spreadsheet
    for _, source_row in df.iterrows():
        day = source_row["KP"]
        weekday = source_row["NP"]

        # Skip empty rows
        if pd.isna(day):
            continue

        # Get all shifts for this day
        shifts = get_daily_shifts(df, day)

        if shifts is None:
            continue

        # Write the day's schedule
        start_row = current_row

        current_row = write_day(
            ws,
            current_row,
            day,
            weekday,
            shifts
        )

        format_day(ws, start_row, current_row - 1)

    format_headers(ws)
    format_schedule(ws)

    # Save the finished workbook
    faili_asukoht = Path(__file__).parent / f"Uus {aasta}_{kuu}.xlsx"
    wb.save(faili_asukoht)
    print(f"Graafik salvestatud: {faili_asukoht}")

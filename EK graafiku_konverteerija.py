import re
import pandas as pd
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side

erialatöötajad = ["Argon", "Neon", "Helium", "Xenon", "Carbon","Fluorine", "Radium", 
                  "Caesium", "Calcium","Tungsten", "Platinum", "Bismuth"]
valmistamine = ["Osmium", "Beryllium"]
abitöötajad = ["Lithium", "Selenium"]

def get_daily_shifts(df, day):
    daily_data = df[df["KP"] == day]

    if daily_data.empty:
        return None

    row = daily_data.iloc[0]

    shifts = {}

    shift_pattern = r"\d{1,2}(?:[.:]\d{2})?-{1,2}\d{1,2}(?:[.:]\d{2})?"

    # Töötajate nimede ja vahetuste kogumine
    for col in range(3, len(df.columns)):
        employee = str(df.columns[col]).strip()
        shift = row.iloc[col]

        # Kontrollime, kas vahetus on kehtiv ja vastab mustrile
        if pd.notna(shift) and re.fullmatch(
            shift_pattern, str(shift).strip()
        ):
            shifts[employee] = re.sub(r"-+", "-", str(shift).strip())

    # Asendaja veeru leidmine (seda alati ei ole)
    asendaja_col = next(
        (
            i for i, col in enumerate(df.columns)
            if str(col).strip().casefold() == "asendaja"
        ),
        None
    )

    # Asendaja vahetuste kogumine, kui asendaja veerg on olemas
    if asendaja_col is not None:
        substitute = row.iloc[asendaja_col]

        if pd.notna(substitute):
            match = re.fullmatch(
                rf"(.+?)\s+({shift_pattern})",
                str(substitute).strip()
            )

            if match:
                name = match.group(1).strip()
                shift = match.group(2).strip()
                shifts[name] = re.sub(r"-+", "-", shift)

    return shifts

# Vahetuste sorteerimine kellaaegade järgi
def shift_sort_key(item):
    employee, shift = item
    start, end = re.split(r"-+", str(shift).strip())

    # Konverteerib algus- ja lõppkellaaegade stringid minutiteks
    def to_minutes(time):
            time = time.replace(":", ".")
            parts = time.split(".")
            hours = int(parts[0])
            minutes = int(parts[1]) if len(parts) > 1 else 0
            return hours * 60 + minutes

    start_minutes = to_minutes(start)
    end_minutes = to_minutes(end)
    
    duration = end_minutes - start_minutes
    if duration < 0: # Öövahetuste jaoks
        duration += 24 * 60
    
    ends_at_24 = end.strip() in ("24", "00", "24.00", "00.00", "24:00", "00:00")
    
    return (ends_at_24, start_minutes, -duration) # -duration, et pikemad vahetused tuleksid enne lühemaid

# Öövahetuste eraldamine
def separate_night_shifts(shifts):

    daytime = {}
    night = {}

    for employee, shift in shifts.items():

        start = re.split(r"-+", str(shift).strip())[0]
        start = start.replace(":", ".")

        if start in ("22", "22.00"):
            night[employee] = shift
        else:
            daytime[employee] = shift

    return daytime, night

# Töötajate eraldamine kategooriatesse
def separate_employees(shifts):

    regular = {}
    compounding = {}
    other_special = {}

    for employee, shift in shifts.items():

        name = employee.strip()
        prefix = ""

        # Kontrollib R = tavaline, C = valmistamine
        if len(name) >= 2 and name[1].isspace():
            prefix = name[0].upper()
            if prefix in ("R", "C"):
                name = name[2:].strip()

        if prefix == "R":
            regular[name] = shift

        elif prefix == "C":
            compounding[name] = shift

        elif name in abitöötajad:
            other_special[name] = shift

        elif name in valmistamine:
            compounding[name] = shift

        else:
            regular[name] = shift

    # Eristab öövahetused teistest kategooriatest
    regular, regular_night = separate_night_shifts(regular)
    compounding, compounding_night = separate_night_shifts(compounding)
    other_special, other_special_night = separate_night_shifts(other_special)

    # Kombineerib öövahetused
    night = {
        **regular_night,
        **compounding_night,
        **other_special_night
    }

    # Sorteerib päevased vahetused kellaaegade järgi
    regular = dict(sorted(regular.items(), key=shift_sort_key))
    compounding = dict(sorted(compounding.items(), key=shift_sort_key))
    other_special = dict(sorted(other_special.items(), key=shift_sort_key))

    return regular, compounding, other_special, night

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
            ws.cell(row, 4, regular_list[first][1].replace("--", "-").replace(".", ":"))

        if second < len(regular_list):
            ws.cell(row, 5, regular_list[second][0])
            ws.cell(row, 6, regular_list[second][1].replace("--", "-").replace(".", ":"))

        # Night shift
        if i < len(night_list):
            ws.cell(row, 7, night_list[i][0])
            ws.cell(row, 8, night_list[i][1].replace("--", "-").replace(".", ":"))

        # Compounding employees
        if i < len(compounding_list):
            ws.cell(row, 9, compounding_list[i][0])
            ws.cell(row, 10, compounding_list[i][1].replace("--", "-").replace(".", ":"))

        # Special employees
        if i < len(special_list):
            ws.cell(row, 11, special_list[i][0])
            ws.cell(row, 12, special_list[i][1].replace("--", "-").replace(".", ":"))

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

    # Your heading alignment rules
    ws["G2"] = "ÖÖ"
    ws["G2"].alignment = Alignment(horizontal="left")

    for cell in ["D2", "F2", "H2"]:
        ws[cell].alignment = Alignment(horizontal="right")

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

def format_schedule(ws):

    ws.column_dimensions["A"].width = 3.30
    ws.column_dimensions["B"].width = 3.30

    for row in ws.iter_rows(min_row=3, max_col=12):
        for cell in row:
            if cell.column in (4, 6, 8, 10, 12):
                cell.alignment = Alignment(horizontal="right", vertical="center")
            elif cell.column in (3, 5, 7, 9, 11):
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="center", vertical="center")

graafik = input("Konverteeritav graafik: ") # Formaat: Detsember2025.xlsx
faili_asukoht = Path(__file__).parent / graafik
df = pd.read_excel(faili_asukoht)

kuu = input("Graafiku kuu: ")
aasta = input("Graafiku aasta: ")

generate_schedule(df, aasta, kuu)

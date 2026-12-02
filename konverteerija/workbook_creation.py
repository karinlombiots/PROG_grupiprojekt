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

    # Kuu
    ws.merge_cells("A1:D1")
    ws["A1"] = month.upper()
    ws["A1"].font = Font(bold=True, size=11)
    ws["A1"].alignment = Alignment(horizontal="center")

    # Veerupealkirjad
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

    # Joonda veerupealkirjad keskele
    for cell in ws[2]:
        cell.alignment = Alignment(horizontal="center")

    for cell in ["A1", "A2", "I2", "K2"]:
        ws[cell].alignment = Alignment(horizontal="center")

    return wb, ws


def write_day(ws, start_row, day, weekday, shifts):
    # Töötajate eraldamine kategooriate järgi
    regular, compounding, other_special, night = separate_employees(shifts)

    # Nädalapäeva lühendi korrastamine
    weekday = str(weekday).strip().upper()[0]

    # # Ühele reale mahub kaks tavatöötajat. Paaritu arvu korral läheb viimasele töötajale vaja eraldi rida. Iga päeva jaoks jätame vähemalt ühe rea.
    num_rows = max(1, (len(regular) + 1) // 2)

    # Nädalapäev ja kuupäev
    ws.cell(start_row, 1, weekday)
    ws.cell(start_row, 2, int(day))

    # Joonda nädalapäev ja kuupäev keskele
    ws.cell(start_row, 1).alignment = Alignment(horizontal="center")
    ws.cell(start_row, 2).alignment = Alignment(horizontal="center")

    # Iga järjendi element on paar (töötaja nimi, vahetuse kellaaeg). Järjendist saab töötaja andmed kätte indeksi järgi.
    regular_list = list(regular.items())
    night_list = list(night.items())
    compounding_list = list(compounding.items())
    special_list = list(other_special.items())

    # Kirjuta töötajate nimed vastavatesse veergudesse
    for i in range(num_rows):
        row = start_row + i

        # Tavatöötajad kahekaupa reale
        first = i * 2
        second = first + 1

        if first < len(regular_list):
            ws.cell(row, 3, regular_list[first][0])
            ws.cell(
                row, 4,
                regular_list[first][1].replace("--", "-").replace(".", ":") # Ühtlusta kellaaegade kirjapilt, näiteks 8.00--16.00 → 8:00-16:00
            )

        if second < len(regular_list):
            ws.cell(row, 5, regular_list[second][0])
            ws.cell(
                row, 6,
                regular_list[second][1].replace("--", "-").replace(".", ":")
            )

        # Öövahetus
        if i < len(night_list):
            ws.cell(row, 7, night_list[i][0])
            ws.cell(
                row, 8,
                night_list[i][1].replace("--", "-").replace(".", ":")
            )

        # Ravimivalmistajad
        if i < len(compounding_list):
            ws.cell(row, 9, compounding_list[i][0])
            ws.cell(
                row, 10,
                compounding_list[i][1].replace("--", "-").replace(".", ":")
            )

        # Erikategooria töötajad
        if i < len(special_list):
            ws.cell(row, 11, special_list[i][0])
            ws.cell(
                row, 12,
                special_list[i][1].replace("--", "-").replace(".", ":")
            )

    # Tagasta järgmise päeva esimese rea number
    return start_row + num_rows


def format_day(ws, start_row, end_row):
    # Lisa päeva ümber ääris ja eralda veerupaarid püstjoontega.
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

    # Paranda ühendatud kuu pealkirjalahtri ääris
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

    # Teise rea äärised
    for col in range(1, 13):
        cell = ws.cell(2, col)

        cell.border = Border(
            left=thin if col == 1 else no_side,
            right=thin if col in (2, 4, 6, 8, 10, 12) else no_side,
            top=thin,
            bottom=thin
        )

    # Pealkirjade joondamise reeglid
    ws["G2"] = "ÖÖ"
    ws["G2"].alignment = Alignment(horizontal="left")

    for cell in ["D2", "F2", "H2"]:
        ws[cell].alignment = Alignment(horizontal="right")


def format_schedule(ws):
    # Joonda nimed vasakule, kellaajad paremale ning nädalapäev ja kuupäev keskele.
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
    # Loo Exceli töövihik
    wb, ws = create_workbook(kuu)

    # Töögraafik algab kolmandalt realt
    current_row = 3

    # Käi algses tabelis kõik päevad läbi.
    for _, source_row in df.iterrows():
        day = source_row["KP"]
        weekday = source_row["NP"]

        # Jäta tühjad read vahele
        if pd.isna(day):
            continue

        # Leia kõik selle päeva töövahetused
        shifts = get_daily_shifts(df, day)

        if shifts is None:
            continue

        # Kirjuta päeva töögraafik tabelisse
        start_row = current_row

        current_row = write_day(
            ws,
            current_row,
            day,
            weekday,
            shifts
        )
        # Current_row näitab järgmise päeva algusrida. Praeguse päeva viimane rida on sellest ühe võrra eespool.
        format_day(ws, start_row, current_row - 1) 

    format_headers(ws)
    format_schedule(ws)

    # Salvesta valmis töövihik
    faili_asukoht = Path(__file__).parent / f"Uus {aasta}_{kuu}.xlsx"
    wb.save(faili_asukoht)
    print(f"Graafik salvestatud: {faili_asukoht}")

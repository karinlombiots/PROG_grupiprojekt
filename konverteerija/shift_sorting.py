import re
import pandas as pd


erialatöötajad = [
    "Argon", "Neon", "Helium", "Xenon", "Carbon", "Fluorine", "Radium",
    "Caesium", "Calcium", "Tungsten", "Platinum", "Bismuth"
]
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
    if duration < 0:  # Öövahetuste jaoks
        duration += 24 * 60

    ends_at_24 = end.strip() in (
        "24", "00", "24.00", "00.00", "24:00", "00:00"
    )

    return (ends_at_24, start_minutes, -duration)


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

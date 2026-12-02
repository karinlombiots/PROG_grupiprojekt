from pathlib import Path

import pandas as pd

from employee_query import employee_schedule
from workbook_creation import generate_schedule


# Loeme algse Exceli töögraafiku.
graafik = input("Konverteeritav graafik: ").strip()
faili_asukoht = Path(__file__).parent / graafik
df = pd.read_excel(faili_asukoht)

# Koostame ja salvestame uue töögraafiku.
kuu = input("Graafiku kuu: ").strip()
aasta = input("Graafiku aasta: ").strip()

generate_schedule(df, aasta, kuu)

# Küsime, kas kasutaja soovib töötaja töövahetusi vaadata.
vastus = input("\nKas soovid vaadata töötaja töövahetusi? (jah/ei): ")
vastus = vastus.strip().lower()

while vastus not in ("jah", "ei"):
    vastus = input("Palun sisesta jah või ei: ").strip().lower()

if vastus == "jah":
    while True:
        nimi = input("\nSisesta töötaja nimi (lõpetamiseks 0): ").strip()

        if nimi == "0":
            break

        schedule, total_hours = employee_schedule(df, nimi)

        if not schedule:
            print("Töötaja töövahetusi ei leitud.")
            continue

        print("\nTöötaja:", nimi)
        print("Periood:", kuu, aasta)
        print("-" * 40)

        for day, shift, hours in schedule:
            print(f"{day}. {kuu}: {shift} ({hours} h)")

        workdays = len({day for day, _, _ in schedule})

        print("-" * 40)
        print("Tööpäevi kokku:", workdays)
        print("Töötunde kokku:", round(total_hours, 2))

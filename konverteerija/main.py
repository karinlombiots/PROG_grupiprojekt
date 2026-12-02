import pandas as pd
from pathlib import Path

from workbook_creation import generate_schedule
from employee_query import employee_schedule


graafik = input("Konverteeritav graafik: ")
faili_asukoht = Path(__file__).parent / graafik
df = pd.read_excel(faili_asukoht)

kuu = input("Graafiku kuu: ")
aasta = input("Graafiku aasta: ")

generate_schedule(df, aasta, kuu)


# Töötajapõhine päring

while True:
    nimi = input("\nSisesta töötaja nimi (lõpetamiseks 0): ")

    if nimi == "0":
        break

    schedule, total_hours = employee_schedule(df, nimi)

    if len(schedule) == 0:
        print("Töötaja töövahetusi ei leitud.")

    else:
        print("\nTöötaja:", nimi)
        print("Periood:", kuu, aasta)
        print("-" * 40)

        for day, shift, hours in schedule:
            print(f"{day}. {kuu}: {shift} ({hours} h)")

        print("-" * 40)

        workdays = len(set(row[0] for row in schedule))

        print("Tööpäevi kokku:", workdays)
        print("Töötunde kokku:", round(total_hours, 2))

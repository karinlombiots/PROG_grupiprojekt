import pandas as pd
from pathlib import Path

from workbook_creation import generate_schedule


graafik = input("Konverteeritav graafik: ")  # Formaat: Detsember2025.xlsx
faili_asukoht = Path(__file__).parent / graafik
df = pd.read_excel(faili_asukoht)

kuu = input("Graafiku kuu: ")
aasta = input("Graafiku aasta: ")

generate_schedule(df, aasta, kuu)


import json
from pathlib import Path

folder = Path("data/processed")

print("\nF1 DATASET SCHEMA INSPECTION")
print("=" * 65)

for path in sorted(folder.glob("*.json")):
    print(f"\nDATASET: {path.name}")
    print("-" * 50)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("Total records:", len(data))

    if data:
        print("Columns:")
        for column in data[0].keys():
            print(" -", column)
    else:
        print("No records found.")

print("\nSCHEMA INSPECTION COMPLETED")


import ijson
from collections import Counter
from decimal import Decimal

file_path = "data/processed/intervals_2025.json"

columns = ["gap_to_leader", "interval"]

value_types = {
    column: Counter() for column in columns
}

unusual_values = {
    column: [] for column in columns
}

with open(file_path, "rb") as file:

    records = ijson.items(file, "item")

    for index, record in enumerate(records, start=1):

        for column in columns:

            value = record.get(column)

            value_types[column][
                type(value).__name__
            ] += 1

            if (
                value is not None
                and not isinstance(
                    value, (int, float, Decimal)
                )
                and len(unusual_values[column]) < 15
            ):

                unusual_values[column].append(
                    {
                        "record": index,
                        "value": value
                    }
                )

print("\nINTERVAL DATA TYPE INSPECTION")
print("=" * 50)

for column in columns:

    print(f"\n{column}")
    print("Value types:", dict(value_types[column]))

    print("Unusual values:")

    for item in unusual_values[column]:
        print(item)

import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

products = json.loads(sys.argv[1])
output = Path(sys.argv[2])

total = Decimal("0")

with output.open("w", newline="") as file:
    writer = csv.writer(file)

    writer.writerow([
        "Product",
        "Quantity",
        "Unit Price",
        "Revenue"
    ])

    for product in products:
        quantity = int(product["quantity"])
        price = Decimal(str(product["price"]))
        revenue = quantity * price

        total += revenue

        writer.writerow([
            product["name"],
            quantity,
            f"{price:.2f}",
            f"{revenue:.2f}"
        ])

    writer.writerow(["TOTAL", "", "", f"{total:.2f}"])

print(json.dumps({
    "total": f"{total:.2f}",
    "file": str(output)
}))
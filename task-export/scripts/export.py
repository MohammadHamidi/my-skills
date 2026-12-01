import csv
import json
import sys
from pathlib import Path

tasks = json.loads(
    Path(sys.argv[1]).read_text(encoding="utf-8")
)

output = Path(sys.argv[2])

fields = ["title", "owner", "deadline", "evidence"]

with output.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:
    writer = csv.DictWriter(file, fieldnames=fields)

    writer.writeheader()

    for task in tasks:
        row = {}

        for field in fields:
            value = task.get(field)
            if isinstance(value, str) and value.startswith(
                ("=", "+", "-", "@", "\t", "\r", "\n")
            ):
                value = "'" + value

            row[field] = value

        writer.writerow(row)

print(json.dumps({
    "success": True,
    "task_count": len(tasks),
    "file": str(output)
}))

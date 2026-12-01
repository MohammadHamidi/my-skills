import json
import sys
from pathlib import Path

tasks = json.loads(
    Path(sys.argv[1]).read_text(encoding="utf-8")
)

errors = []

if not isinstance(tasks, list):
    errors.append("Input must be an array.")
else:
    for index, task in enumerate(tasks):
        if not isinstance(task, dict):
            errors.append(f"Task {index}: must be an object.")
            continue

        for field in ["title", "evidence"]:
            value = task.get(field)

            if not isinstance(value, str) or not value.strip():
                errors.append(f"Task {index}: invalid {field}.")

        for field in ["owner", "deadline"]:
            if field not in task:
                errors.append(f"Task {index}: missing {field}.")
            elif task[field] is not None and not isinstance(task[field], str):
                errors.append(f"Task {index}: invalid {field}.")

result = {
    "valid": len(errors) == 0,
    "errors": errors
}

print(json.dumps(result, ensure_ascii=False))

if errors:
    sys.exit(1)

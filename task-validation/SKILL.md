---
name: task-validation
description: Validate the structure of extracted meeting tasks before export or processing.
---

# Task Validation

Validate meeting task JSON using `scripts/validate.py`.

## Procedure

1. Save the task array to a JSON file.
2. Run the provided Python validator with that file.
3. Read the actual validation result.
4. If invalid, correct structural errors.
5. Run validation again.
6. Continue only after validation succeeds.

Never invent missing information to pass validation.

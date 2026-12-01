---
name: task-export
description: Export validated meeting action items into a downloadable UTF-8 CSV file.
---

# Task Export

Generate CSV files from validated meeting task data.

## Procedure

1. Confirm that task validation has succeeded.
2. Use the validated task JSON file.
3. Run `scripts/export.py` with the input and output paths.
4. Verify that the output file exists.
5. Return the file through TrueForge's file download mechanism.

Do not export invalid task data.
Do not modify the extracted information.

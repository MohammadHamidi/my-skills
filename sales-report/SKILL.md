---
name: sales-report
description: Generate downloadable CSV sales reports from product quantities and unit prices.
---

# Sales Report

Use this skill when the user requests a sales
report or downloadable revenue spreadsheet.

## Procedure

1. Extract product names, quantities and prices.
2. Convert the extracted data into a JSON array.
3. Execute scripts/generate_report.py.
4. Save the CSV in the sandbox artifact directory.
5. Read the actual execution result.
6. Provide the generated file as a download.

## Input format

[
  {
    "name": "Product A",
    "quantity": 10,
    "price": "12.50"
  }
]

## Rules

- Always execute the provided Python script.
- Do not calculate revenue manually.
- Do not invent missing information.
- Use the actual sandbox output.
- Verify that the generated file exists.
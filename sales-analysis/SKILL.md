---
name: sales-analysis
description: Analyze sales data, calculate revenue and generate accurate sales reports using Python.
---

# Sales Analysis

Use this skill when the user requests sales calculations.

## Procedure

1. Extract the product name, quantity and unit price.
2. Execute scripts/analyze.py with quantity and unit price.
3. Read the actual Python execution result.
4. Present the result to the user.

## Rules

- Always use the provided Python script.
- Never calculate revenue manually.
- Never invent missing quantities or prices.
- Report monetary values with two decimal places.

## Example

python scripts/analyze.py 17 12.45

Expected result: 211.65
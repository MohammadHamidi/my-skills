---
name: meeting-task-extraction
description: Extract explicit action items, owners and deadlines from meeting transcripts.
---

# Meeting Task Extraction

Extract actionable tasks from meeting transcripts.

## Rules

- Extract only explicitly stated tasks.
- Never invent an owner or deadline.
- Use null when information is missing.
- Preserve the original language.
- Include the original supporting statement.
- Do not interpret suggestions as confirmed tasks.

## Output format

```json
[
  {
    "title": "Task description",
    "owner": "Person name",
    "deadline": null,
    "evidence": "Original statement"
  }
]
```

Return a valid JSON array.

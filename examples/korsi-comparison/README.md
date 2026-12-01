# Korsi task proposal comparison

The repository has native TrueForge skills for the Korsi agents in `korsi-api/deploy/trueforge/agents.yaml`. The catalog covers conversation, meeting preparation and live assistance, draft and recap, analysis planning and review, task and calendar proposals, decisions, operations, reporting, finance, archive, onboarding, ingest, context, identity, and email. The skills for separate modes of `meeting-agent` have their own folders. Existing tutorial skills are independent.

This example runs the completed-meeting task proposal flow. Each turn receives only `meeting_id: <uuid>`, following Korsi's job input. Both agents get the same model parameters, organization description and enabled MCP tool names. The current agent gets the source manifest's shared and task-specific instructions. The skills agent replaces the task instructions with a mounted Git-backed skill and enables the sandbox to read it. Both submit their output using `korsi_proposals_tasks_record`.

The loopback MCP servers represent the same fictional company and append to separate journals. They implement the proposal agent's read and save tool surface and provide a paginated transcript and a directory with two people named Ali. A second fixture contains no qualifying commitments. The fixture's save tool checks the record ID, proposal shape, unique IDs and directory membership. It does not exercise production identity, persistence, approval, or full date handling. Other Korsi domains use their own tools and are outside this executable example.

## Run locally

Requires Python 3.11 or newer, `mcp`, `pydantic`, and `PyYAML`, plus a running TrueForge instance with an available model and sandbox. Publish the Skill folders to a Git ref that the sandbox can fetch. Run these commands from the repository root, with the two servers running in separate terminals.

```bash
python3 -B examples/korsi-comparison/mock_mcp.py --port 8894 --journal /tmp/korsi-comparison/current.jsonl
python3 -B examples/korsi-comparison/mock_mcp.py --port 8895 --journal /tmp/korsi-comparison/skills.jsonl
```

```bash
python3 -B examples/korsi-comparison/run.py install --source /path/to/korsi-api/deploy/trueforge/agents.yaml
python3 -B examples/korsi-comparison/run.py start --case commitments
python3 -B examples/korsi-comparison/run.py check --case commitments
python3 -B examples/korsi-comparison/run.py start --case empty
python3 -B examples/korsi-comparison/run.py check --case empty
```

TrueForge must allow the loopback MCP URL in this test environment. If its normal instance blocks loopback, use a dedicated local instance with `OUTBOUND_URL_ALLOWED_HOSTS='["127.0.0.1"]'` and pass its URL with `--url` on all three commands. Keep the fixture instance bound to loopback. Its model and sandbox must be configured before installation.

If `check` reports a running turn, repeat the check when the turn completes. The evaluator checks every transcript window, the skills agent’s successful skill read, and saved proposal payloads. Its fixture score matches the source quote, assignee ID and anchored date. Compare the saved commitments with the transcript before treating a proposal as correct. The commitments fixture contains three expected actions: restore the analysis component selector, restore meeting sharing, and deliver the login-page design. The first two belong to Ali Rezaei and have no stated deadline. The third belongs to Sara Sadeghi and is due December 10, 2026.

The two agents also appear in the TrueForge Library as `korsi-task-current-mcp` and `korsi-task-skills-mcp`. Use a fresh chat for each run. Provide either `meeting_id: 00000000-0000-4000-8000-000000000101` or `meeting_id: 00000000-0000-4000-8000-000000000102` to both agents. The saved proposals appear in the local journals.

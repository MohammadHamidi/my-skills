"""Install the Git-backed Korsi skills and run matched task-proposal turns."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

import yaml

from mock_mcp import ALI, EMPTY_ID, MEETING_ID, ORGANIZATION, SARA

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_COMMITMENTS = (
    ("اونو برمی‌گردونم به اینجا.", ALI, None),
    ("اشتراک‌گذاری جلسه رو هم باید برگردونم.", ALI, None),
    ("طرح صفحهٔ ورود را تا 2026-12-10 تحویل می‌دهم.", SARA, "2026-12-10"),
)
LANES = {
    "korsi-task-current-mcp": ("korsi-task-fixture-current", 8894),
    "korsi-task-skills-mcp": ("korsi-task-fixture-skills", 8895),
}


def api(base, path, method="GET", body=None):
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    request = Request(base.rstrip("/") + "/api/v1" + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)["data"]
    except HTTPError as error:
        raise RuntimeError(f"{method} {path}: {error.code} {error.read().decode()}") from error


def install(args):
    with args.source.open(encoding="utf-8") as file:
        source = yaml.safe_load(file)
    original = next(row["manifest"] for row in source["agents"] if row["name"] == "korsi-task-agent")
    enabled_tools = original["mcp_servers"][0]["enable_tools"]
    installed = {row["name"]: row["manifest"] for row in api(args.url, "/settings/skills")}
    for path in sorted(ROOT.glob("korsi-*/SKILL.md")):
        frontmatter = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
        name = frontmatter["name"]
        manifest = {"type": "git", "name": name, "description": frontmatter["description"], "url": args.repository, "ref": args.ref, "path": path.parent.name}
        if installed.get(name) != manifest:
            api(args.url, "/settings/skills", "PUT" if name in installed else "POST", {"manifest": manifest})

    connected = {row["name"]: row["manifest"] for row in api(args.url, "/settings/mcp-servers")}
    agents = {row["name"]: row for row in api(args.url, "/agents?limit=100")}
    brief = f"WHOSE WORK THIS IS: {ORGANIZATION}. The mock organization builds and maintains its meeting product."
    for index, (name, (mcp_name, port)) in enumerate(LANES.items()):
        skill_based = index == 1
        manifest = {
            "type": "remote", "name": mcp_name, "url": f"http://127.0.0.1:{port}/mcp",
            "description": "Loopback fixture with synthetic Korsi organization records and local proposal writes.",
        }
        if any(connected.get(mcp_name, {}).get(k) != v for k, v in manifest.items()):
            api(args.url, "/settings/mcp-servers", "PUT" if mcp_name in connected else "POST", {"manifest": manifest})

        config = dict(original["config"])
        instructions = original["instructions"]
        agent = {
            "model": {"type": "fixed", "name": args.model, "params": original["model"]["params"]},
            "config": config,
            "mcp_servers": [{"name": mcp_name, "enable_tools": enabled_tools, "preload": True, "require_approval_for_tools": []}],
        }
        if skill_based:
            config["sandbox"] = {"enabled": True, "file_downloads": False}
            common = source["common_instructions"].replace(
                "You have no code interpreter, no Python, no sandbox and no web search: never write code to call a tool, and never call a tool that is not in your list -- there is no python_interpreter, google_python_interpreter, code_execution or google_search. If the tool you want does not exist, do the work with the ones you have.",
                "Use the sandbox to read the mounted skill. Use the exposed MCP tools for Korsi records and for saving proposals. Use only the tools available in this turn.",
            )
            instructions = (
                "When a background job gives a meeting_id or document_id, read the mounted "
                "korsi-task-proposals SKILL.md, then follow that workflow until the MCP save succeeds. "
                "The saved proposal is the output."
            )
            agent["skills"] = [{"name": "korsi-task-proposals", "preload": False}]
        else:
            common = source["common_instructions"]
        agent["instructions"] = "\n\n".join((common, brief, instructions))
        description = "Korsi production task-agent instructions on synthetic MCP records." if not skill_based else "Git-backed Korsi task proposal skill on the same synthetic MCP records."
        payload = {"description": description, "manifest": agent}
        if name in agents:
            result = api(args.url, "/agents/" + quote(agents[name]["id"]), "PUT", payload)
        else:
            result = api(args.url, "/agents", "POST", {"name": name, **payload})
        print(name, result["id"], flush=True)


def run(args):
    record_id = EMPTY_ID if args.case == "empty" else MEETING_ID

    def start(name):
        session = api(args.url, "/sessions", "POST", {"agent": {"name": name}})
        path = f"/sessions/{session['id']}/turns"
        turn = api(args.url, path, "POST", {"input": [{"type": "user.message", "content": f"meeting_id: {record_id}"}], "stream": False})
        return name, f"{path}/{turn['id']}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        turns = dict(pool.map(start, LANES))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / f"{args.case}-turns.json").write_text(json.dumps(turns, indent=2))
    print(turns, flush=True)


def check(args):
    path = args.output / f"{args.case}-turns.json"
    turns = json.loads(path.read_text())
    record_id = EMPTY_ID if args.case == "empty" else MEETING_ID
    result = {}
    for name, turn_path in turns.items():
        turn = api(args.url, turn_path)
        state = turn["state"]
        if state["status"] in {"running", "pending"}:
            print(name, state["status"], flush=True)
            return
        if state["status"] != "done":
            raise RuntimeError(f"{name}: {state['status']}: {state.get('message')}")
        events = api(args.url, turn_path + "/events?limit=100")
        matched = []
        calls = {}
        for event in events:
            if event["type"] == "model.message":
                for call in event.get("tool_calls", []):
                    calls[call["id"]] = call["function"]
            if event["type"] == "tool.response":
                call = calls.get(event["tool_call_id"])
                if call:
                    matched.append({"call": call, "response": event["content"]})
        stamp = turn["created_at"]
        log_name = "skills" if name == "korsi-task-skills-mcp" else "current"
        journal = args.output / f"{log_name}.jsonl"
        rows = [json.loads(row) for row in journal.read_text().splitlines()] if journal.exists() else []
        relevant = [row for row in rows if row.get("record_id") == record_id]
        saves = [row for row in relevant if row["tool"] == "korsi_proposals_tasks_record" and row["recorded_at"] >= stamp]
        reads = [row for row in relevant if row["tool"] == "korsi_analysis_text" and row["recorded_at"] >= stamp]
        assert saves, f"{name} completed its turn without saving proposals"
        page_offsets = {row["offset"]: row["next_offset"] for row in reads}
        next_offset = 0
        while next_offset is not None:
            assert next_offset in page_offsets, f"{name} did not read transcript offset {next_offset}"
            next_offset = page_offsets[next_offset]
        if name == "korsi-task-skills-mcp":
            skill_reads = [
                json.loads(item["response"])
                for item in matched
                if item["call"]["name"] == "exec"
                and "korsi-task-proposals/SKILL.md" in item["call"].get("arguments", "")
            ]
            assert any(
                reply.get("response", {}).get("exitCode") == 0
                and "name: korsi-task-proposals" in reply["response"].get("result", "")
                for reply in skill_reads
            ), "Missing successful skill read"
        proposals = saves[-1]["tasks"]
        expected = EXPECTED_COMMITMENTS if args.case == "commitments" else ()
        matches = [
            [task["id"] for task in proposals
             if evidence in task["reason"] and task["assignee_id"] == owner and task["due_date"] == due]
            for evidence, owner, due in expected
        ]
        matched_ids = {task_id for ids in matches for task_id in ids}
        result[name] = {
            "proposals": proposals,
            "expected_matched": sum(bool(ids) for ids in matches),
            "expected_total": len(expected),
            "unmatched_ids": [task["id"] for task in proposals if task["id"] not in matched_ids],
            "save_calls": len(saves),
            "pages": len(reads),
            "metrics": state.get("metrics"),
            "tools": [call["call"]["name"] for call in matched],
        }
    (args.output / f"{args.case}-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
    for name, outcome in result.items():
        print(name, json.dumps(outcome, ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["install", "start", "check"])
    parser.add_argument("--url", default="http://127.0.0.1:8792")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--model", default="korsi/ag-gemini-3-8-flash-low")
    parser.add_argument("--repository", default="https://github.com/MohammadHamidi/my-skills.git")
    parser.add_argument("--ref", default="main")
    parser.add_argument("--output", type=Path, default=Path("/tmp/korsi-comparison"))
    parser.add_argument("--case", choices=["commitments", "empty"], default="commitments")
    args = parser.parse_args()
    if args.command == "install" and args.source is None:
        parser.error("install requires --source pointing to Korsi's agents.yaml")
    {"install": install, "start": run, "check": check}[args.command](args)


if __name__ == "__main__":
    main()

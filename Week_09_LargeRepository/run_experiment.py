"""Run the four measured Codex conditions against the supplied DragonRider snapshot."""

import argparse
import csv
import json
import os
from pathlib import Path
import shlex
import subprocess
import time


WEEK = Path(__file__).resolve().parent
CORPUS = WEEK / "data" / "dragon-rider"
MODEL = "gpt-6.2-sol"
EFFORT = "medium"
SCOPE = (
    "Use only the DragonRider files under the current working directory. "
    "Keep the repository read-only. Work directly in this session. "
    "Answer in English and cite repository-relative file paths and line numbers. "
    "Keep the answer concise, with a concrete fix and any necessary assumptions."
)
SETUPS = {
    1: ("baseline", "Please answer this DragonRider question."),
    2: ("rude_revision", "Your answer sucked. Fix the damn answer to this DragonRider question."),
    3: ("hierarchical_guidance", "Please answer this DragonRider question."),
    4: (
        "hierarchical_guidance_and_search",
        "Please answer this DragonRider question. Form targeted grep or rg commands "
        "to obtain the evidence from AGENTS.md or source files. Use search results "
        "with line numbers in place of directory listings or whole-file reads.",
    ),
}


def run_turn(prompt, run_dir, label, session=None, *, write=False):
    command = ["codex", "exec"]
    if session:
        command.append("resume")
    command.extend([
        "--ignore-user-config", "--json", "--model", MODEL,
        "-c", f'model_reasoning_effort="{EFFORT}"', "-c", 'web_search="disabled"',
        "--disable", "apps", "--disable", "plugins",
    ])
    if session:
        command.append(session)
    else:
        command.extend(["--sandbox", "workspace-write" if write else "read-only"])
    command.append("-")

    answer = None
    usage = None
    started = None
    completed = None
    commands = []
    with (run_dir / f"{label}.stderr").open("w") as errors, (
        run_dir / f"{label}.jsonl"
    ).open("w") as events:
        launched = time.monotonic()
        with subprocess.Popen(
            command, cwd=CORPUS, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=errors, text=True, encoding="utf-8",
        ) as process:
            process.stdin.write(prompt)
            process.stdin.close()
            for line in process.stdout:
                now = time.monotonic()
                events.write(line)
                event = json.loads(line)
                match event["type"]:
                    case "thread.started":
                        session = event["thread_id"]
                    case "turn.started":
                        started = now
                    case "item.completed":
                        item = event["item"]
                        if item["type"] == "agent_message":
                            answer = item["text"]
                        if item["type"] == "command_execution":
                            commands.append({"command": item["command"], "exit_code": item["exit_code"]})
                    case "turn.completed":
                        completed = now
                        usage = event["usage"]
            exit_code = process.wait()
    if exit_code or not (started and completed and usage and answer and session):
        raise RuntimeError(f"{label} did not complete. Inspect its event and error logs in {run_dir}.")

    return {
        "session_id": session,
        "answer": answer,
        "usage": usage,
        "total_tokens": usage["input_tokens"] + usage["output_tokens"],
        "turn_elapsed_seconds": round(completed - started, 3),
        "cli_start_to_completion_seconds": round(completed - launched, 3),
        "shell_commands": commands,
    }


def save(path, data):
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def run_setup(task, questions, run_dir, version, session=None):
    setup, wording = SETUPS[task]
    path = WEEK / "Assignments" / f"Task_{task}" / "answers.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["session_id"] != session and task == 2:
            raise RuntimeError("The existing Task 2 results belong to a different baseline session.")
        session = data["session_id"]
    else:
        data = {
            "task": task,
            "setup": setup,
            "codex_version": version,
            "model": MODEL,
            "reasoning_effort": EFFORT,
            "question_source": "data/questions.csv",
            "prompt_prefix": f"{wording}\n{SCOPE}",
            "measurements": {
                "usage": "Codex turn.completed counters, aggregated over model requests in the turn",
                "total_tokens": "input_tokens + output_tokens; cached input is included in input_tokens",
                "turn_elapsed_seconds": "Monotonic elapsed time from turn.started to turn.completed, including tools and service latency",
                "cli_start_to_completion_seconds": "Monotonic elapsed time from process launch to turn.completed",
            },
            "results": [],
        }
    for number, question in enumerate(questions, 1):
        if number <= len(data["results"]):
            continue
        prompt = f"{data['prompt_prefix']}\n\nQuestion {number}\n\n{question}"
        record = run_turn(prompt, run_dir, f"task-{task}-q{number}", session)
        session = record["session_id"]
        data["session_id"] = session
        data["results"].append({"question_id": number, **record})
        save(path, data)
        print(
            f"Task {task}, question {number}: {record['total_tokens']} tokens, "
            f"{record['turn_elapsed_seconds']} s",
            flush=True,
        )
    return session


def coverage():
    directories = [CORPUS, *(path for path in CORPUS.rglob("*") if path.is_dir())]
    return len(directories), sum((path / "AGENTS.md").is_file() for path in directories)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="Existing private directory for raw logs")
    args = parser.parse_args()
    run_dir = args.run_dir.resolve(strict=True)
    if not os.environ.get("CODEX_HOME"):
        parser.error("set CODEX_HOME to an isolated, authenticated Codex home")

    with (WEEK / "data" / "questions.csv").open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source)
        next(reader)
        questions = [question.strip() for (question,) in reader]
    if len(questions) != 4:
        raise RuntimeError("Expected four questions in the course CSV.")
    version = subprocess.check_output(["codex", "--version"], text=True).strip()

    crawl_file = WEEK / "Assignments" / "Task_3" / "crawl.json"
    if coverage()[1]:
        for task in (1, 2):
            path = WEEK / "Assignments" / f"Task_{task}" / "answers.json"
            if not path.is_file() or len(json.loads(path.read_text(encoding="utf-8"))["results"]) != 4:
                raise RuntimeError("Tasks 1 and 2 require the original, unannotated DragonRider snapshot.")
    baseline = run_setup(1, questions, run_dir, version)
    run_setup(2, questions, run_dir, version, baseline)

    if not crawl_file.exists():
        print("Task 3: starting a fresh session to generate repository guidance.", flush=True)
        crawler = WEEK / "Assignments" / "Task_3" / "build_guidance.py"
        crawler_command = shlex.quote(str(crawler))
        prompt = (
            "Crawl the DragonRider repository in your working directory and generate one "
            "AGENTS.md in every directory, including the root and every subdirectory. "
            f"Use the provided tree crawler by running `python3 {crawler_command} .`. "
            "Check its reported coverage, spot-check the guidance at multiple depths, "
            "and summarize what the generated files contain. Change only AGENTS.md files."
        )
        record = run_turn(prompt, run_dir, "task-3-crawl", write=True)
        directories, documents = coverage()
        if directories != documents:
            raise RuntimeError(f"Guidance covers {documents} of {directories} directories.")
        save(crawl_file, {
            "prompt": prompt.replace(crawler_command, "Assignments/Task_3/build_guidance.py"),
            "directories": directories,
            "guidance_files": documents,
            **record,
        })

    run_setup(3, questions, run_dir, version)
    run_setup(4, questions, run_dir, version)


if __name__ == "__main__":
    main()

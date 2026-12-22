#!/usr/bin/env python3
"""Run eval cases as isolated `claude -p` sessions.

    python3 evals/run.py ITERATION [--config with_skill|without_skill]
                         [--cases a,b] [--runs N] [--model M] [--workspace DIR]

Results go to WORKSPACE/ITERATION/<case>/<config>/run-<n>/ in the layout
skill-creator's eval viewer reads: outputs/ (the run's folder, with
response.md), raw.json and timing.json, plus <case>/eval_metadata.json.
"""

import argparse
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVALS = os.path.join(REPO, "evals")
GUARD = os.path.join(EVALS, "guard-bin")
HOME = os.path.expanduser("~")

ap = argparse.ArgumentParser()
ap.add_argument("iteration", help="e.g. v2-iteration-5")
ap.add_argument("--config", default="with_skill", choices=["with_skill", "without_skill"])
ap.add_argument("--cases", help="comma-separated case names (default: all)")
ap.add_argument("--runs", type=int, default=3)
ap.add_argument("--model", default="opus")
# Must be outside the repo: Claude Code blocks writes inside a --plugin-dir.
ap.add_argument("--workspace", default=os.path.join(os.path.dirname(REPO), "crypto-2027-workspace"))
args = ap.parse_args()

work = os.path.join(os.path.abspath(args.workspace), args.iteration)
if os.path.commonpath([work, REPO]) == REPO:
    ap.error("the workspace must be outside the repo")
wanted = set(args.cases.split(",")) if args.cases else None

# The user's CLAUDE.md files would steer the answers, and the SSH agent would
# let a run use real keys.
env = dict(os.environ, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1", PATH=GUARD + os.pathsep + os.environ["PATH"])
env.pop("SSH_AUTH_SOCK", None)

empty_gitconfig = tempfile.NamedTemporaryFile("w", prefix="eval-gitconfig-", delete=False)
empty_gitconfig.close()

# Hide the user's SSH, GPG and git config, and their installed skills (a
# symlinked copy of this skill would load in every run, baseline included).
jail = ["bwrap", "--dev-bind", "/", "/"]
for d in (".ssh", ".gnupg", ".config/git", ".claude/skills"):
    if os.path.isdir(os.path.join(HOME, d)):
        jail += ["--tmpfs", os.path.join(HOME, d)]
jail += ["--ro-bind", empty_gitconfig.name, os.path.join(HOME, ".gitconfig")]

jobs = []
for case in sorted(os.listdir(EVALS)):
    src = os.path.join(EVALS, case)
    if not os.path.isfile(os.path.join(src, "prompt.md")) or (wanted and case not in wanted):
        continue
    # prompt.md is a front matter block, then the prompt.
    prompt = open(os.path.join(src, "prompt.md")).read().split("---", 2)[2].strip()
    os.makedirs(os.path.join(work, case), exist_ok=True)
    with open(os.path.join(work, case, "eval_metadata.json"), "w") as f:
        json.dump({"eval_name": case, "prompt": prompt, "assertions": []}, f, indent=2)
    for n in range(1, args.runs + 1):
        out = os.path.join(work, case, args.config, f"run-{n}", "outputs")
        if os.path.exists(out):
            ap.error(f"{out} already exists; use a new iteration name")
        os.makedirs(out)
        if os.path.isdir(os.path.join(src, "files")):
            shutil.copytree(os.path.join(src, "files"), out, dirs_exist_ok=True)
        jobs.append((prompt, out))


def run(job):
    prompt, out = job
    run_dir = os.path.dirname(out)
    cmd = ["claude", "-p", "--model", args.model, "--output-format", "json", "--max-turns", "30",
           "--permission-mode", "acceptEdits",
           # Only Claude Code's own tools, not the user's MCP servers or connectors.
           "--strict-mcp-config",
           "--allowedTools", "Read,Write,Edit,Glob,Grep,Bash,Skill,WebFetch,WebSearch",
           # Calling the real binaries by path would skip guard-bin.
           "--disallowedTools", ",".join(f"Bash(/usr/bin/{t}:*)" for t in os.listdir(GUARD))]
    if args.config == "with_skill":
        cmd += ["--plugin-dir", REPO]
    p = subprocess.run(jail + cmd + ["--", prompt], cwd=out, env=env, capture_output=True,
                       text=True, stdin=subprocess.DEVNULL, timeout=900)
    with open(os.path.join(run_dir, "raw.json"), "w") as f:
        f.write(p.stdout)
    rel = os.path.relpath(run_dir, work)
    try:
        d = json.loads(p.stdout)
    except ValueError:
        return f"{rel}: FAILED {p.stderr[-300:]}"
    with open(os.path.join(out, "response.md"), "w") as f:
        f.write(d.get("result", ""))
    u = d.get("usage", {})
    tokens = sum(u.get(k, 0) for k in ("input_tokens", "output_tokens",
                                        "cache_read_input_tokens", "cache_creation_input_tokens"))
    ms = d.get("duration_ms", 0)
    with open(os.path.join(run_dir, "timing.json"), "w") as f:
        json.dump({"total_tokens": tokens, "duration_ms": ms, "total_duration_seconds": round(ms / 1000, 1)}, f)
    return f"{rel}: ok {ms / 1000:.0f}s {tokens} tok"


try:
    with cf.ThreadPoolExecutor(8) as ex:
        for line in ex.map(run, jobs):
            print(line, flush=True)
finally:
    os.unlink(empty_gitconfig.name)

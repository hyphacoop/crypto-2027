# Working on this skill

## Changing the skill

- Every verdict comes from the sources in `skills/crypto-2027/references/sources/`.
  Don't add rankings of your own; a choice the sources don't cover gets no
  verdict.
- The skill gives good knowledge and minimal direction, and relies on the
  agent to write the code and guide the user. Add something only if it
  prevents a real mistake an expert would call out, or it comes from a
  source. Don't add a rule just to fix one eval's wording: that is
  overfitting, and the rules pile up until the skill gets worse.
- Facts that change, like distro package versions, don't go in the skill:
  the agent looks them up for the user's platform.

## Evals

Each folder in `evals/` is one case: `prompt.md` (front matter, then the
prompt), `expect.md` (what a good answer looks like) and optional `files/`
(copied into the run's folder). Keep one simple case per capability.

- Run evals only when the user asks: each run is a billed `claude -p` session.
- Run them with `evals/run.py`, never by starting `claude -p` yourself. It
  turns off the user's CLAUDE.md files and MCP servers, hides `~/.ssh`,
  `~/.gnupg`, git config and `~/.claude/skills`, unsets the SSH agent, and
  wraps the ssh tools (`evals/guard-bin/`) so a run can't connect anywhere or
  write keys outside its folder. It uses Opus (`--model` to change) and 3 runs per case.

  ```sh
  python3 evals/run.py v2-iteration-5 --cases go-server,go-client
  ```

  The workspace defaults to `../crypto-2027-workspace` and must be outside
  the repo. Use a new iteration name for each round.
- There are no automated graders. The user grades first, in skill-creator's
  viewer (`eval-viewer/generate_review.py <workspace>/<iteration>
  --skill-name crypto-2027 --previous-workspace <workspace>/<previous>`); their
  notes land in `<iteration>/feedback.json`. Grade against `expect.md` yourself
  only after that, or when the user asks you to.

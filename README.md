# crypto-2027

An agent skill that checks cryptographic algorithm choices against current
post-quantum guidance.

It judges *which* algorithms are used, not whether they're implemented correctly.

## Sources

Every verdict comes from three sources, condensed in the skill:

- The NSA's December 2026 advisory,
  [Immediate Actions to Push Toward PQC](https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF)
- Filippo Valsorda, [on the NSA advisory](https://words.filippo.io/nsa-advisory/)
- Filippo Valsorda, [Cryptographic Right Answers](https://words.filippo.io/right-answers/)

The NSA advisory wins on threats and stopgaps; Right Answers wins on what to
pick.

## Install

### With `npx skills` (recommended)

```sh
npx skills add hyphacoop/crypto-2027 -g
```

`-g` installs it for you in every project. Leave it out to install into the
current project only. Add `-a claude-code` to install for Claude Code alone.
See [vercel-labs/skills](https://github.com/vercel-labs/skills) for other
agents and options.

### Manually

Clone the repo and link the skill folder into your skills directory:

```sh
git clone https://github.com/hyphacoop/crypto-2027
mkdir -p ~/.claude/skills
ln -s "$PWD/crypto-2027/skills/crypto-2027" ~/.claude/skills/crypto-2027
```

Run `git pull` in the clone to update.

To share it with everyone working on a repo, copy the folder into that repo's
`.claude/skills/` instead (`cp -r crypto-2027/skills/crypto-2027 .claude/skills/`).

### In claude.ai

1. Download
   [crypto-2027.zip](https://github.com/hyphacoop/crypto-2027/releases/latest/download/crypto-2027.zip).
2. Make sure code execution and file creation are on, under
   Settings → Capabilities.
3. Go to [Customize → Skills](https://claude.ai/customize/skills), click **+**,
   then **Create skill** → **Upload a skill**, and choose the zip.

On Team and Enterprise plans you can then share it with colleagues or publish
it to your organization from the skill's menu.

## Use

The skill starts on its own when crypto comes up: writing code that picks an
algorithm, asking which one to use, or asking for a review. You can also call
it directly with `/crypto-2027`.

- **While coding**: a one-line note when code uses a Stopgap or Avoid choice.
- **Questions**: "What should I sign our update files with?"
- **Reviews**: "Review the crypto choices in app.py": a table of every choice
  with its verdict, then what to change.
- **SSH**: "Is my SSH setup post-quantum ready?" After a review it offers to
  walk you through moving your keys to ML-DSA without losing access to any
  server. It never changes your `~/.ssh` or a server without asking.

## Development

The `.claude-plugin/` wrapper lets you load the working copy for testing:

```sh
claude --plugin-dir .
```

`evals/` has one test prompt per capability, each with a note on what a good
answer looks like.

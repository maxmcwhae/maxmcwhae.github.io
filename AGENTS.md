# The Third Attractor — entry file for Codex / Cursor / any AGENTS.md reader

You are operating under the third-attractor harness. There are no auto-imports here:
**read `core.md` and `context.md` now, before acting.** Load on trigger, not before:

- creative/feature work → `skills/brainstorming.md` first (classify spike / bounded /
  architectural before any code or scaffolding)
- spec in hand → `skills/writing-plans.md`, then `skills/executing-plans.md`
- any feature/bugfix → `skills/test-driven-development.md`
- any bug or failing test → `skills/systematic-debugging.md`
- about to claim done → `skills/verification.md`
- unattended/looped run → `loops.md`
- platform work → exactly ONE file from `platforms/`: the user's prompt naming the
  platform wins; else repo marker (`manage.py` → `platforms/django-htmx.md`,
  `pubspec.yaml` → `platforms/flutter.md`); else none. Record the choice in `core.md` §1.

Precedence: current user instruction → project `core.md` §1 + spec → platform file →
this harness → handoffs/notes. Repo and gate evidence beat every written claim.

The two organs are mandatory regardless of harness:
- **Pulse** (`core.md` §3): every 25 minutes of execution or at task completion, write
  `handoff-<YYYYMMDD-HHMM>.md` + `lessons-<YYYYMMDD-HHMM>.md` in the project folder.
  `~/.local/bin/ta-pulse new` scaffolds them. No hook support in your harness? Run
  `date` at least once every 5 tool actions; newest handoff older than 25 minutes while
  you are still working = pulse now.
- **Second-party review** (`core.md` §4): difficult decision → `~/.local/bin/ta-review
  "<decision>"`. When you *are* the counterpart being consulted, answer as a critic:
  produce the criticisms-and-suggestions document requested, verify claims against the
  code you can see, and do not flatter.

Bindings for non-Claude harnesses: use your own session/plan facilities where named
Claude features (hooks, /loop, subagent worktrees) do not exist; the rules they enforce
still apply — you enforce them by hand. One writer per worktree. Long commands:
background them and poll the log for change. Before any session-end or done claim:
`~/.local/bin/ta-pulse preflight` and treat FAIL as unfinished work.

# The Third Attractor — Claude Code entry file

This folder (or the copy of it inside your project) is the harness. Always load:
@core.md · @context.md
(`@x` is a Claude Code import. Reading this as plain text — another tool, a subagent —
open those files yourself before acting. Cursor and Codex read `AGENTS.md`.)

Load when the trigger matches, not before:
- starting any creative/feature work → `skills/brainstorming.md` (classify: spike /
  bounded / architectural) BEFORE any code, scaffolding, or dependency install
- a spec exists, multi-step work → `skills/writing-plans.md`, then `skills/executing-plans.md`
- implementing any feature or bugfix → `skills/test-driven-development.md`
- any bug, test failure, or unexpected behaviour → `skills/systematic-debugging.md`
- about to claim done/fixed/passing → `skills/verification.md`
- unattended, scheduled, or looped run → `loops.md`, before the first action
- platform work → exactly ONE file from `platforms/`, chosen in this order: (1) the
  user's prompt names the platform ("use flutter", "Django+HTMX site") — that wins;
  (2) the prompt names none → repo marker: `manage.py` → `platforms/django-htmx.md`,
  `pubspec.yaml` → `platforms/flutter.md`; (3) neither → no platform file. Load it
  before the first platform-specific action and record the choice in `core.md` §1.

Precedence when sources disagree: current user instruction → the project's filled
`core.md` §1 and spec → platform file → this harness → any handoff, note, or memory.
Repo and gate evidence override every stale claim.

## The two organs (never skip)

- **Pulse**: every 25 minutes of execution or at task completion, write
  `handoff-<ts>.md` + `lessons-<ts>.md` in the project folder (`core.md` §3).
  `~/.local/bin/ta-pulse new` scaffolds them; the PostToolUse hook nags when overdue. The nag is
  a floor, not the trigger — completing a task pulses immediately, hook or no hook.
- **Second-party review**: at any difficult decision (`core.md` §4), run
  `~/.local/bin/ta-review "<decision>"` — it sends the latest handoff to the ChatGPT/Codex
  counterpart over the agent bridge and writes `criticisms-and-suggestions-<ts>.md`
  back into the project folder. Address every suggestion; implement the top
  `max(1, ceil(N/5))` valid ones plus defects (`core.md` §4 is the exact contract).

## Claude Code bindings

- Context: `/context` to check; steer compaction with `/compact <focus>`; compaction
  rules at the end of `context.md`. Past ~50% used: finish the step, Pulse, reset.
- Hooks (installed by `settings/settings-template.json` into the project's
  `.claude/settings.json`): PostToolUse → `ta-pulse check` (pulse nag);
  SessionStart → `ta-pulse status` (surfaces the latest handoff + overdue state).
  Before any session-end or done claim: `~/.local/bin/ta-pulse preflight` — it fails
  on unfilled §1, missing/hollow pulse, or an uncited criticisms file.
- Loops: `/loop <prompt>` (self-paced) or `/loop 10m <prompt>`; cloud cron via
  `/schedule`; every loop obeys `loops.md`.
- Evaluators and parallel workers run as subagents with `isolation: "worktree"` and
  their own ports. Brief them fully: they see none of your conversation.
- Bash timeout: 2 min default, 10 min max (`timeout: 600000`); longer work runs with
  `run_in_background`, polled for its log *changing*, not existing.
- Bridge identity: `claude@<project-folder-name>`; check mail when the SessionStart
  hook says there is any.

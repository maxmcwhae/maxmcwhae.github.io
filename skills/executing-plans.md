---
name: executing-plans
trigger: an approved implementation plan exists and execution begins
---

# Executing plans

Two modes; the plan's approval named one. Both end with a whole-branch review and the
evaluator pass from `core.md` §6 before any `passes` flips.

## Subagent-per-task (preferred where the harness has subagents)

For each task, in order:
1. Dispatch a fresh implementer subagent with: the plan header + global constraints,
   ONLY its task text, the interfaces block, the repo conventions, where it may write
   (its own worktree), and the return shape (diff summary · commands run with real
   output · what it could not verify).
2. Dispatch a fresh reviewer subagent with the task's acceptance criteria and the diff —
   never the implementer's reasoning or claims. Reviewer verdict gates the next task.
3. Apply the receiving-review discipline (`skills/verification.md`) to the verdict:
   verify criticisms against the code before acting on them.
Rejected work goes back to a fresh implementer with the reviewer's findings, not patched
by you in the orchestrator context. Two rejections on one task → stop, `ta-review` the
design of that task.

## Inline (no subagents, or human chose it)

Work the plan task-by-task in this session, exactly as written: every step, every test,
every commit, checkboxes ticked as you go. The plan is the authority — deviating from it
is a decision, recorded in the handoff, and if the deviation is architectural it goes
through second-party review first.

## Both modes

- One task in flight at a time; the Pulse clock keeps running (25 min → handoff+lessons).
- Blocked on a missing interface or a wrong assumption in the plan: stop the task, fix
  the plan (planner hat), then resume — never improvise around a plan defect silently.
- The plan's checkboxes are state: tick them in the file, commit the tick with the task.
- Plan finished ≠ project finished: run the full gate, then the independent evaluator
  re-runs every `steps` entry from `features.json` in its own worktree and writes
  `NEXT_FINDINGS.md`. Only that flips `passes`.

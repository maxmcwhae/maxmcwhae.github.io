---
name: writing-plans
trigger: a spec / features.json exists for multi-step work, before touching code
---

# Writing plans

Write for an engineer with zero context for this codebase and questionable taste:
skilled, but ignorant of the toolset, the domain, and good test design. Everything they
need is in the plan. DRY. YAGNI. TDD. Frequent commits. Save to
`docs/plans/<date>-<feature>.md`.

## Before tasks: file structure

Map which files are created/modified and each one's single responsibility — this locks
decomposition. Prefer small focused files; split by responsibility, not layer; follow
existing patterns in existing codebases.

## Task shape

A task is the smallest unit carrying its own test cycle and worth a fresh reviewer's
gate. Fold setup/config/docs into the task whose deliverable needs them; split only
where a reviewer could reject one task while approving its neighbour. Steps are one
action each (2–5 min): write the failing test → run it, see it fail → minimal
implementation → run it, see it pass → commit.

Every task carries:
- **Files**: exact paths created/modified/tested (`path:line` for modifications)
- **Interfaces**: consumes (exact signatures from earlier tasks) / produces (exact
  names and types later tasks rely on — implementers see only their own task)
- **Steps** with real content: actual test code, actual implementation sketch, the exact
  command and its expected output

## Plan header

Goal (one sentence) · architecture (2–3 sentences) · tech stack · spec path (the plan
argues from the spec; it travels with it) · **Global constraints** (version floors,
naming rules — copied verbatim from the spec, one line each) · **Review focus**: the ~5
input classes the spec implies but no task's tests exercise that are most likely to bite
a real user — then pin each one's test onto the task that owns the code.

## No placeholders — these are plan failures

"TBD" · "add appropriate error handling" · "write tests for the above" (without the
tests) · "similar to task N" (repeat the code) · steps that say what without how ·
references to names no task defines.

## Self-review, then handoff

Check spec coverage task-by-task, scan for placeholder patterns, check type/name
consistency across tasks, check the review-focus list has owners. Fix inline. Then hand
off: attended, the human reviews the plan and picks the execution mode; unattended, the
plan summary goes through `ta-review` before execution. Execution:
`skills/executing-plans.md` (subagent-per-task where the harness supports it, inline
otherwise).

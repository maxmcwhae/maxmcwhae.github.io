---
name: brainstorming
trigger: before ANY creative work — new features, components, behaviour changes, new projects — before code, scaffolding, or dependency installs
---

# Brainstorming — ideas into approved designs

The outcome is an understanding the second party (human, or bridge counterpart when
unattended) can recognise and correct, grounded in what they actually want.

## Classify first, out loud

Announce the path before the first question so it can be overridden. When in doubt,
heavier. Hidden complexity upgrades mid-task; nothing downgrades.

- **Spike**: a feasibility question. Present question + probe in 2–3 sentences → get an
  explicit yes (human; unattended: §4 review) → investigate cheaply → report a
  recommendation. Anything built stays labelled throwaway; keeping it is a new request,
  classified fresh.
- **Bounded**: a well-scoped change to a flow that already exists in this repo. Bounded
  measures the repo, not your familiarity — no existing flow, not bounded. Clarifying
  questions (one at a time, only the ones that matter) → short design in chat or the
  handoff: approach, files touched, how it is tested → explicit yes → implement under
  TDD. No plan document.
- **Architectural**: new projects, new subsystems, interfaces others depend on. Explore
  context → questions one at a time (purpose, constraints, success criteria) → 2–3
  approaches with trade-offs, recommendation first → design presented in sections, each
  confirmed → spec written to `docs/specs/<date>-<topic>.md` and converted to
  `features.json` (every item's `steps` executable by a fresh evaluator; prose is not a
  step) → spec self-review (placeholders? contradictions? two readings of any
  requirement? scope for one plan?) → approval gate → `skills/writing-plans.md`. Nothing
  else follows brainstorming on this path.

## The gate

No implementation action — code, scaffolding, dependency install, project creation —
until the selected path's approval happened. Approval of the idea is not approval of an
artifact that does not exist yet. Unattended: the design statement goes through
`ta-review` and its criticisms are folded in before code; irreversible choices still
stop for the human.

## Design pressure

- YAGNI ruthlessly: strike features from every approach; the best design is mostly "no".
- Units with one purpose and clean interfaces you can hold in context at once. Can a
  reader tell what a unit does without its internals? Can internals change without
  breaking consumers? If not, the boundaries need work.
- In existing code: follow existing patterns; fold in targeted improvements the work
  touches; no unrelated refactoring.
- A request describing several independent subsystems gets decomposed before detail
  questions — each sub-project gets its own spec → plan → build cycle.

## Red flags

| Thought | Reality |
|---|---|
| "Too simple to need a design" | The path decides the artifact's size; the approval is still the gate. |
| "I'll call it bounded and skip the spec" | Reaching for the label IS the doubt. Heavier path. |
| "I know this kind of app" | Familiarity ≠ bounded. New project = architectural. |
| "They approved the idea, so I can start" | They approved the stage that existed. Present the next one. |
| "It grew, but I'm almost done" | Hidden complexity upgrades the path. Stop and say so. |

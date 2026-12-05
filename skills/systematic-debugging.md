---
name: systematic-debugging
trigger: any bug, test failure, or unexpected behaviour — BEFORE proposing fixes
---

# Systematic debugging

A fix without a root cause is a bet. The phases are ordered; skipping one is how the
same bug ships twice.

## Phase 1 — Reproduce

Make it fail on demand, smallest input, quoted command + output. If you cannot
reproduce it you cannot verify any fix; say so and gather evidence instead of editing.

## Phase 2 — Locate

- Read the actual error, all of it, from the log file — not the paraphrase in your head.
- Trace the real flow end to end; state where reality diverged from expectation.
- Binary-search the space: git bisect across revisions, delete-half across inputs,
  instrument across layers. One hypothesis at a time, cheapest probe first, and record
  what each probe ruled out.
- The bug is where the evidence says, not where it would be convenient. A framework's
  default, a stale cache, or a second config file are suspects exactly because tests
  looked green.

## Phase 3 — Fix at the root

- Before editing a function, grep every caller: one guard in the shared function beats
  a guard in every caller.
- Fix the cause, not the symptom; a special-case patch on top of a wrong invariant is
  two bugs.
- Add the regression test FIRST, watch it fail on the unfixed code, then fix, then
  watch it pass (`skills/test-driven-development.md`).

## Phase 4 — Verify the fix is the fix

Revert the fix, run the regression test, see RED; restore byte-for-byte, see green;
run the fast gate. Then ask: where else does this same pattern live? Grep for siblings
before closing.

## Caps

Same failure 3 attempts → stop (after the 2nd, second-party review: describe symptom,
probes, ruled-out hypotheses — a fresh mind beats a rotted context). Two failed
corrections in one session → Pulse and reset; a confused context patches noise.

## Red flags

"Probably just X, let me change it and see" · fixing two hypotheses in one edit ·
"the test is flaky" without evidence · adding a sleep · catching the exception and
moving on · debugging by re-reading your own diff instead of running the program.

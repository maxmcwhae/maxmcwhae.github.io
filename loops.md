# loops.md — running the harness unattended

A loop discovers work, hands it to a fresh-context worker, verifies with something the
worker cannot talk past, persists, reschedules. A while-loop around an LLM with no
checker is still just a while-loop. Loaded only for unattended, scheduled, or looped
runs. Under this harness the loop gains a third leg: **the bridge counterpart stands in
for the absent human** at every `ask`-level decision (`core.md` §4).

## Anatomy — every loop declares seven fields (commit as `LOOP.md`)

TRIGGER (cron / event / previous turn) · SCOPE (where work comes from; what is never
touched) · ACTION (one item, one worktree, fresh context) · CHECK (who says no — never
the worker; evaluator verdict, plus second-party review for `ask`-level calls) ·
PERSIST (branch/PR, state row, handoff) · STOP (success, attempt cap, no-progress,
budget, capability, work-exhausted) · REPORT (run-log line; what reaches a human).
A loop missing a field is a run you will do by hand again.

## The five moves

1. **Discovery** — the loop finds work from real sources (`features.json`,
   `NEXT_FINDINGS.md`, CI, issues, git log) via triage that writes a state table first.
   Each turn's prompt is built from that state, never replayed. "I thought of something"
   is not a source.
2. **Handoff** — one item → one worktree → one worker with a fresh context reading only
   the harness files, the latest handoff, and its item.
3. **Verification** — evaluator in its own disposable worktree, full write inside it and
   none outside: runs the gate, drives the app, reverts fixes to watch tests go red,
   tampers with config to watch the gate fail. Verdict per item
   `CONFIRMED | PARTIAL | REJECT` + command + output, then `OVERALL:`. The worker's own
   "done" is the least reliable signal in the system.
4. **Persistence** — branch/PR + state row (written atomically, after the verdict, by
   the orchestrator) + Pulse. The 25-minute pulse clock keeps running inside loops; a
   turn that ends without a fresh handoff is flagged.
5. **Scheduling** — cron, event, or self-paced. Self-paced means: ~5-minute intervals
   while the last turn changed something; ≥30 minutes after two consecutive
   `no-change-needed` turns; after the third, write "waiting on X" to the handoff and
   stop.

## Stops and budgets — configured before the first run

- Attempt cap per item: 3 (`core.md` §7) — second-party review after the 2nd failure,
  escalate with the attempt log after the 3rd.
- No-progress, mechanically: same item, unchanged worker revision or unchanged failure
  fingerprint over two attempts → stop.
- Budget: per-run tokens, daily tokens, wall-clock, max iterations — enforced by the
  wrapper or scheduler, never only the prompt. Spend written to `.ta/spend`; read first
  every turn; at 80% of daily cap the loop is report-only.
- Capability: needs credentials, a product decision, or an ungrated action → handoff
  blocked section, stop. The bridge counterpart may advise; it may never *grant*.
- Work-exhausted: no `passes:false` left → full gate, `ta-pulse preflight`, final
  Pulse, second-party review of "done", stop.
- Outcomes are distinct: `completed | no-change-needed | blocked | failed`. No commit
  AND no handoff → flagged, never silently retried.
- Kill switch: one file (`.ta/pause-all`) checked by the orchestrator before every turn
  and the worker before every action.

## Guardrails — mechanisms, not sentences

The scaffold ships these as contracts; the enforcing wrapper (denylist hook, budget
file, pause check, verdict importer) is built per project **before the first unattended
run**. Until it exists, the loop's readiness is L0/L1 — report-only — whatever the
prose says.

- Autonomy is the profile in `core.md` §1; default `ask`; merge to main is `no` until
  the loop has 5 clean runs.
- Denylist gate the worker cannot modify: fail on staged paths matching do-not-touch,
  and on >10 files per change.
- Test/CI diffs are a separate work class: the fix loop rejects its own diffs touching
  tests or CI; they go through the evaluator with the revert-and-watch-red check. Watch
  the quiet variants: deleting the test file, removing the slow feature.
- Before automating a retry, make the action safe to run twice; if you cannot, escalate
  instead.
- One writer per worktree; two loops on one repo = two worktrees + two branch prefixes.
  Add parallelism last. Incident: pause all → revert → tighten the verifier → resume one.

## Run log

Orchestrator appends one JSON line per run to `run-log.jsonl`:
`{"run_id","loop","started","duration_s","base_rev","result_rev","item","attempt",
"verdict","evidence","tokens","outcome"}`. Derive intervention rate, checker catch rate
(0 → there is no check), cost per merged change, escalations older than 24h. Per-step
reliability compounds: 95% over 20 steps is ~36%.

## Evaluator prompt (fresh context, own disposable worktree)

```
ROLE: adversarial reviewer in your own disposable worktree. ASSUME it is broken.
Full write and destructive permission INSIDE the worktree, none outside.
Revert each claimed fix and confirm its test goes red; restore byte-for-byte.
Tamper with config and confirm the gate fails. Probe inputs the tests ignored.
Diff touches tests or CI config? REJECT. Fix nothing.
VERDICT per item: CONFIRMED | PARTIAL | REJECT, each with command + output.
Then OVERALL: PASS|REJECT. Write NEXT_FINDINGS.md.
```

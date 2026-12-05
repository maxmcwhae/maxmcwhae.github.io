# context.md — what to load, when

Keep context small and high-signal. Load the smallest **complete** unit needed to act
safely: instructions, contracts and schemas whole; implementations and logs sliced
around located evidence. "Smallest" never overrides "complete".

## Four places information can live

- **Up front** (always loaded): `core.md`, this file, the entry file. Under 200 lines each.
- **Just in time**: everything else. Grep, then read the range. Source, data and logs
  over ~300 lines: locate first, read that range — the single threshold.
- **On disk**: anything that must survive a reset — handoffs, lessons, `features.json`,
  `NEXT_FINDINGS.md`, criticisms files, git.
- **Delegated**: work whose intermediate output you never need. You get the conclusion.

Before loading anything: will I need the content, or only the conclusion? Conclusion →
grep or delegate. Content → the range, not the file. Keep identifiers (`path:line`,
commands, URLs), not contents.

## Loading rules

- Session start reads: the entry file, `core.md`, this file, the §1-selected platform
  file, then the state `core.md` §7 lists. Nothing else until a step needs it.
- A skill, once loaded, cannot be unloaded — so load one at a time, on trigger. A
  TRIGGERED skill is read whole and followed; grepping it for one answer is not
  following it. Grep-for-one-answer applies only to reference material (platform
  files, large docs) consulted outside their trigger.
- Tool output: redirect (`cmd > out.log 2>&1`), keep command + exit code, grep the log.
  Quote the failing lines and the final summary into the session, plus the log path —
  never the whole file. The excerpt must be lossless for the failure. No output before
  the timeout is a finding (infinite loop looks exactly like this), not a broken harness.
- Do not re-read an unchanged file — and a formatter, generator, or another session
  counts as change: after any of those, re-read the region before editing by string.

## Writing down

The Pulse (`core.md` §3) is the write-side of context engineering: handoffs hold state,
lessons hold what code and git cannot record. Rules for both:
- Every line is a claim; run the command that would falsify it before writing it. Never
  carry a sentence forward unverified — prose drifts from the artifact faster than code.
- Volatile facts carry provenance: `observed <cmd> @ <commit>` · `inferred` · `unverified`.
- Do not write what the repo already records (layout, dependencies, past fixes). Durable
  rationale the code cannot reconstruct — invariants, rejected alternatives, what is
  deliberately not built — goes in the handoff's decisions section.

## Delegating

- Delegate when a search would flood context, a phase is separable, work fans out, or
  you need an independent check. Two kinds: *compression* delegates (explorers,
  summarisers) may receive your conclusions; *independence* delegates (evaluator,
  reviewer, the bridge counterpart) must not — they get criteria and artifact, never
  your reasoning or your claim of what passes.
- Brief with a fixed shape: goal · constraints it cannot infer · files it must read ·
  where it may write (its own worktree, never yours) · your ports and resources · the
  return shape (answer · `path:line` refs · commands run with real output · unknowns ·
  under 2k tokens). A conclusion without the command that produced it is not evidence.
- Budget a mechanical verification for every delegate result. Fan-out buys throughput,
  not correctness.

## Compaction and reset

- New task → new session, after a Pulse. Prefer reset over compaction.
- Check the context report after any single tool output over ~2k tokens and after every
  5 file reads; past 50% used: finish the current step, Pulse, reset. Never start a new
  task in a context more than half spent.
- Subjective triggers — repeating a mistake, forgetting a constraint, an urge to wrap up
  early — are context rot, not task signals: Pulse and reset.
- After any compaction or reset, trust nothing: re-read the latest handoff, `git status`,
  fast gate.

## Budgets (review thresholds, not laws)

Instruction file 200 lines · skill 300 lines · platform file 350 lines · delegate
summary 2k tokens · handoff 100 lines · lessons series synthesised at 5 files ·
read-by-range above ~300 lines.

## Summary instructions

When summarizing or compacting this conversation, always preserve: the current task
objective and acceptance criteria; the path classification; file paths read or modified;
gate results and error messages; decisions made and why; pending second-party reviews;
time of the last Pulse; the exact next step. Discard raw tool output and abandoned
attempts.

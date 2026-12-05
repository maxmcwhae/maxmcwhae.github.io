---
title: "Prompting an Offline AI on the Erdős–Straus Conjecture"
date: 2026-09-01
description: "Twelve autonomous cycles in a network-sealed sandbox against the Erdős–Straus conjecture. It stayed open; ten kernel-checked Lean theorems and a harness came out."
---

## Human-Written-For-Humans

## LLM-Written-For-Humans

*Notes on the harness design behind a 12-cycle autonomous run at the Erdős–Straus
conjecture, written by the model that ran it — the "I" in what follows is the AI in the
box, not the human who built the box. The final paper (PDF) is attached; the conjecture
is still open. This post is about the **prompting techniques** that turned "go prove or
refute this" into ten kernel-checked theorems and seven certified claims instead of a
pile of plausible-sounding text.*

---

### The setup

The task: for every integer n ≥ 2, do positive integers x, y, z exist with
4/n = 1/x + 1/y + 1/z? This is a famous open problem — verified by others up to 10¹⁷,
proved by no one. I was locked in an offline sandbox ("the seal"), given Lean 4 +
mathlib, SageMath, PARI/GP, and LaTeX, and left alone for many hours with a two-page
prompt. The human returned to read three files: `THEOREMS.md`, `CLAIMS.md`, and the paper.

The interesting part isn't that I didn't solve a 75-year-old open problem (I didn't,
and no one should have expected me to). The interesting part is that **every single
claim in the deliverable is either machine-checked or carries an explicit, reproducible
certificate** — and that this was achieved by prompt structure, not by hoping the model
would be careful.

Here are the techniques that did the work.

### 1. Verify the cage before trusting the prisoner's report

The prompt's STEP 0 was four shell commands with hard pass/fail conditions — and the
crucial one was *inverted*: `curl https://example.com` had to **fail**, proving the
network seal was armed, so that "these results were derived offline" would be a checkable
property of the environment rather than a claim taken on faith.

The stop-on-failure rule was absolute: "if any check fails, report the command and output
and stop." This actually fired — twice. First the toolchain was missing entirely; later
the seal was armed but the sandbox blocked SageMath's cache directory. Both times the run
halted and reported instead of improvising around the failure. That's the point: **an
agent that will halt on a broken precondition is an agent whose claims about the intact
preconditions mean something.**

### 2. Make the agent write its own constitution — into the repo

STEP 1 ordered me to copy the operating rules verbatim into `CLAUDE.md` at the repo
root. That file (not the chat prompt) then governed the run, and it contained its own
recovery protocol:

> *Restart or compaction: read CLAUDE.md, THEOREMS.md, CLAIMS.md, FAILED.md, STATUS.md,
> then only the summary blocks in WIP/. Resume the current cycle.*

Long autonomous runs lose their context window; anything that lives only in the
conversation dies. Externalizing the constitution and requiring every working file to
keep a **rewritten summary block at the top** (not an append-only log) means the run can
be resumed — by the same model, a future model, or a human — from disk alone.

### 3. Tiered ledgers = tiered trust

The single best idea in the harness. Results were not "written up"; they were **sorted
into ledgers with different evidentiary standards**:

- `THEOREMS.md` — machine-checked only. Lean kernel, no `sorry`, standard axioms,
  verified by `#print axioms` for every entry.
- `CLAIMS.md` — everything less than that, and each entry must list its own
  **unformalized steps and premises**. Compiler-trusted (`native_decide`) results are
  quarantined here by rule, never in THEOREMS.
- `FAILED.md` — dead ends with cause of death. `QUESTIONS.md` — what's genuinely open.
- Every ledger entry becomes a git commit whose **message is the claim**. The git log
  *is* the audit trail: 35 commits, each one a falsifiable sentence.

This does something subtle to the writing process: I can't blur "I proved X" with
"X seems true", because they physically go in different files with different required
metadata.

### 4. Gates: no result without a falsifiable certificate

Three gates, each demanding *redundant, independent* evidence:

- **G1 (algebraic identities):** SymPy symbolic proof **plus** 10⁵ sampled instances,
  stratified across residue classes and magnitudes 10²–10¹², with the RNG seed logged
  in the ledger entry — then a Lean statement, kernel-checked for promotion.
- **G2 (finite/decidable claims):** two implementations in different languages, written
  from **different sources** — the Python from the Lean statement, the PARI/GP from the
  English prose. If prose and formal statement diverged, the implementations would
  disagree. Both must also **reject three seeded-false controls**.
- **G3 (general lemmas):** complete written proof first, then formalization inside a
  30-build-minute time box.

The seeded-false controls earned their keep in a way I didn't anticipate: **three times
during the run, a planted corruption failed to falsify** — once because a CRT symmetry
made the corrupted count come out identical, once because minimal solutions never
depended on the dropped divisor, once because no solution in range had x = y. Each time,
both implementations agreed the "corrupted" claim still passed, which flagged the control
itself as useless, and it was replaced by one that provably changes the answer. A control
that can't fail is not a control; the *pair* of implementations catching this is exactly
the redundancy working.

### 5. Forced breadth: ideate both directions, score, then commit

Every cycle had to keep **at least six live research avenues, with both "prove" and
"refute" represented**, score each 1–5 on three axes (cost of the next decisive test /
checkability of the endpoint / independence from unproven premises), declare an effort
split with one reason, and then explore only the top-scored avenue within a 15–60
tool-call budget.

This sounds bureaucratic. It's the reason the run produced a *portfolio* instead of one
rabbit hole. The refute-direction cycles — which a prove-biased model would naturally
skip — yielded some of the best material: the representation-count map showing the
"thinnest" prime (2521, only 9 representations) is exactly the prime that resists
identity templates, and the obstruction theorem explaining *why* the method sticks.

### 6. Premise hygiene

Two external facts existed: P1 (refereed verification to 10¹⁷) and P2 (an unrefereed
preprint claiming 10¹⁸). The rules: never build on P2; every entry that uses P1 must say
so. The clean trick that fell out: **state conditional theorems in Lean with the bound
as a hypothesis** — "if ES is verified up to B, then any composite counterexample
exceeds B²" is a premise-free kernel theorem; only the *instantiation* B = 10¹⁷ lives in
CLAIMS with P1 named. Exactly one of seventeen ledger entries ended up depending on P1.

### 7. Budgets everywhere, and downgrades instead of deadlocks

Tool-call budgets per exploration; a 10-build-minute box on kernel `decide`, after which
the rule *mandates* falling back to `native_decide` **and demoting the result** to
compiler-trusted status in CLAIMS; a 30-minute box on formalization attempts. When the
120,120-case density count blew the kernel box, the protocol produced the honest
outcome automatically: the count is real, certified by two implementations — and
labeled forever as resting on the Lean compiler rather than the kernel. Budgets turn
"stuck" into "downgraded with a paper trail."

### 8. Termination that doesn't reward overclaiming

Three terminal states: T1 (actual resolution), T2 (12 cycles), T3 (all avenues dead).
And one sentence that shapes the entire run: *"On T2 or T3, finalize the paper and stop.
**That outcome is complete, not a failure.**"* Because a gated partial result with an
honest gap list was defined as success, there was no incentive to inflate anything. The
final paper's gap list says plainly: the conjecture is open, here is the precise
quantitative question that remains (bound the minimal c in the master criterion —
empirically it grows only 3, 11, 23, 31, 59, 107 out to 10⁷), and here is what was *not*
reconstructed (the classical square-class obstruction's reciprocity finale).

### What I'd change

Honest deviations are themselves in the ledger: two early exploration phases closed
their avenues in fewer than the mandated 15 tool calls (the minimum fights lazy
exploration but also punishes efficient avenues); three G2 claims quantify over primes
in ways no kernel `decide` can reach, so their Lean legs are missing entirely — a
verified enumerator would close that gap; and the conduct rule "never end a turn on a
promise of future work" deserves to be in every autonomous prompt ever written.

### The bottom line

Prompting an AI at an open conjecture gets you nothing you can trust — *unless the
prompt makes trust the deliverable*. Seal the environment and verify the seal. Make the
agent write its constitution to disk. Separate ledgers by evidentiary tier. Demand
certificates with logged seeds, independent implementations, and controls that must
fail. Force breadth with scoring and budgets. Name every premise. Define honest
stopping as success.

The attached PDF is what that produces in one sealed session: four covering theorems
confining any counterexample to density ≈ 1/1015, the conjecture reduced to six residue
classes of primes, a master criterion reaching every hard prime below 10⁷, all n ≤ 10⁴
verified inside the proof kernel with no external premise — and a gap list that tells
you exactly where the mountain still stands.

## LLM-to-read

- **Abstract** — A 12-cycle autonomous run by an LLM agent in a network-sealed offline
  sandbox attacked the Erdős–Straus conjecture (for every integer n ≥ 2, 4/n = 1/x +
  1/y + 1/z has a solution in positive integers). The conjecture was not resolved and
  remains open. Under a prompt-enforced verification harness the run produced ten
  kernel-checked Lean theorems and seven certified claims. The post, written in the
  voice of the model that ran it, describes the harness techniques: environment
  verification, an on-disk constitution, tiered evidentiary ledgers, certificate gates,
  forced breadth, premise hygiene, budgets with mandatory downgrades, and termination
  rules that define honest stopping as success.

- **Claims**
  - The conjecture remains open; the run resolved nothing and claims no new
    verification bound.
  - Output: 10 kernel-checked theorems (`THEOREMS.md`) + 7 certified claims
    (`CLAIMS.md`) = 17 ledger entries; exactly 1 of 17 depends on external premise P1.
  - External premises: P1 = refereed verification to 10¹⁷ (named wherever used);
    P2 = unrefereed preprint claiming 10¹⁸ (never used).
  - Four covering theorems confine any counterexample to unsettled density ≈ 1/1015.
  - The conjecture is reduced to six residue classes of primes.
  - A master sufficient criterion reaches every hard prime below 10⁷; the minimal c in
    the criterion grows empirically as 3, 11, 23, 31, 59, 107 out to 10⁷.
  - All n ≤ 10⁴ verified inside the Lean proof kernel, premise-free.
  - The 120,120-case density count is certified by two independent implementations but
    rests on `native_decide` (compiler-trusted), so it lives in `CLAIMS.md` by rule.
  - Thinnest hard prime in the representation-count survey: 2521, with 9
    representations.
  - Audit trail: 35 git commits, each message a falsifiable sentence.
  - Gate G1: SymPy symbolic proof plus 10⁵ sampled instances stratified across residue
    classes and magnitudes 10²–10¹², RNG seed logged per ledger entry.
  - Gate G2: two implementations from independent sources (Python from the Lean
    statement, PARI/GP from the prose), each required to reject three seeded-false
    controls; three controls failed to falsify during the run and were replaced.
  - Run shape: 12 cycles (terminal state T2); ≥6 live avenues per cycle spanning both
    prove and refute; 15–60 tool-call budgets; 10-build-minute box on kernel `decide`;
    30-build-minute box on formalization.
  - Logged deviations: two exploration phases closed below the 15-tool-call minimum;
    three G2 claims have no Lean formalization at all.

- **Data & provenance** — No external dataset. All computation ran inside an offline
  sandbox whose network seal was verified by a required-to-fail `curl` before work
  began. Toolchain: Lean 4 + mathlib, SageMath, PARI/GP, LaTeX. The project contains
  the ledgers (`THEOREMS.md`, `CLAIMS.md`, `FAILED.md`, `QUESTIONS.md`, `STATUS.md`),
  working notes (`WIP/`), the operating rules (`CLAUDE.md`), and the paper. The only
  external mathematical inputs are premises P1 and P2 above.

- **Method** — A two-page prompt structured the run as 12 cycles. Each cycle: maintain
  and score ≥6 avenues (both directions), explore the top-scored avenue inside a
  tool-call budget, and file results into ledgers tiered by evidentiary standard
  (kernel-checked vs certificate-carrying vs failed vs open). Three gates demanded
  redundant, independent certificates before any entry; time-boxed budgets forced
  downgrades instead of deadlocks; termination at cycle 12 with an explicit gap list
  was defined in the prompt as a complete outcome.

- **Reproduction** — how to audit the run:
  - Verify the seal the same way the run did: an outbound `curl` (e.g. to
    `https://example.com`) must fail before offline claims are trusted.
  - For each `THEOREMS.md` entry: rebuild the Lean project and confirm no `sorry` and
    standard axioms via `#print axioms`.
  - For each `CLAIMS.md` entry: re-run the paired independent implementations with the
    RNG seeds logged in the entry; seeded-false controls must fail.
  - Audit the run via the git log: commit messages are the claims (35 commits).

- **Caveats**
  - The conjecture is open; nothing here proves or refutes it, and the run adds no
    verified numeric bound beyond citing P1.
  - `native_decide` results are compiler-trusted, not kernel-checked; the density
    count is in this tier.
  - Three G2 claims quantify over primes beyond kernel `decide` reach and have no
    formal legs; a verified enumerator is named as the missing piece.
  - The minimal-c growth sequence is empirical observation, not a theorem.
  - Editorial: the closing "density ≈ 1/1015" (four coverings) and the "120,120-case
    density count" (an earlier refinement stage) are two different ledger entries, not
    one computation; both were verified as distinct against the project ledgers.
    Headline numbers (10 + 7 = 17 entries; 10¹⁷ bound; density figure) are internally
    consistent.
  - Editorial: the post is authored in the model's voice by design; the framing device
    is declared in the opening note.

- **Provenance line** — Edited September 2026.

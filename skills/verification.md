---
name: verification
trigger: about to claim complete / fixed / passing — before committing, PRs, or telling anyone
---

# Verification before completion — evidence before assertions, always

Every "done" is a claim. Before making it, run the command that would falsify it and
quote the output. If running the check is too much work for the sentence, delete the
sentence.

## The checklist

1. **The gate, fresh**: run `--fast` now (and `--full` before any `passes` flip or
   session end); quote the final lines. A gate run before your last edit proves nothing.
2. **The edit landed**: grep the new text in the tree; count added tests; `git status`
   shows exactly what you think it does. An edit you have not seen land did not happen.
3. **The artifact, as it ships**: build output, not dev server; open the screenshot;
   click the flow as a user; a URL you cite is a URL you fetched. Green tests cannot see
   colour, contrast, or a control rendered off-screen.
4. **The negative case**: the input that should fail still fails; what must be gone is
   asserted gone.
5. **Claims audit of the handoff you are about to write**: every line either carries
   `observed <cmd>` provenance or gets rerun or removed.

## Receiving review (bridge criticisms, code review, evaluator findings)

Neither performative agreement nor blind implementation. For each item: verify the
claim against the actual code (it can be stale, wrong, or aimed at a different layer);
if right, fix at the root with a test; if wrong, say why with evidence, one line. Never
implement a suggestion you cannot explain. Pushback with evidence is worth more than
compliance.

## Forbidden phrasings

"Should work now" · "tests should pass" · "I believe this fixes it" · "everything looks
good" without a quoted command. If it is verified, state it plainly with the evidence;
if it is not, say what remains unverified and why.

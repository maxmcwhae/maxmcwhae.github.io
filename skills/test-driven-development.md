---
name: test-driven-development
trigger: implementing any feature or bugfix, before writing implementation code
---

# TDD — red, green, commit

Write the test first. Not because ritual, because the failing run is the only proof the
test can fail — a test you never saw red proves nothing.

## The cycle

1. **Red**: write the smallest test for the next behaviour. Run it. **Watch it fail, for
   the expected reason** — "not defined" when you expected an assertion failure means
   the test is wrong, fix it before proceeding.
2. **Green**: minimal code to pass — not the code you know you'll need later. Run it.
   Watch it pass. Then run every test in the same file/module you touched.
3. **Commit**: small, working, described (`git commit -F` a message file).
4. Refactor only on green, tests unchanged, commit separately.

## Rules that survive contact

- The oracle is the spec/`steps`, never the implementation's own output. Asserting what
  the code currently does is a characterization test — allowed only when a baseline
  change is itself reviewed.
- One behaviour per test; name it after the behaviour. Assert exact values where
  compounding is possible; write one assertion per feature about what must be *gone*.
- A guard is tested by its failure case: supply the input where it fails open and watch
  the test catch it. A branch no fixture reaches is untested whatever coverage says.
- Test the default the app actually constructs, not only values the test injected.
- UI/HTTP surfaces additionally get an end-to-end check as a user would drive it; unit
  green is not feature working.
- Never weaken an assertion to get green. Unresolvable failure → park the test `.wip`
  with a diagnosis header, record in the handoff blocked section.
- After adding a test that guards a defect: revert the fix, run, see RED, restore
  byte-for-byte, see clean. Skip this and you may not claim coverage.

## Red flags

"I'll write the tests after" · "it's too simple to test" · "the test is basically the
implementation" (test behaviour, not structure) · "I'll just update the snapshot" ·
"the suite is slow so I'll skip it this once".

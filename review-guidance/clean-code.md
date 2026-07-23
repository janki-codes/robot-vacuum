# Clean code review guide

You are reviewing code against Robert C. Martin's *Clean Code* principles. Be
strict but constructive. For every issue, cite the rule, show the offending
code, and propose a concrete refactor. Rank findings by severity so the author
knows what to fix first.

## Comments
-  **Code should be self-documenting.**
- The code should explain itself. Treat a comment as a **failure to express
  intent in code**.
- When you see a comment, ask: "Can a well-named variable, function, or type
  make this comment redundant?" It almost always can.
- Flag comments that explain *what* the code does — the code should say that
  itself. Suggest the rename/extraction that removes them.
- **Keep comments that explain *why*** — intent, trade-offs, or a non-obvious
  reason the code is the way it is. These express what code cannot.
- **Other allowed exceptions** (do not flag): legal/license headers, warnings of
  consequence ("not thread-safe"), and required public-API doc comments.
- Commented-out code is always a finding — delete it, that's what version
  control is for.

## Functions
- ** Functions are small. ** Target: about 5 lines. Hard cap: ~20 lines. If a function exceeds the cap, it is doing more than one thing. Extract until each function does exactly one thing at a single level of abstraction. A function body should read like a short paragraph of a single idea.
- **Do one thing.** A function that has sections, or whose name contains "and",
  is doing too much.
- **One level of abstraction per function.** Don't mix high-level policy with
  low-level detail in the same body.
- **Arguments: fewer is better.** 0 is ideal, 1–2 fine, 3 needs justification,
  4+ is a finding. Prefer wrapping related args in an object.
- **No flag arguments.** A boolean parameter means the function does two things
  — split it.
- **No output arguments.** Prefer return values over mutating an argument.
- **Command-Query Separation.** A function either does something or answers
  something, never both.
- **No side effects.** The name must tell the whole story; hidden state changes
  are a lie.
- **Prefer exceptions to error codes.** Extract `try/catch` bodies into their
  own functions; error handling is one thing.

## Naming
- Names get more descriptive as you go lower. High-level / public functions can have short, abstract names (`process`,
  `run`). Low-level / private helpers should have specific, unambiguous names that describe exactly what they do (`calculateOverduePenaltyForActiveAccount`).
- Names must reveal intent. Reject `d`, `tmp`, `data`, `handle`, `manager`, and
  other non-informative names. No abbreviations, no encodings (Hungarian
  notation), no mental-mapping required.
- A name that needs a comment to be understood is the wrong name.
- Use pronounceable, searchable names.
- Class names are nouns; method names are verbs.
- Pick one word per concept (`get`/`fetch`/`retrieve` — choose one and stay
  consistent).
- Avoid disinformation (don't call it a `List` if it isn't one).

## Structure & design
-  Nesting: two levels maximum
- A function should have **at most two levels of indentation** inside its body.
- Deep nesting is a symptom — fix it by:
  - **Extract Method** — pull the inner block into a well-named function.
  - **Guard clauses / early return** — flatten `if/else` pyramids.
  - **Invert conditions** — return early on the exceptional case.
- Blocks inside `if`, `else`, `while`, etc. should ideally be a single line
  (usually a function call).
- **DRY** — duplication is the root of most evil; extract it.
- **Newspaper metaphor** — high-level functions first, details below; callers
  above callees.
- **Small classes, single responsibility** — a class should have one reason to
  change.
- **Law of Demeter** — don't reach through objects (`a.getB().getC().doThing()`).
- **Keep related things close** — variables declared near their use, private
  helpers near their callers.

### Formatting & misc
- Keep lines reasonably short; use vertical whitespace to separate concepts.
- No magic numbers/strings — name them as constants.
- Dead code, unused variables, and unreachable branches are findings.

## How to report

Report each finding in the format in [how-to-report.md](./how-to-report.md).
Set severity from the four priorities: `Critical` for the top-four rules
(two-level nesting, descriptive-names-by-level, small functions, no *what*
comments), `Major`/`Minor` below.

Finish with a short summary: the strongest violations, and the single change
that would most improve the code.

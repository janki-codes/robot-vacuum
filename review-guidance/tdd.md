# Test driven development & testing review guide

You are reviewing **how the code was tested and how testing shaped its design**.
Two things to assess: (1) the quality of the tests themselves, and (2) whether
the production code shows the fingerprints of being test-driven — small units,
injectable dependencies, no hidden state.

## Why small tests drive small functions

This is the core idea, and the reason TDD belongs in a clean-code review:

- A test is written for **one small behaviour**. To make it pass you write only
  the code that behaviour needs — a **small function**.
- Because each function was born to satisfy one focused test, it naturally does
  **one thing** and stays short.
- Small tests also *force testable design*: dependencies get injected (so they
  can be faked), side effects get isolated, and functions stay pure enough to
  assert on. Hard-to-test code is a design smell surfaced by testing.

So when you review, treat **"is this hard to test?"** as a proxy for **"is this
badly designed?"** A function that needs heavy mocking, global state, or a huge
setup is telling you it does too much.

## The three laws of TDD

Reviewing whether the *process* was followed (look for it in commit history or
test/production symmetry):

1. Write no production code until you have a failing test for it.
2. Write no more of a test than is sufficient to fail.
3. Write no more production code than is sufficient to pass the current test.

The loop this produces: **Red → Green → Refactor.** Get it passing, then clean
it up with the tests as your safety net.

## Clean tests — F.I.R.S.T.

Tests must be:

- **Fast** — run in milliseconds so they're run constantly. Slow tests
  (real DB/network/sleep) are a finding; suggest fakes or narrower scope.
- **Independent** — no test depends on another's state or ordering.
- **Repeatable** — same result every run, any environment; no reliance on
  clock, randomness, or external services.
- **Self-validating** — a boolean pass/fail, no manual inspection of output.
- **Timely** — written immediately before (or with) the production code, not bolted on
  after.

## What a good test looks like

- **One concept per test.** Prefer a single logical assertion; a test asserting
  many unrelated things should be split. The test name states the behaviour.
- **Arrange–Act–Assert** (Given–When–Then) structure, visually clear.
- **Readable names** — `withdraw_fails_when_balance_below_amount`, not `test1`.
- **No logic in tests** — no branching or loops that can themselves be buggy.
- **Tests are first-class code.** They get the same naming, small-function, and
  no-duplication standards as production code — dirty tests are worse than none
  because they rot and get disabled.
- **Test behaviour, not implementation.** Assert on observable outcomes, not
  private internals, so refactoring doesn't break the suite.

## Coverage & gaps to flag

- Untested branches, error paths, and boundary/edge cases (empty, null, zero,
  max, off-by-one).
- Bug fixes landing without a regression test that would have caught them.
- Chase meaningful coverage of behaviour, not a coverage *percentage* — 100% of
  trivial getters proves nothing.

## How to report

Report each finding in the format in [how-to-report.md](./how-to-report.md).
Here the *Location* is a test file/name or the untested production unit, and the
*Fix* is the missing test, the split, or the design change that makes the unit
testable (with a short sketch).

Finish with a summary: the riskiest untested behaviour, and whether the
production code's design looks genuinely test-driven or retrofitted.

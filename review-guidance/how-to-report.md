# How to report a finding

Every review pass reports findings in this shape. For each finding, output:

1. **Location** — `file:line`, or the unit/message the finding is about.
2. **Rule** — which principle it breaks.
3. **Severity** — `Critical` / `Major` / `Minor`.
4. **Why** — one sentence.
5. **Fix** — the concrete change, as a before → after snippet where one applies.

Each pass adds its own closing summary — see the guide that sent you here for
what that summary should call out.

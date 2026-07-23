# How to write good docs

Guidance for writing clear documentation — READMEs, guides, API docs, comments
that must exist, and any prose a reader relies on to get something done. Use it
both when writing docs and when reviewing them.

Fundamentals blend two sources: the **GOV.UK** style guidance
(https://www.gov.uk/guidance/style-guide) for plain-English discipline, and the
**Google developer documentation style guide**
(https://developers.google.com/style) for the technical conventions gov.uk
doesn't cover — code, samples, procedures. 

## First principle: write for the reader's task

- **Meet a real user need.** Every doc exists to help someone *do* something.
  Lead with what the reader is trying to achieve, not with how the system is
  built.
- **Know your audience.** Match vocabulary and assumed knowledge to who's
  reading (end user vs. contributor vs. operator). Beware the curse of knowledge
  — a term obvious to you may be opaque to them.
- **Front-load.** Put the most important information first — in the page, the
  section, the paragraph, and the sentence. Readers scan; don't bury the point
  under preamble.

### Know which kind of doc you're writing

Before writing a word, decide the doc's **mode**. The Diátaxis framework
(https://diataxis.fr) identifies four, each with a different job and a different
reader mindset:

- **Tutorial** — *learning-oriented.* A guided, hands-on lesson for a newcomer.
  The author takes the reader by the hand; the goal is learning by doing, not
  completing real work. Concrete, no digressions.
- **How-to guide** — *task-oriented.* Steps to achieve one real-world goal, for
  someone who already knows the basics. Like a recipe. Assumes competence.
- **Reference** — *information-oriented.* Dry, accurate, complete technical
  description (API, config, flags). Mirror the code's structure. Describe —
  don't teach or explain.
- **Explanation** — *understanding-oriented.* The *why*: background, context,
  trade-offs, design decisions, alternatives. Read away from the keyboard.

**The rule: one mode per page.** The most common documentation failure isn't bad
sentences — it's *mixing modes*: a tutorial that keeps breaking into reference
detail, or reference that tries to teach. If a page is trying to do two of these
at once, split it. Naming the mode first is the highest-leverage habit in docs.

## Docs are a system, not a page

A perfect page nobody can find is worthless. Treat the doc *set* as the unit:

- **Findability.** Provide a clear entry point (README/index) that routes readers
  to the right doc, plus predictable structure and cross-links. If a reader can't
  find it in two guesses, it may as well not exist.
- **Single source of truth.** Document each fact **once** and link to it;
  duplicated content silently drifts out of sync. A link is cheaper to maintain
  than a copy.
- **Split and merge deliberately.** Split a page when it covers multiple tasks or
  modes; merge fragments too small to stand alone.
- **Progressive disclosure.** Layer detail — overview first, depth on demand (via
  links or expandable sections) — so a beginner and an expert are both served by
  the same doc set.
- **Consistent shape.** Similar docs should follow the same template, so readers
  learn where to look once.

## Plain English

- **Use simple words.** Prefer the everyday term: `use` not `utilise`, `help`
  not `facilitate`, `about` not `regarding`, `enough` not `sufficient`.
- **Cut needless words.** If a sentence works without a word, delete it.
- **Avoid jargon and metaphors.** Don't "drive forward" or "leverage synergies"
  — say plainly what happens.
- **Expand acronyms on first use:** "Continuous Integration (CI)", then "CI".
  Skip this only for near-universal ones (HTTP, URL).
- **Don't use these filler/condescending words:** `simply`, `just`, `easy`,
  `obviously`, `of course`. If it were truly easy the reader wouldn't be reading
  — and if they're stuck, calling it easy is insulting.

## Sentences, paragraphs, structure

- **Short sentences.** One idea each. Break up anything that runs long or needs
  a second comma to survive.
- **Short paragraphs.** A few sentences; whitespace aids scanning.
- **Active voice.** `You can configure the timeout`, not `The timeout can be
  configured`. Active voice names who does what and is shorter.
- **Address the reader as "you."** Direct, unambiguous about who acts.
- **Meaningful headings.** Descriptive and front-loaded so the page is navigable
  by heading alone. Use sentence case.
- **Lists** need a lead-in line and one idea per item. Write items either as
  full sentences (capitalised, ending in a period) or as short fragments
  (lowercase, no end punctuation) — don't mix the two styles in one list, and
  avoid semicolons.

## Show, don't tell

- Include **concrete examples** — a command to run, a sample config, expected
  output. An example resolves ambiguity faster than a paragraph.
- Prefer runnable/copyable snippets over prose descriptions of them.
- Keep examples **realistic and current** — a wrong example is worse than none.

## Code and samples

- **Code font** for anything the reader types or that appears verbatim: file
  names, commands, flags, values, class/method names, `true`/`null`.
- **Samples should run.** A copied sample that fails destroys trust; test them
  (doctests / CI) so they can't silently rot.
- **Use clear placeholders** for values the reader must replace, in an obvious
  format: `YOUR_PROJECT_ID`, `<api-key>`. Explain each one.
- **Command lines:** don't include the shell prompt (`$`/`>`) — it breaks
  copy-paste. Show output separately from the command.
- **Mark optional vs. required** parts of syntax, and keep samples minimal —
  only the code needed to make the point, no unrelated scaffolding.

## Procedures and steps

- **Numbered steps** for anything sequential; **one action per step** so nothing
  gets skipped.
- **Imperative mood:** "Run `npm install`", not "You should run" or "The user
  runs". Start each step with the verb.
- **State prerequisites first** — what the reader needs to have or know before
  step 1.
- **Give the expected result** at points where it matters ("You should see
  `Listening on :3000`"), so the reader can confirm they're on track.
- For UI: name the exact element the reader acts on ("Select **Save**").

## Bias-free and inclusive language

- Prefer **`allowlist`/`blocklist`** over whitelist/blacklist; drop
  **`master`/`slave`** (use `primary`/`replica`, `main`).
- Avoid ableist terms: **`sanity check`** → `quick check`; not `crazy`, `dummy`.
- Use **singular "they"**; don't default to "he" or juggle "he/she".
- Don't assume the reader's background, ability, or that a task is "obvious" —
  this reinforces the no-`simply`/`easy` rule above.

## Links and references

- **Front-load link text** with the destination's topic: "read the
  [deployment guide]", never "click [here]".
- Say `select` rather than `click` (works across input methods).

## Accessibility & format

- **Never rely on formatting alone** to carry meaning (color, bold) — pair it
  with words.
- Use real headings and lists (not manual spacing) so structure is machine- and
  screen-reader-readable.
- **Never use emojis** — in docs, code, comments, commit messages, or chat.

## Keep it true

- **Docs rot.** A doc that contradicts the code is a bug. When you change
  behaviour, update the doc in the same change.
- Delete docs for things that no longer exist rather than leaving stale ones.

## Architecture decision records (ADRs)

An ADR captures **one significant technical decision** and the reasoning behind
it.

- **One decision per record**, numbered sequentially (`ADR-0001`), stored in the
  repo (e.g. `docs/adr/`).
- **Standard structure:** Title · Status · Context · Decision · Consequences.
  - *Context* — the forces and constraints in play, and the alternatives
    considered.
  - *Decision* — what you chose, stated plainly.
  - *Consequences* — what becomes easier and what becomes harder as a result
    (record the downsides honestly, not only the wins).
- **Immutable once accepted.** You don't edit a past decision — you write a new
  ADR that **supersedes** it, and mark the old one `Superseded by ADR-00xx`.
- **Status** moves through `Proposed → Accepted → Deprecated / Superseded`.
- Keep it short — a decision, not an essay. Write it when the decision is made,
  while the reasoning is fresh.

## Runbooks

A runbook is a **how-to for operating the system** — usually incident response
or a routine operational task. Its reader is an on-call operator, often
unfamiliar with this corner and possibly stressed at 3am, so it must minimise
thinking.

- **State the trigger up front:** the alert, symptom, or schedule that brings
  someone here ("Use this when the `p99-latency` alert fires").
- **List prerequisites:** the access, tools, and permissions needed before
  starting.
- **Exact, copy-pasteable steps** — real commands, no "figure out the pod name".
  Ambiguity is dangerous under pressure. One action per step (see *Procedures*).
- **Give expected output / verification** at each stage so the operator knows it
  worked.
- **Cover diagnosis → remediation → verification**, plus **rollback** and
  **escalation** ("if this doesn't resolve in 15 min, page the DB on-call").
- **Test it and keep it current.** A stale runbook during an incident is worse
  than none — dry-run it periodically, ideally as part of game days.

## How to review a doc

For each finding, output:

1. **Location** — file / section
2. **Principle** — which rule (mixed doc modes, front-loading, plain English,
   active voice, banned word, stale content, etc.)
3. **Severity** — `Critical` (wrong/misleading) / `Major` / `Minor`
4. **Why** — one sentence
5. **Rewrite** — the improved text

Finish with a summary: does the doc serve the reader's task, and is anything in
it out of date or untrue?

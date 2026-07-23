# Writing docs for AI agents

Guidance for docs whose reader is an AI coding agent (Claude, and files like
`CLAUDE.md` / `AGENTS.md` / `llms.txt`) rather than a person.

**Start from good human docs.** Everything in
[writing-good-docs-for-humans.md](./writing-good-docs-for-humans.md) still
applies — clarity,
accuracy, front-loading, concrete examples all help an agent too. This guide
covers only the **delta**: where an agent reader differs from a human one.

## Make implicit context explicit

The biggest difference. A human teammate absorbs unwritten conventions — who to
ask, "how we do things here", which command to run. An agent knows **only** what
is in the repo and the prompt. So write down what a human would *know*:

- Exact build, test, lint, and run commands.
- Conventions that aren't visible in a single file ("we use X pattern for Y").
- Non-obvious gotchas ("migrations must run before seeding").

## Respect the token budget

A human skims a long doc and reads the relevant part. An agent ingests the whole
thing, and it competes for a finite context window.

- **Be concise** — every token costs context. Cut anything a human would skip.
- **Front-load the load-bearing facts** — the agent may not weight later text
  as heavily.
- No decorative content: ASCII art, banners, and emojis are noise tokens.

## Give literal, imperative instructions

Humans infer from hints; agents act on direct commands.

- Use plain imperatives and explicit constraints: **"Do X. Never do Y."**
- Prefer **do / don't lists** over tactful prose suggestions.
- State constraints as rules, not preferences ("Always run `make fmt` before
  committing").

## Make it actionable, not descriptive

An agent can run `npm test` but can't act on "run the tests" if the command
isn't stated.

- Give **exact commands, file paths, and entry points** — not directions to
  discover them.
- Provide a **map of the codebase**: where the key modules live, the entry
  point, where to add a new X.
- Say how to **verify success** (what passing output looks like).

## State the guardrails and anti-patterns

An agent will confidently do the wrong thing if not told otherwise.

- Call out **what not to touch** ("`gen/` is generated — never edit by hand").
- Name **banned or deprecated** tools/patterns ("don't add to lib X, we're
  migrating off it").
- List the **do-not-cross** lines explicitly; don't rely on the agent sensing
  them.

## Structure for parsing

- Consistent headings and stable, unambiguous terminology — one name per
  concept, so the agent doesn't conflate two things.
- Prefer a curated, agent-facing entry point (`CLAUDE.md` / `AGENTS.md`, per the
  `llms.txt` idea at https://llmstxt.org) that is **separate** from the human
  README and points to deeper docs.

## Keep it current — this matters more here

A stale hint makes a human pause; it makes an agent act **confidently wrong**.
Treat agent docs like code: update them in the same change as the behaviour they
describe, and delete anything no longer true.

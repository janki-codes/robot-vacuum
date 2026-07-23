# Error handling and messages review guide

You are reviewing **error handling and the wording of error messages** — how
failures are surfaced and whether the message helps the reader recover. 

Based on Google's technical-writing course on error messages
(https://developers.google.com/tech-writing/error-messages).

## The test every message must pass

A good error message answers **two questions** as clearly and concisely as
possible:

1. **What went wrong?**
2. **How does the reader fix it?**

If a message fails either question, it's a finding.

---

## 1. Error handling (before you even write the message)

- **Don't fail silently.** A swallowed failure leaves users and support with no
  signal. Every failure should surface somewhere (message, log, or both).
- **Don't swallow the root cause.** Replace generic `Server error` with the
  specific condition — distinguish service failure, network drop, permission
  issue, and status mismatch.
- **Raise errors immediately.** Detect and report as early as possible; delayed
  reporting multiplies debugging cost.
- **Log a numeric/stable error code** alongside the text so support and
  monitoring can track it.
- Follow the language's error-handling conventions (exceptions vs. result types)
  consistently across the codebase.

## 2. Explain the problem

### Identify the cause
Tell the reader **exactly** what went wrong; vague messages frustrate and block
resolution.
- Bad: `Bad directory`  →  Good: `Directory /var/data exists but is not writable. Grant write permission to continue.`

### Identify the invalid input
Surface the **actual offending value** next to the constraint, so the reader can
compare directly. Truncate or use progressive disclosure for long values.
- Bad: `Invalid postal code.`
- Good: `The postal code for the US must be five or nine digits. The specified postal code (4872953) contained seven digits.`
- Good: `The specified bid ($5) is below the minimum bid ($8).`

### Specify requirements and constraints
Don't assume the reader knows the system's limits. Give the number, threshold,
or group.
- Bad: `The combined size of the attachments is too big.`
- Good: `The combined size of the attachments (14MB) exceeds the allowed limit (10MB).`
- Bad: `Permission denied.`
- Good: `Permission denied. Only users in <group> have access.`

## 3. Explain the solution

### Show how to fix it
After the cause, give a **concrete next step** — make the message actionable.
- Bad: `The client app on your device is no longer supported.`
- Good: `The client app on your device is no longer supported. To update it, click the Update app button.`

### Provide examples
Supplement the explanation with an example of **correct** input, matched to the
audience's expertise.
- Bad: `Invalid email address.`
- Good: `The specified email address (robin) is missing an @ sign and a domain name. For example: robin@example.com.`

## 4. Write clearly

### Be concise
Cut filler; use active voice. But don't over-trim into cryptic.
- Bad: `Unable to establish connection to the SQL database`  →  Good: `Can't connect to the SQL database`
- Bad: `The SiteID <id> you have entered is invalid`  →  Good: `Invalid SiteID <id>`
- Too far: reducing a whole message to `Unsupported` loses essential
  context.

### Avoid double negatives
Two negatives in one sentence confuse. Also avoid "exception-to-an-exception"
phrasing.
- Bad: `You cannot not invoke this flag.`  →  Good: `You must invoke this flag.`

### Target the audience
Beware the curse of knowledge — a term obvious to you may mystify the reader.
- For general users, avoid `server`, `CPU`, and unexplained jargon.
- Good: (shoppers) `So many people are shopping right now that our system can't complete your purchase. We won't lose your cart — please retry in five minutes.`
- Good: (ML experts) `Exploding gradient problem. To fix, consider gradient clipping.`

### Use terminology consistently
The same problem must produce the same message, and one concept keeps one name.
Consistency beats variety here — synonyms confuse.
- Bad: `Can't connect to cluster at 127.0.0.1:56. Check whether minikube is running.`
- Good: `Can't connect to minikube at 127.0.0.1:56. Check whether minikube is running.`

### Format for readability
- Pair short error text with a **doc link** instead of a wall of text:
  `Post contains unsafe information. Learn more at <link>.`
- Use **progressive disclosure** (expandable `...`) for long detail.
- Place the message **close to where the error occurred**.
- **Never rely on color alone** — pair it with boldface, spacing, underlining,
  or a symbol (accessibility for colorblind readers).

### Set the right tone
- **Be positive / action-oriented:** `Enter a name`, not `You didn't enter a name`.
- **Don't blame the user:** `The specified printer is offline`, not `You specified a printer that's offline`.
- **Don't over-apologize** — drop reflexive `sorry`/`please`; tone reads
  differently across cultures.
- **No humor** — a frustrated reader isn't receptive, and jokes obscure the
  problem.

## 5. Back-end / logged errors

- **Include an error code:** `Error 409: You already own this bucket…` beats the
  code-less version.
- **Include a stable error identifier** that survives message-text rewrites, so
  engineers can grep logs for the error type regardless of wording, e.g.
  `Bad Request — missing required parameter. Issue Reference Number BR0x0071`.

---

## How to report

Report each finding in the format in [how-to-report.md](./how-to-report.md).
Here the *Rule* is which principle fails ("what went wrong", "how to fix", or a
specific clarity/tone/handling rule), and the *Fix* is the improved message or
the handling change.

Finish with a summary: the message most likely to leave a reader stuck, and
whether failures are surfaced at all (no silent failures).

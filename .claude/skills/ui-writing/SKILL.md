---
name: ui-writing
description: Writing the words in an interface: button labels, error messages, empty-state text, tone, with no filler or hype. Use when adding or reviewing any user-facing text, including generated copy.
---

# UI Writing

## Overview

Interface text is part of the design. Short, specific, plain words reduce errors and support requests. The rule: say what happened, what it means for the user, and what to do next, in as few words as it takes.

## When to Use

- Naming buttons, links, menu items and tabs
- Writing error, warning, success and empty-state messages
- Reviewing copy an AI wrote for a UI

## Process

### 1. Button and link labels
- Start with a verb, name the object: "Save changes", "Delete project", "Invite member".
- The label says what happens on press. Avoid "OK", "Submit", "Yes" and "Click here".
- In a confirmation, mirror the question: "Delete 3 files?" with "Delete files" and "Keep files".
- Same action, same word, everywhere. Pick "Delete" or "Remove" and stay with it.
- Sentence case. No trailing full stops on labels.

| Before | After |
|---|---|
| Submit | Create account |
| Click here to learn more | Read the pricing guide |
| OK / Cancel (on a delete) | Delete project / Keep project |

### 2. Error messages
Three parts, in order: what went wrong, why if known, what to do.

| Before | After |
|---|---|
| Error 500 | We could not save your changes. Check your connection and try again. |
| Invalid input | Enter a date in the form DD/MM/YYYY. |
| Something went wrong! | The file is over 5 MB. Choose a smaller file. |
| Oops! Authentication failed. | Email or password is incorrect. |

- Do not blame the user ("You entered a wrong value"); describe the fix.
- Do not leak internals: no stack traces, SQL, or whether an email exists (for login and reset, use one message for both cases).
- Put the message beside the cause. Keep it visible until fixed.

### 3. Empty-state text
Say why it is empty, then give the next step.

| Before | After |
|---|---|
| No data | No invoices yet. Create your first invoice to see it here. |
| Nothing found | No results for "acme". Try a shorter search or clear the filters. |

### 4. Tone
- Plain, calm, direct. Write like a competent colleague.
- Match the moment: no jokes in errors, payments or data loss.
- Active voice, present tense, contractions are fine.
- Avoid exclamation marks except for real celebration, and rarely then.

### 5. No filler or hype
Cut these on sight:
- Filler: "Please note that", "In order to", "Simply", "Just", "Easily", "Successfully".
- Hype: "Seamless", "Powerful", "Supercharge", "Unlock", "Revolutionary", "Magical".
- Empty openers: "Welcome to the all-new...", "We're excited to...".
- Apologising for normal behaviour: "Sorry, but you need to log in".

| Before | After |
|---|---|
| Your file was successfully uploaded! | File uploaded. |
| Unlock powerful insights with our seamless dashboard | See your weekly totals |
| Please note that you must verify your email in order to continue | Verify your email to continue. |

### 6. Other details
- Numbers: use digits, include units, format for locale. "3 items", not "three item(s)"; handle plural properly.
- Dates: say "Today" or "2 days ago" with the exact time on hover.
- Placeholders are examples, never instructions or labels.
- Keep text translatable: whole sentences in one string, no concatenation of fragments.
- Write link text that makes sense out of context.

## Review checks
- Read every button aloud with "I want to...": does it fit?
- Search the codebase for "Oops", "Successfully", "Please note", "Submit", "Error occurred".
- Trigger each error in the browser and read the exact text shown.
- Look at the empty state with a brand-new account.

## When NOT to use

- Legal, regulatory or contractual wording: keep the approved text, then ask a specialist.
- Established product voice guides: they override these defaults.
- Marketing pages, where persuasion is the point; the filler rules still help, the hype rule is looser.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "Friendly means more words" | Friendly means clear. Extra words slow reading. |
| "Generic errors are safer" | Specific, safe errors help the user and leak nothing. Be specific about the fix, vague about internals. |
| "We'll fix copy later" | Placeholder copy ships. Write it now. |

## Red Flags

- Labels such as "Submit", "OK", "Yes"
- An error with no next step
- Exclamation marks on failures
- Several words for the same action across screens
- Text built by joining string fragments

## Verification

- [ ] Each button starts with a verb and names its object
- [ ] Each error says what happened and what to do
- [ ] Each empty state gives a next step
- [ ] No filler or hype words remain
- [ ] Terms are consistent across screens

## References

- Material Design, writing: https://m3.material.io/foundations/content-design/overview
- GOV.UK content design: https://www.gov.uk/guidance/content-design
- WCAG 2.2, 3.3 input assistance: https://www.w3.org/WAI/WCAG22/Understanding/

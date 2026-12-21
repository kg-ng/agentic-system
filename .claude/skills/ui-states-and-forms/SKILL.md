---
name: ui-states-and-forms
description: Designing every state a screen can be in (loading, empty, error, partial, offline) and building forms that validate well, tie errors to fields, handle pending buttons, keyboard and focus, and small screens. Use when building or reviewing data views and forms.
---

# UI States and Forms

## Overview

A screen is not one picture; it is a set of states. Most bugs users see live in the states nobody designed: the spinner that never ends, the blank page, the form that loses input on error. List the states before building, then build each one.

## When to Use

- Any component that fetches data
- Any form, however small
- Reviewing a UI change that only shows the happy path

## Process

### 1. State inventory
For each data view, write down and build:

| State | What the user sees | Common mistake |
|---|---|---|
| Loading (first) | Skeleton matching the final layout, or a spinner after a short delay | Layout jumps when data arrives |
| Refreshing | Old data stays, with a subtle indicator | Content blanked on every refetch |
| Empty | Why it is empty and the next action | Blank area or "No data" |
| Error | What failed, what to do, a retry control | Raw error text, or silent failure |
| Partial | Show what loaded; mark what did not | One failed request hides the whole page |
| Offline | Say so, keep cached data, queue writes if supported | Generic error with no explanation |
| Success | The data | The only state anyone tested |

```tsx
if (query.isPending) return <Skeleton rows={5} />;
if (query.isError) return <ErrorPanel onRetry={query.refetch} />;
if (query.data.length === 0) return <EmptyState action={<NewItemButton />} />;
return <List items={query.data} stale={query.isFetching} />;
```

- Delay the spinner by about 200 ms so quick loads do not flash.
- Keep a loading indicator visible for a minimum time once shown, to avoid flicker.
- Reserve space for loading content so the layout does not shift.
- Announce async changes to assistive technology with `aria-live="polite"` (or `role="alert"` for errors).

### 2. Form validation
- Validate on the server always; client validation is a convenience.
- Validate on blur or submit, not on every keystroke. Once a field has shown an error, re-validate as the user types so the error clears promptly.
- Do not clear what the user typed when an error occurs.
- Prefer allowing input and explaining over blocking characters.

### 3. Errors tied to fields
- Put the message next to its field and link it with `aria-describedby`; set `aria-invalid="true"`.
- On submit failure, move focus to the first invalid field, or to a summary with links to each field.
- Say what to do ("Use at least 12 characters"), not only what is wrong.

```html
<label for="email">Email</label>
<input id="email" type="email" autocomplete="email"
       aria-invalid="true" aria-describedby="email-err" />
<p id="email-err">Enter an address like name@example.com.</p>
```

### 4. Disabled versus pending buttons
- Pending: keep the button enabled-looking, show progress, and ignore repeat clicks (`aria-busy`, guard in the handler). Disable-with-spinner is acceptable if the label stays readable.
- Disabled for invalid input hides the reason. Prefer an enabled button that shows the errors on press, or say beside it what is missing.
- Make the submit idempotent: a double submit must not create two records.
- Destructive actions ask for confirmation or offer undo.

### 5. Keyboard and focus
- Use real `<form>`, `<button type="submit">`, `<label>`; Enter submits.
- Tab order follows visual order. Never set positive `tabindex`.
- Focus is visible. After opening a dialog, focus moves in; on close, it returns to the trigger.
- Set `autocomplete`, `type` and `inputmode` so browsers and phones help.

### 6. Small screens
- Single column, labels above inputs, touch targets at least 44 by 44 px (24 by 24 is the WCAG 2.2 minimum).
- Input font size at least 16px, or iOS zooms on focus.
- Keep the primary action reachable when the on-screen keyboard is open.
- Long forms: split into steps with saved progress.

## Reviewer checks in the browser
- DevTools Network panel set to Slow 3G, then Offline: every state appears and recovers.
- Throttle one request to fail (block the URL) and confirm partial and error states.
- Submit an empty form with the keyboard only; focus lands on the first error.
- Double-click submit; one request is sent.
- Resize to 320px and open the on-screen keyboard emulation.

## When NOT to use

- Static content pages with no data fetching or inputs.
- A single search box or toggle where a full state inventory is more ceremony than value; still handle error and empty.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The API is fast, no loading state needed" | Networks are not. Add the state. |
| "Disable the button until valid" | Users cannot tell why it is disabled. Show the reason. |
| "Empty state is an edge case" | It is the first thing every new user sees. |

## Red Flags

- Component has only a success branch
- `catch {}` with no user-visible result
- Error toast that disappears before it can be read
- Form fields cleared after a failed submit
- Placeholder used instead of a label

## Verification

- [ ] Every data view has loading, empty, error and partial handling
- [ ] Errors are linked to fields and focus moves on failure
- [ ] Double submit creates one record
- [ ] Whole form works by keyboard
- [ ] Tested offline and on a 320px viewport

## References

- WCAG 2.2 Understanding 3.3 (input assistance): https://www.w3.org/WAI/WCAG22/Understanding/
- WAI form tutorial: https://www.w3.org/WAI/tutorials/forms/
- MDN, autocomplete attribute: https://developer.mozilla.org/docs/Web/HTML/Attributes/autocomplete

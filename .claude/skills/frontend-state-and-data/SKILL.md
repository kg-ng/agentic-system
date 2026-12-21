---
name: frontend-state-and-data
description: Deciding where frontend state lives (URL, server cache, local, global), and how to fetch, cache, update optimistically and avoid race conditions. Use when adding state, a data fetch, a store, or debugging stale or flickering data.
---

# Frontend State and Data

## Overview

Most frontend state bugs come from keeping one fact in two places. Decide where each piece of state belongs, keep a single source of truth, and derive the rest. A global store is the last resort, not the default.

## When to Use

- Adding a new piece of state or a new fetch
- Deciding whether to introduce a store
- Debugging stale data, flicker, duplicate requests or out-of-order results

## Process

### 1. Where does this state live?
Walk down the list and stop at the first fit.

| Kind of state | Home | Example |
|---|---|---|
| Can be shared or bookmarked | URL (path, query) | filters, page, selected tab, sort |
| Owned by the server | Server cache library | users, orders, search results |
| Used by one component | Local state | input text, open or closed |
| Used by a few nearby components | Lift to the common parent | selected row |
| Needed across distant parts and not server data | Global store or context | current user session, theme, toast queue |
| Derived from other state | Compute it, do not store it | filtered list, totals, `isValid` |

- Never put tokens, secrets or personal data in the URL: it leaks through the Referer header, server logs and browser history.
- Server data is not UI state: read it from the cache, do not copy it into a store.
- Form drafts stay local until submitted. If a reload should restore the view, use the URL.

### 2. Fetching
- Use a cache-aware library (TanStack Query, SWR, or the framework's loader) rather than `useEffect` plus `useState` for each request.
- Key the cache by everything the response depends on.
- Deduplicate identical in-flight requests; set a stale time matching how fresh the data must be.
- Handle loading, error and empty (see `ui-states-and-forms`).
- Fetch in parallel when requests are independent; avoid waterfalls caused by nested components.

```ts
const { data, isPending, error } = useQuery({
  queryKey: ['orders', { status, page }],
  queryFn: ({ signal }) => api.orders({ status, page }, { signal }),
  staleTime: 30_000,
});
```

### 3. Caching and invalidation
- After a write, invalidate or update every key it affects. List them next to the mutation.
- Never cache per-user data under a key that omits the user, or one user can see another's data after a logout and login.
- Clear the cache on logout.

### 4. Optimistic updates
Use only for fast, likely-to-succeed actions (toggle, reorder, like). Pattern:
1. Cancel in-flight reads for that key.
2. Snapshot the current value.
3. Apply the change to the cache.
4. On error, restore the snapshot and tell the user.
5. On settle, refetch to match the server.

Do not use it for payments, deletes that cannot be undone, or when the server may reject for rules the client cannot know.

### 5. Race conditions
- Pass an `AbortSignal` and cancel the request when the key changes or the component unmounts.
- Ignore results that arrive for an old key (a library does this; hand-rolled code needs a guard).

```ts
useEffect(() => {
  const ctrl = new AbortController();
  fetch(url, { signal: ctrl.signal }).then(r => r.json()).then(setData)
    .catch(e => { if (e.name !== 'AbortError') setError(e); });
  return () => ctrl.abort();
}, [url]);
```

- Debounce search input (about 250 ms); the last request wins, not the last response.
- Guard double submit with a pending flag and an idempotency key.

### 6. When a store is justified
- Many distant components read and write the same client-only state.
- State needs to survive navigation and is not suited to the URL.
- You need time-travel, undo history, or cross-tab sync.
- Prop drilling is genuinely painful and context re-render cost is measured.

If the reason is "the data is used on several pages", that is a cache job, not a store job.

## Reviewer checks
- React DevTools or equivalent: no state that could be computed during render.
- Network panel: one request per key, cancelled on fast navigation, no waterfalls.
- Reload a filtered view; it looks the same.
- Switch users in one tab session; no old data appears.
- Throttle the network and click fast; the final view matches the last action.

## When NOT to use

- Tiny static pages with no shared state: local state is enough.
- Apps already standardised on another data layer: follow it rather than adding a second.
- Real-time collaborative editing: needs a dedicated sync model, not this guidance alone.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "Put it in the store, it's easier to reach" | Easy to reach means easy to corrupt. Use the narrowest home. |
| "Copy the API data into state so we can edit it" | Two sources of truth. Keep a draft only for the edited fields. |
| "Races are rare" | They show up on slow phones. Cancel or ignore stale results. |

## Red Flags

- Same fact held in a store and in the cache
- `useEffect` that sets state from props
- Fetch without cancellation or error handling
- Cache keys missing a parameter the request uses

## Verification

- [ ] Each piece of state has one named home
- [ ] Shareable view state is in the URL
- [ ] Writes invalidate every affected cache key
- [ ] Requests cancel or are ignored when stale
- [ ] Cache is cleared on logout

## References

- TanStack Query docs: https://tanstack.com/query/latest/docs/framework/react/overview
- React docs, "You might not need an effect": https://react.dev/learn/you-might-not-need-an-effect
- React docs, choosing the state structure: https://react.dev/learn/choosing-the-state-structure
- MDN, AbortController: https://developer.mozilla.org/docs/Web/API/AbortController

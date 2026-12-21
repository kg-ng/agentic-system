---
name: auth-and-sessions
description: Implementing login, sessions, tokens, authorisation, rate limiting, MFA and account recovery. Use when building or reviewing any sign-in flow, cookie or token handling, permission check, or password reset.
---

# Auth and Sessions

## Overview

Authentication answers "who is this"; authorisation answers "may they do this to that thing". Most breaches come from a missing authorisation check or a weak recovery path, not from broken cryptography. Prefer a maintained identity library or provider over hand-built flows, and use this skill to configure and review it. Pairs with `security-and-hardening`.

## When to Use

- Building or changing sign-in, sign-up, logout, reset or MFA
- Choosing between cookie sessions and tokens
- Adding an endpoint that reads or changes a user's data
- Reviewing cookie, token or CORS settings

CORS with credentials: use an exact-origin allowlist and never reflect the request `Origin` back. See the CORS section of `.claude/skills/references/security-checklist.md`.

## When NOT to Use

- Machine-to-machine calls with no user: use scoped API keys or short-lived service credentials, covered in `security-and-hardening`
- Pure public, read-only content with no accounts

## Process

### 1. Password storage
- Hash with argon2id (preferred), scrypt or bcrypt. Never a bare SHA, never reversible encryption.
- Use the library's defaults for cost and tune upward until a hash takes about 100 to 500 ms on your hardware.
- Accept long passphrases (at least 64 characters); check against a breached-password list; do not force composition rules or periodic rotation.
- Compare with the library's constant-time verify. Rehash on login when the cost parameters are outdated.

### 2. Session or token
| Choice | Use when | Cost |
|---|---|---|
| Server-side session id in a cookie | Browser app, one backend | Needs a session store; revocation is instant |
| Signed token (JWT) | Several services verify without a lookup, or non-browser clients | Revocation is hard; keep it short-lived |

- Default to the cookie session for browser apps.
- If you use JWTs: verify signature, algorithm (pin it, reject `none`), `exp`, `iss` and `aud` on every request.
- Never keep auth tokens in `localStorage`; script injection can read them.
- Generate session ids from a cryptographically secure random source, at least 128 bits. Issue a new id at login to prevent fixation.

### 3. Cookie flags
```ts
res.cookie('__Host-sid', sessionId, {
  httpOnly: true,   // not readable by scripts
  secure: true,     // HTTPS only
  sameSite: 'lax',  // 'strict' for admin areas
  path: '/',
  maxAge: 8 * 60 * 60 * 1000,
});
```
Use the `__Host-` name prefix where possible: it forces `secure`, `path=/` and no `Domain` attribute.

### 4. Expiry and refresh
- Access token: 5 to 15 minutes. Session idle timeout and an absolute maximum lifetime both apply.
- Refresh token: single use, rotated on each refresh, stored hashed server-side. If an old one is replayed, revoke the whole family.
- Logout deletes the server-side session or refresh token; clearing the cookie alone is not logout.
- Re-ask for the password or MFA before sensitive actions (change email, add payment method).

### 5. CSRF
- Cookie-authenticated browsers send the cookie on cross-site requests unless blocked.
- Layers: `SameSite` cookies, a CSRF token (synchronizer or double-submit signed) on state-changing requests, and checking `Origin` against an allowlist.
- State changes use POST, PUT, PATCH or DELETE, never GET.
- Token-in-header APIs with no cookies are not CSRF-prone, but then guard against XSS.

### 6. Authorisation on every resource
- Check on the server, per request, per object, even when the UI hides the button.
- Deny by default. Derive the user from the session, never from a request field.

```ts
const doc = await docs.find(req.params.id);
if (!doc || !(await can(req.user, 'update', doc))) return res.sendStatus(404); // same answer for missing and forbidden
```

- Guard against IDOR: an id in the URL is a claim, not proof. Scope queries by owner or tenant: `WHERE id = $1 AND owner_id = $2`.
- Test with two users: user A requests user B's object and must fail.

### 7. Rate limiting and lockout
- Limit login, reset and MFA endpoints by IP and by account, with a stricter budget than the rest of the API.
- Prefer growing delays and alerts over hard lockout, which lets attackers lock out real users.
- Return the same message and similar timing for unknown user and wrong password.

### 8. MFA
- Offer passkeys (WebAuthn) or TOTP; require MFA for admin roles and sensitive actions.
- SMS codes are the weakest option; use only as a fallback.
- Generate recovery codes at enrolment: random, single use, shown once, stored hashed.
- Rate limit code attempts and expire codes quickly.

### 9. Account recovery
Recovery is an alternate login, so it must be as strong as login.
- Reset token: random, at least 128 bits, stored hashed, valid 15 to 60 minutes, single use.
- Same response whether or not the email exists.
- Send the link only to the address on file; notify the old address when email or password changes.
- After a reset, end all other sessions.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "The frontend hides that page" | Anyone can call the API directly. |
| "JWTs are stateless so they are simpler" | You gain verification speed and lose revocation. |
| "We only need a login rate limit" | Reset and MFA endpoints get brute forced too. |
| "Reset email is low risk" | Whoever controls the reset path controls the account. |

## Red Flags

- Endpoint takes `userId` from the body or query to decide whose data to return
- Token in `localStorage`, or a cookie without `httpOnly`
- JWT verified without pinning the algorithm, or never expiring
- Different error text for "no such user" and "wrong password"
- Reset token that is guessable, reusable or never expires
- Authorisation logic only in the UI

## Verification

- [ ] Passwords hashed with argon2id, scrypt or bcrypt
- [ ] Cookie flags checked in browser DevTools
- [ ] Session id changes after login; logout invalidates it server-side
- [ ] User A cannot read or change user B's resources (tested)
- [ ] Rate limits on login, reset and MFA
- [ ] Reset token single use, short-lived, other sessions ended

## References

- OWASP Authentication Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html
- OWASP Session Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP Password Storage Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- OWASP CSRF Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html

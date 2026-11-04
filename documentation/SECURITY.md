# Security notes and release checklist

Current safeguards include bcrypt password hashing, short-lived signed access tokens, refresh-token type checks, bearer-authenticated API dependencies, MongoDB unique indexes for identity/like/follow records, basic input validation, and role-check helper functions.

This is not a completed security review. Before public launch:

- Add login/register/message/post rate limits and bot/abuse defenses.
- Add email verification, password reset, refresh-token rotation/revocation, session/device management and MFA options.
- Enforce private-account visibility and follower approval on every feed/post/story/comment/search path.
- Add server-side ownership checks for post edits/deletion, media, messages, reports and account operations.
- Add report/block/restrict workflows, moderator queue, audit logs and appeals.
- Add secure upload policies, content-type validation, file size limits, malware scanning, signed URLs, CDN access controls and video processing isolation.
- Configure HTTPS, restrictive CORS, secure headers, secrets manager, database least privilege, backups and tested restoration.
- Implement account/data deletion, retention schedules, privacy notices and jurisdiction-specific legal review.
- Add dependency scanning, static analysis, integration/security tests, load tests and operational monitoring.
- Use a verified payment provider; verify webhook signatures, idempotency, reconciliation and payout ownership. No real payment integration is active.

Never store or request banking PINs or online banking passwords. The `JWT_SECRET` must be at least 32 characters and must be kept out of source control.

# EFConnect — editing guide

This ZIP is a development scaffold, not a production-ready social network. It contains a working foundation plus deliberately empty feature folders for you to implement.

## Start here
1. Read `README.md` and `documentation/STATUS.md`.
2. Copy `.env.example` to `.env` and set a unique `JWT_SECRET` with at least 32 characters. Never upload `.env` or real payment credentials.
3. Start services with Docker Compose: `docker compose up --build`.
4. Open `http://localhost:8000/docs` to explore the API.
5. Before adding features, run backend tests and Flutter checks (Flutter SDK required).

## What is intentionally left for you
- Empty `.gitkeep` files and folders are placeholders, not missing ZIP entries. They are preserved empty for your own code.
- Some backend API modules return HTTP `501 Not Implemented`. Build and test the relevant business logic before replacing those responses.
- Payment, payout, ads, subscriptions, live streaming, calls, moderation, and security-sensitive workflows need real provider integrations, authorization rules, audit trails, and end-to-end testing before production.

## Minimum safety checklist before launch
- Use HTTPS and secure production secrets.
- Configure exact CORS origins; do not use wildcard origins with credentials.
- Add account recovery, refresh-token revocation/rotation, and abuse/rate limits.
- Verify access permissions for private profiles, posts, messages, uploaded media, and admin actions.
- Validate uploaded file type, size, storage permissions, and malware handling.
- Integrate payment providers only after sandbox testing, webhook signature validation, idempotency, and reconciliation.
- Run tests against disposable databases, review logs for sensitive data, and arrange backups/monitoring.

Do not treat a successful local start or passing unit tests as proof that the product is production-ready.

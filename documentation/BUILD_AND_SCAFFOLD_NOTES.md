# Build and scaffold notes

The archive includes a Flutter client and FastAPI backend foundation. Added feature files for video uploads, realtime messaging, live streaming, calls, notifications and football communities are intentionally marked as scaffolds where provider-specific/security-sensitive code is not implemented.

## Backend
1. Install Python 3.11+ and dependencies from `backend/requirements.txt`.
2. Start MongoDB and Redis, configure environment variables using `.env.example` and `backend/.env.example`, then run `uvicorn app.main:app --app-dir backend --reload` from the repository root.
3. Open `/docs` and `/health` on the local server.

## Mobile
1. Install Flutter stable and run `flutter pub get` inside `mobile/`.
2. If platform folders such as `android/` are absent, run `flutter create --platforms=android,ios .` from `mobile/` using Flutter; review generated platform configuration before building.
3. Run `flutter analyze` and `flutter test` before attempting a release build.

## Important
A folder/file scaffold is not a functioning feature. Before production, implement TODOs, add migrations/indexes, configure secrets and storage/provider accounts, and run unit/integration/security tests. Never commit `.env`, signing keys, API secrets, or stream keys.

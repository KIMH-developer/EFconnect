# EFConnect

**Football first. Open to everyone.** A football-focused social platform foundation using Flutter/Dart, FastAPI, MongoDB and Redis. Primary brand accent: electric cyan `#19C8E6`.

> This repository is an active implementation foundation, not a claim that every requested social-network feature is production-ready. Read [`documentation/STATUS.md`](documentation/STATUS.md) before deploying.

## Current working code paths

- Backend: registration/login/refresh/me, profile update/read, follow/unfollow, post creation/read, feed endpoints, likes, comments, search, basic reel metadata, stories with expiry, and authenticated text-message/conversation APIs.
- Mobile: Flutter shell with Home, Reels, Messages, Explore and Profile tabs; sign-in/register UI; secure token storage; API-connected feed, create text post, like, search and conversation list.
- Monetization: business-logic modules and tests exist, but payment/payout providers are not live integrations.

## Requirements

- Docker + Docker Compose (recommended)
- For mobile: Flutter stable SDK and Android Studio / Xcode for platform builds
- For local backend without Docker: Python 3.11/3.12 recommended

## Run backend locally with Docker

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(64))"
# Paste the generated value into JWT_SECRET in .env. Never commit .env.
docker compose up --build
```

API docs: `http://localhost:8000/docs`, liveness check: `http://localhost:8000/health`, and dependency readiness check: `http://localhost:8000/ready`.

**Important:** several feature folders and API modules are intentionally unfinished. Endpoints that return HTTP `501` are explicit placeholders, not working features. Empty `.gitkeep` files are deliberately preserved so you can fill those folders yourself. See [`documentation/STATUS.md`](documentation/STATUS.md) and [`documentation/EDIT_ME.md`](documentation/EDIT_ME.md).

## Run backend without Docker

```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r backend/requirements.txt
export PYTHONPATH="$PWD/backend:$PWD"
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')"
export MONGO_URI="mongodb://localhost:27017"
export REDIS_URL="redis://localhost:6379/0"
uvicorn app.main:app --app-dir backend --reload
```

MongoDB and Redis must be running separately.

## Run Flutter

```bash
cd mobile
flutter create . --platforms=android,ios
flutter pub get
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```

`10.0.2.2` is the Android emulator host alias. For a physical phone, set `API_BASE_URL` to your computer's reachable LAN IP and ensure the API is reachable on the network. For iOS simulator, use `http://127.0.0.1:8000/api/v1`. Production must use HTTPS.

## Tests

```bash
PYTHONPATH=backend:. python -m unittest discover -s backend/tests/unit -v
```

Run backend integration tests against disposable MongoDB/Redis before release. Run Flutter checks with `cd mobile && flutter analyze && flutter test` on a machine with Flutter installed.

## Safety and integration notes

- Never commit `.env`, signing keys, provider secrets, or personal payout details.
- The default app is not production-hardened. See `documentation/STATUS.md` and `documentation/SECURITY.md`.
- Do not enable real payouts until a verified provider integration has passed sandbox tests and reconciliation checks.

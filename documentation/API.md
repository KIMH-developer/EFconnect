# API reference (current implementation)

Base path: `/api/v1`. Interactive OpenAPI docs are available at `/docs` when the API is running. Authenticated routes use `Authorization: Bearer <access_token>`.

## Authentication

- `POST /auth/register` — JSON `{email, username, password, date_of_birth}`; returns access and refresh tokens.
- `POST /auth/login` — OAuth2 form fields `username` (email) and `password`.
- `POST /auth/refresh` — JSON `{refresh_token}`.
- `GET /auth/me` — current user.

## Profiles and feed

- `GET /profiles/{username}`; `PATCH /profiles/me`.
- `POST|DELETE /profiles/{username}/follow`.
- `POST /posts` — `{kind, caption, media_urls}`; supported kinds are post/reel/story metadata, though dedicated endpoints exist for stories and reels.
- `GET /posts/{post_id}`.
- `GET /feed` — chronological public/own posts; `GET /feed/following` — followed creators.
- `POST|DELETE /posts/{post_id}/like`.
- `POST /posts/{post_id}/comments`; `GET /posts/{post_id}/comments`.

## Stories and reels (metadata only)

- `POST /stories` — `{media_type, media_url?, text, background}`; stories expire after 24 hours.
- `GET /stories` — unexpired stories.
- `POST /reels` — `{caption, video_url, thumbnail_url?}`.
- `GET /reels` — newest reels metadata.

The API does not currently upload, scan, transcode or serve video files. Use trusted media URLs only until secure object-storage upload is implemented.

## Messaging (basic text only)

- `POST /messaging/messages` — `{recipient_id, text}`.
- `GET /messaging/conversations`.
- `GET /messaging/messages/{other_user_id}`.

These routes persist text messages and mark inbound messages read when history is opened. They do not implement real-time WebSockets, group chats, encryption beyond transport/storage controls, message requests, media/voice, reactions or push delivery.

## Search

- `GET /search?q=...&kind=all|users|posts|reels|hashtags&limit=20`.

## Not production-ready

Routes in the remaining feature modules may intentionally return `501 Not Implemented`. Check `documentation/STATUS.md`; the existence of a route or folder does not imply a working service.

# Feature implementation checklist

These files are scaffolds, not completed production implementations.

- [ ] Video uploads: multipart/resumable upload, file size/type validation, malware scanning, private object storage, thumbnails/transcoding, CDN delivery.
- [ ] Realtime messaging: WebSocket auth, persistence, read receipts, delivery status, block/report controls, Redis fan-out.
- [ ] Live streaming: provider/WebRTC integration, stream keys, moderation, recording/retention, viewer limits.
- [ ] Voice/video calling: WebRTC SDK, signaling, TURN/STUN, permissions, call state, abuse prevention.
- [ ] Notifications: in-app store, push provider, email provider, preferences, retries.
- [ ] Football communities: CRUD, membership/roles, feed, search, moderation, reports.
- [ ] Production: migrations/indexes, secrets, rate limits, backups, observability, security review, end-to-end tests.

Do not ship placeholder modules as working features.

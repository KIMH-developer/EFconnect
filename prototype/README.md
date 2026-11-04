# EFConnect Prototype (UI demo only)

Football First. Open to Everyone.

A clickable visual prototype. All data is fictional. There is no backend, and no real payments, messaging or live streaming.

## Run
Open `index.html` in a browser, or in VS Code use the Live Server extension (right-click index.html, Open with Live Server).

## Files
- index.html : page shell
- css/styles.css : EFConnect design system (cyan #19C8E6, violet #8055E8, navy #17233F, white)
- js/app.js : all screens, navigation and demo interactions

## Demo notes
- Admin screens show only after "Staff sign in (demo)" on the welcome screen.
- Later function definitions in app.js override earlier ones (built in layers). Clean this up when porting.
- Production plan: Flutter/Dart app, FastAPI backend, MongoDB, Redis, WebSockets, WebRTC, object storage and CDN.

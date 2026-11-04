from fastapi import APIRouter
from app.api.v1 import authentication, profiles, posts, feed, likes, comments, accounts, reels, stories, shares, saves, messaging, calls, live, notifications, search, pages, groups, events, football, creators, analytics, monetization, earnings, payouts, payments, privacy, moderation, settings
from app.api.v1 import media, communities, realtime

api_router = APIRouter()
for module in (authentication, profiles, posts, feed, likes, comments, accounts, reels, stories, shares, saves, messaging, calls, live, notifications, search, pages, groups, events, football, creators, analytics, monetization, earnings, payouts, payments, privacy, moderation, settings, media, communities, realtime):
    api_router.include_router(module.router)

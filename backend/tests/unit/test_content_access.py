from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

from fastapi import HTTPException

from app.services.content_access import can_view_post, get_viewable_post


class ContentAccessTests(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.viewer = {"_id": "viewer-id"}
        self.post = {
            "_id": "post-id",
            "author_id": "author-id",
            "caption": "Test post",
        }
        self.db = SimpleNamespace(
            users=SimpleNamespace(find_one=AsyncMock()),
            follows=SimpleNamespace(find_one=AsyncMock()),
            posts=SimpleNamespace(find_one=AsyncMock()),
        )

    async def test_author_can_view_own_post(self):
        self.post["author_id"] = "viewer-id"

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertTrue(allowed)
        self.db.users.find_one.assert_not_awaited()

    async def test_public_account_post_is_accessible(self):
        self.db.users.find_one.return_value = {
            "_id": "author-id",
            "status": "active",
            "is_private": False,
        }

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertTrue(allowed)
        self.db.follows.find_one.assert_not_awaited()

    async def test_approved_follower_can_view_private_account_post(self):
        self.db.users.find_one.return_value = {
            "_id": "author-id",
            "status": "active",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = {
            "follower_id": "viewer-id",
            "followee_id": "author-id",
        }

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertTrue(allowed)

    async def test_non_follower_cannot_view_private_account_post(self):
        self.db.users.find_one.return_value = {
            "_id": "author-id",
            "status": "active",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = None

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertFalse(allowed)

    async def test_pending_request_does_not_grant_access(self):
        self.db.users.find_one.return_value = {
            "_id": "author-id",
            "status": "active",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = None

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertFalse(allowed)

    async def test_inactive_author_content_is_not_accessible(self):
        self.db.users.find_one.return_value = None

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertFalse(allowed)
        self.db.follows.find_one.assert_not_awaited()

    async def test_explicitly_private_post_is_hidden_from_others(self):
        self.post["visibility"] = "private"

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertFalse(allowed)
        self.db.users.find_one.assert_not_awaited()

    async def test_missing_author_id_denies_access(self):
        self.post.pop("author_id")

        allowed = await can_view_post(self.db, self.viewer, self.post)

        self.assertFalse(allowed)

    async def test_get_viewable_post_returns_404_when_denied(self):
        self.db.posts.find_one.return_value = self.post
        self.db.users.find_one.return_value = {
            "_id": "author-id",
            "status": "active",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = None

        with self.assertRaises(HTTPException) as context:
            await get_viewable_post(
                self.db, self.viewer, "post-id"
            )

        self.assertEqual(context.exception.status_code, 404)



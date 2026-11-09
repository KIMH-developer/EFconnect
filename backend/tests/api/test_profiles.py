from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1 import profiles
from app.core.database import get_db
from app.core.permissions import get_current_user


class ProfileAPITests(unittest.TestCase):

    def setUp(self):
        self.user = {"_id": "viewer-id"}

        self.db = SimpleNamespace(
            users=SimpleNamespace(
                find_one=AsyncMock(),
                update_one=AsyncMock(),
            ),
            follows=SimpleNamespace(
                find_one=AsyncMock(),
                update_one=AsyncMock(),
                delete_one=AsyncMock(),
            ),
            follow_requests=SimpleNamespace(
                find_one=AsyncMock(),
            ),
            posts=SimpleNamespace(
                count_documents=AsyncMock(return_value=0),
            ),
        )

        self.app = FastAPI()
        self.app.include_router(profiles.router, prefix="/api/v1")
        self.app.dependency_overrides[get_current_user] = (
            lambda: self.user
        )
        self.app.dependency_overrides[get_db] = lambda: self.db
        self.client = TestClient(self.app)

    def tearDown(self):
        self.app.dependency_overrides.clear()
        self.client.close()

    def test_public_account_followed_immediately(self):
        self.db.users.find_one.return_value = {
            "_id": "target-id",
            "is_private": False,
        }
        self.db.follows.find_one.return_value = None

        with patch.object(
            profiles, "cancel_follow_request", new_callable=AsyncMock
        ):
            response = self.client.post("/api/v1/profiles/publicuser/follow")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "following")
        self.db.follows.update_one.assert_awaited_once()
        self.assertTrue(
            self.db.follows.update_one.await_args.kwargs["upsert"]
        )

    def test_private_account_creates_follow_request(self):
        self.db.users.find_one.return_value = {
            "_id": "target-id",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = None

        with patch.object(
            profiles, "create_follow_request", new_callable=AsyncMock
        ) as create_request:
            response = self.client.post("/api/v1/profiles/privateuser/follow")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "requested")
        create_request.assert_awaited_once_with(
            self.db, "viewer-id", "target-id"
        )
        self.db.follows.update_one.assert_not_awaited()

    def test_existing_follower_is_not_added_twice(self):
        self.db.users.find_one.return_value = {
            "_id": "target-id",
            "is_private": True,
        }
        self.db.follows.find_one.return_value = {
            "follower_id": "viewer-id",
            "followee_id": "target-id",
        }

        with patch.object(
            profiles, "create_follow_request", new_callable=AsyncMock
        ) as create_request:
            response = self.client.post("/api/v1/profiles/privateuser/follow")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "following")
        create_request.assert_not_awaited()
        self.db.follows.update_one.assert_not_awaited()

    def test_cannot_follow_self(self):
        self.db.users.find_one.return_value = {
            "_id": "viewer-id",
            "is_private": False,
        }

        response = self.client.post("/api/v1/profiles/myuser/follow")

        self.assertEqual(response.status_code, 422)
        self.db.follows.update_one.assert_not_awaited()

    def test_unfollow_preserves_approved_request_history(self):
        self.db.users.find_one.return_value = {"_id": "target-id"}

        with patch.object(
            profiles, "mark_follow_request_unfollowed",
            new_callable=AsyncMock,
        ) as mark_unfollowed, patch.object(
            profiles, "cancel_follow_request",
            new_callable=AsyncMock,
        ) as cancel_pending:
            response = self.client.delete(
                "/api/v1/profiles/privateuser/follow"
            )

        self.assertEqual(response.status_code, 204)
        self.db.follows.delete_one.assert_awaited_once()
        mark_unfollowed.assert_awaited_once_with(
            self.db, "viewer-id", "target-id"
        )
        cancel_pending.assert_awaited_once_with(
            self.db, "viewer-id", "target-id"
        )

    def test_profile_update_still_works(self):
        self.db.users.find_one.return_value = {
            "_id": "viewer-id",
            "display_name": "Updated Name",
        }

        response = self.client.patch(
            "/api/v1/profiles/me",
            json={"display_name": "Updated Name"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["display_name"], "Updated Name")
        self.db.users.update_one.assert_awaited_once()



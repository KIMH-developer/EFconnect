import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

from pymongo.errors import DuplicateKeyError

from app.repositories.follow_request_repository import (
    create_follow_request,
    list_incoming_requests,
    approve_follow_request,
    reject_follow_request,
    cancel_follow_request,
    mark_follow_request_unfollowed,
)


class FollowRequestRepositoryTests(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.db = SimpleNamespace(
            follow_requests=SimpleNamespace(
                insert_one=AsyncMock(),
                find_one=AsyncMock(),
                find_one_and_update=AsyncMock(),
                update_one=AsyncMock(),
                delete_one=AsyncMock(),
                find=unittest.mock.Mock(),
            ),
            follows=SimpleNamespace(
                update_one=AsyncMock(),
            ),
        )

    async def test_create_follow_request(self):
        self.db.follow_requests.insert_one.return_value = SimpleNamespace(
            inserted_id="request-1"
        )

        result = await create_follow_request(
            self.db, "requester-1", "target-1"
        )

        self.assertEqual(result["_id"], "request-1")
        self.assertEqual(result["status"], "pending")
        self.db.follow_requests.insert_one.assert_awaited_once()

    async def test_duplicate_pending_request_returns_existing(self):
        existing = {
            "_id": "request-1",
            "requester_id": "requester-1",
            "target_id": "target-1",
            "status": "pending",
        }
        self.db.follow_requests.insert_one.side_effect = DuplicateKeyError(
            "duplicate"
        )
        self.db.follow_requests.find_one.return_value = existing

        result = await create_follow_request(
            self.db, "requester-1", "target-1"
        )

        self.assertEqual(result, existing)
        self.db.follow_requests.find_one_and_update.assert_not_awaited()

    async def test_rejected_request_can_be_submitted_again(self):
        rejected = {
            "_id": "request-1",
            "requester_id": "requester-1",
            "target_id": "target-1",
            "status": "rejected",
        }
        retried = {**rejected, "status": "pending"}

        self.db.follow_requests.insert_one.side_effect = DuplicateKeyError(
            "duplicate"
        )
        self.db.follow_requests.find_one.return_value = rejected
        self.db.follow_requests.find_one_and_update.return_value = retried

        result = await create_follow_request(
            self.db, "requester-1", "target-1"
        )

        self.assertEqual(result["status"], "pending")
        self.db.follow_requests.find_one_and_update.assert_awaited_once()


    async def test_cancelled_request_can_be_submitted_again(self):
        cancelled = {
            "_id": "request-1",
            "requester_id": "requester-1",
            "target_id": "target-1",
            "status": "cancelled",
        }
        retried = {**cancelled, "status": "pending"}

        self.db.follow_requests.insert_one.side_effect = DuplicateKeyError(
            "duplicate"
        )
        self.db.follow_requests.find_one.return_value = cancelled
        self.db.follow_requests.find_one_and_update.return_value = retried

        result = await create_follow_request(
            self.db, "requester-1", "target-1"
        )

        self.assertEqual(result["status"], "pending")
        self.db.follow_requests.find_one_and_update.assert_awaited_once()
        query = self.db.follow_requests.find_one_and_update.await_args.args[0]
        self.assertEqual(
            query["status"],
            {"$in": ["rejected", "cancelled"]},
        )

    async def test_approve_follow_request(self):
        request = {
            "_id": "request-1",
            "requester_id": "requester-1",
            "target_id": "target-1",
            "status": "pending",
        }
        self.db.follow_requests.find_one_and_update.return_value = request

        result = await approve_follow_request(
            self.db, "request-1", "target-1"
        )

        self.assertTrue(result)
        self.db.follows.update_one.assert_awaited_once()

    async def test_approve_missing_or_wrong_owner_request(self):
        self.db.follow_requests.find_one_and_update.return_value = None

        result = await approve_follow_request(
            self.db, "request-1", "wrong-target"
        )

        self.assertFalse(result)
        self.db.follows.update_one.assert_not_awaited()

    async def test_reject_follow_request(self):
        self.db.follow_requests.update_one.return_value = SimpleNamespace(
            modified_count=1
        )

        result = await reject_follow_request(
            self.db, "request-1", "target-1"
        )

        self.assertTrue(result)
        self.db.follow_requests.update_one.assert_awaited_once()

    async def test_cancel_follow_request(self):
        self.db.follow_requests.delete_one.return_value = SimpleNamespace(
            deleted_count=1
        )

        result = await cancel_follow_request(
            self.db, "requester-1", "target-1"
        )

        self.assertTrue(result)
        self.db.follow_requests.delete_one.assert_awaited_once()


    async def test_approved_request_is_marked_cancelled_on_unfollow(self):
        self.db.follow_requests.update_one.return_value = SimpleNamespace(
            modified_count=1
        )

        result = await mark_follow_request_unfollowed(
            self.db, "requester-1", "target-1"
        )

        self.assertTrue(result)
        self.db.follow_requests.update_one.assert_awaited_once()
        query = self.db.follow_requests.update_one.await_args.args[0]
        self.assertEqual(query["status"], "approved")
        update = self.db.follow_requests.update_one.await_args.args[1]
        self.assertEqual(update["$set"]["status"], "cancelled")

    async def test_incoming_request_limit_must_be_valid(self):
        with self.assertRaises(ValueError):
            await list_incoming_requests(self.db, "target-1", limit=0)

        with self.assertRaises(ValueError):
            await list_incoming_requests(self.db, "target-1", limit=101)


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest.mock import AsyncMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1 import media
from app.core.database import get_db
from app.core.permissions import get_current_user
from app.services.r2_storage import R2StorageError


class MediaUploadTests(unittest.TestCase):

    def setUp(self):
        self.app = FastAPI()
        self.app.include_router(media.router, prefix="/api/v1")
        self.app.dependency_overrides[get_current_user] = (
            lambda: {"_id": "test-user-123"}
        )
        self.app.dependency_overrides[get_db] = lambda: object()
        self.client = TestClient(self.app)

    def tearDown(self):
        self.app.dependency_overrides.clear()
        self.client.close()

    def test_valid_jpeg_upload(self):
        record = {
            "_id": "media-test-id",
            "media_type": "image",
            "content_type": "image/jpeg",
            "size_bytes": 23,
            "status": "ready",
        }

        with patch.object(media, "upload_bytes") as storage, \
             patch.object(media, "create_media", new_callable=AsyncMock) as save:
            save.return_value = record

            response = self.client.post(
                "/api/v1/media/upload",
                files={"file": ("photo.jpg", b"\xff\xd8\xff" + b"\x00" * 20, "image/jpeg")},
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["media_type"], "image")
        storage.assert_called_once()
        save.assert_awaited_once()

    def test_unauthenticated_upload_rejected(self):
        self.app.dependency_overrides.pop(get_current_user)

        response = self.client.post(
            "/api/v1/media/upload",
            files={"file": ("photo.jpg", b"\xff\xd8\xff", "image/jpeg")},
        )

        self.assertEqual(response.status_code, 401)

    def test_fake_image_rejected(self):
        with patch.object(media, "upload_bytes") as storage:
            response = self.client.post(
                "/api/v1/media/upload",
                files={"file": ("fake.jpg", b"not-an-image", "image/jpeg")},
            )

        self.assertEqual(response.status_code, 415)
        storage.assert_not_called()

    def test_oversized_image_rejected(self):
        with patch.object(media, "MAX_IMAGE_BYTES", 8):
            response = self.client.post(
                "/api/v1/media/upload",
                files={"file": ("large.jpg", b"\xff\xd8\xff" + b"\x00" * 6, "image/jpeg")},
            )

        self.assertEqual(response.status_code, 413)

    def test_unsupported_file_rejected(self):
        response = self.client.post(
            "/api/v1/media/upload",
            files={"file": ("document.pdf", b"PDF data", "application/pdf")},
        )

        self.assertEqual(response.status_code, 415)

    def test_r2_failure_returns_service_unavailable(self):
        with patch.object(
            media, "upload_bytes",
            side_effect=R2StorageError("test failure"),
        ):
            response = self.client.post(
                "/api/v1/media/upload",
                files={"file": ("photo.jpg", b"\xff\xd8\xff" + b"\x00" * 20, "image/jpeg")},
            )

        self.assertEqual(response.status_code, 503)

    def test_metadata_failure_triggers_storage_cleanup(self):
        with patch.object(media, "upload_bytes"), \
             patch.object(
                 media, "create_media",
                 new_callable=AsyncMock,
                 side_effect=RuntimeError("test database failure"),
             ), \
             patch.object(media, "delete_object") as cleanup:

            response = self.client.post(
                "/api/v1/media/upload",
                files={"file": ("photo.jpg", b"\xff\xd8\xff" + b"\x00" * 20, "image/jpeg")},
            )

        self.assertEqual(response.status_code, 500)
        cleanup.assert_called_once()



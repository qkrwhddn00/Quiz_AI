import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse


User = get_user_model()


class MyPageViewTests(TestCase):
    def setUp(self):
        self._media_root = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(self._media_root, ignore_errors=True))
        self.override = override_settings(MEDIA_ROOT=self._media_root)
        self.override.enable()
        self.addCleanup(self.override.disable)

        self.user = User.objects.create_user(
            username="tester",
            password="strong-password",
            email="old@example.com",
            phone_number="010-1111-2222",
            age=20,
            status="college",
        )

    def test_mypage_requires_authentication(self):
        response = self.client.get(reverse("accounts:mypage"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith("/accounts/login"))

    def test_authenticated_user_can_update_profile(self):
        self.client.force_login(self.user)
        image_content = (
            b"\x47\x49\x46\x38\x39\x61\x02\x00\x02\x00\x80\x00\x00"
            b"\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,"
            b"\x00\x00\x00\x00\x02\x00\x02\x00\x00\x02\x02D\x01\x00;"
        )
        profile_image = SimpleUploadedFile(
            "avatar.gif", image_content, content_type="image/gif"
        )
        payload = {
            "email": "new@example.com",
            "phone_number": "010-1234-5678",
            "age": 25,
            "status": "teen",
            "profile_image": profile_image,
        }

        response = self.client.post(reverse("accounts:mypage"), data=payload, follow=True)

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, payload["email"])
        self.assertEqual(self.user.phone_number, payload["phone_number"])
        self.assertEqual(self.user.age, payload["age"])
        self.assertEqual(self.user.status, payload["status"])
        self.assertTrue(self.user.profile_image.name.endswith("avatar.gif"))

        messages = list(response.context.get("messages"))
        self.assertTrue(any("업데이트" in message.message for message in messages))

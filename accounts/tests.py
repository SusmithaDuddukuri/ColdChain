import io
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from apps.monitoring.models import ExcursionAlert


class SignInSignOutTests(TestCase):
    def setUp(self):
        User.objects.create_user("asha", password="Str0ng-pass-123")

    def test_dashboard_requires_sign_in(self):
        self.assertRedirects(self.client.get("/"), "/accounts/login/?next=/")

    def test_sign_in_and_out(self):
        response = self.client.post(reverse("login"), {"username": "asha", "password": "Str0ng-pass-123"})
        self.assertRedirects(response, "/")
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_wrong_password(self):
        response = self.client.post(reverse("login"), {"username": "asha", "password": "nope"})
        self.assertContains(response, "correct username and password")

    def test_sign_up(self):
        response = self.client.post(reverse("signup"), {
            "username": "ravi", "email": "ravi@example.com",
            "password1": "Another-pass-456", "password2": "Another-pass-456",
        })
        self.assertRedirects(response, "/")
        self.assertTrue(User.objects.filter(username="ravi", is_staff=False).exists())

    def test_profile_and_password_change(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        self.client.post(reverse("profile_edit"), {"first_name": "Asha", "last_name": "K", "email": "a@example.com"})
        self.assertEqual(User.objects.get(username="asha").first_name, "Asha")
        response = self.client.post(reverse("password_change"), {
            "old_password": "Str0ng-pass-123", "new_password1": "Changed-pass-789", "new_password2": "Changed-pass-789",
        })
        self.assertRedirects(response, reverse("profile"))

    def test_search_page(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        self.assertEqual(self.client.get(reverse("search"), {"q": "ab"}).status_code, 200)

    def test_about_is_public(self):
        self.assertContains(self.client.get(reverse("about")), "240 record types")

    def test_side_menu_lists_modules_only(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        response = self.client.get("/")
        self.assertContains(response, 'href="/fleet/"')
        self.assertNotContains(response, 'href="/fleet/vehicle/"')

    def test_needs_attention_has_a_working_open_link(self):
        alert = ExcursionAlert.objects.create(code="EX-1", name="Too warm", status="OPEN")
        self.client.login(username="asha", password="Str0ng-pass-123")
        response = self.client.get("/")
        self.assertContains(response, f'data-test="open-alert" href="{alert.get_absolute_url()}"')
        self.assertContains(self.client.get(alert.get_absolute_url()), "Too warm")

    def test_dashboard_uses_few_queries(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        with self.assertNumQueries(10):
            self.client.get("/")

    def test_profile_details_and_photo(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        buffer = io.BytesIO()
        Image.new("RGB", (20, 20), "blue").save(buffer, "PNG")
        with tempfile.TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            photo = SimpleUploadedFile("me.png", buffer.getvalue(), content_type="image/png")
            response = self.client.post(reverse("profile_edit"), {"job_title": "Dispatcher", "city": "Pune", "photo": photo})
            self.assertRedirects(response, reverse("profile"))
            self.assertContains(self.client.get(reverse("profile")), "Dispatcher")
            picture = self.client.get(reverse("avatar"))
            self.assertEqual(picture.status_code, 200)
            picture.close()
            self.client.post(reverse("profile_edit"), {"remove_photo": "on"})
            self.assertEqual(self.client.get(reverse("avatar")).status_code, 404)

    def test_fake_photo_is_rejected(self):
        self.client.login(username="asha", password="Str0ng-pass-123")
        fake = SimpleUploadedFile("x.png", b"not an image", content_type="image/png")
        response = self.client.post(reverse("profile_edit"), {"photo": fake})
        self.assertIn("photo", response.context["extra"].errors)

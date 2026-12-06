from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile

User = get_user_model()


class UserProfileTests(TestCase):
    def test_user_creation_automatically_creates_profile(self):
        user = User.objects.create_user(username="aysel", password="test-pass-12345")
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_registration_creates_account_and_profile(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "kamran",
                "email": "kamran@example.com",
                "password1": "Strong-test-pass-483!",
                "password2": "Strong-test-pass-483!",
            },
        )
        self.assertRedirects(response, reverse("login"))
        user = User.objects.get(username="kamran")
        self.assertTrue(Profile.objects.filter(user=user).exists())

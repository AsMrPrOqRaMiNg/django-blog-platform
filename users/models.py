from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="İstifadəçi",
    )
    avatar = models.ImageField("Profil şəkli", upload_to="avatars/", blank=True, null=True)
    bio = models.TextField("Haqqında", blank=True)
    github_url = models.URLField("GitHub", blank=True)
    linkedin_url = models.URLField("LinkedIn", blank=True)
    website_url = models.URLField("Veb-sayt", blank=True)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profillər"

    def __str__(self):
        return f"{self.user.username} profili"

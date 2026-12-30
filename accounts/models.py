from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Extra details a person can add about themselves."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    job_title = models.CharField("Job title", max_length=100, blank=True)
    organisation = models.CharField("Organisation", max_length=120, blank=True)
    phone = models.CharField("Phone", max_length=30, blank=True)
    city = models.CharField("City", max_length=80, blank=True)
    bio = models.TextField("About me", max_length=600, blank=True)
    photo = models.ImageField("Photo", upload_to="avatars/", blank=True)

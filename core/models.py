from django.conf import settings
from django.db import models


class ChangeLog(models.Model):
    """Who did what to which record."""

    model_label = models.CharField(max_length=80)
    object_id = models.PositiveBigIntegerField()
    record_text = models.CharField(max_length=220)
    action = models.CharField(max_length=20)
    changes = models.JSONField(default=list)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["model_label", "object_id"], name="changelog_record")]

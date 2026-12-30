from django.db import models
from django.urls import reverse


class NotificationChannel(models.Model):
    """Notification Channel record in the Notifications module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    provider_name = models.CharField("Provider name", max_length=200, blank=True)
    sender_id = models.CharField("Sender id", max_length=200, blank=True)
    daily_limit = models.IntegerField("Daily limit", null=True, blank=True)
    enabled = models.BooleanField("Enabled", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "notification channel"
        verbose_name_plural = "notification channels"
        indexes = [models.Index(fields=["status"], name="notification_chann_216_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("notifications:notification_channel_detail", args=[self.pk])

    def next_status(self):
        """Return the status that follows the current one, or None at the end."""
        order = list(self.Status.values)
        position = order.index(self.status)
        return order[position + 1] if position + 1 < len(order) else None

    def as_dict(self):
        return {
            "id": self.pk,
            "code": self.code,
            "name": self.name,
            "status": self.status,
            "provider_name": self.provider_name,
            "sender_id": self.sender_id,
            "daily_limit": self.daily_limit,
            "enabled": self.enabled,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

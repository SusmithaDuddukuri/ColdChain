from django.db import models
from django.urls import reverse

from .notification_channel import NotificationChannel


class EmailDispatch(models.Model):
    """Email Dispatch record in the Notifications module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(NotificationChannel, verbose_name="Notification Channel",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="email_dispatch_items")
    recipient_email = models.CharField("Recipient email", max_length=200, blank=True)
    subject_line = models.CharField("Subject line", max_length=200, blank=True)
    delivered = models.BooleanField("Delivered", default=False)
    retry_count = models.IntegerField("Retry count", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "email dispatch"
        verbose_name_plural = "email dispatches"
        indexes = [models.Index(fields=["status"], name="email_dispatch_218_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("notifications:email_dispatch_detail", args=[self.pk])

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
            "parent": self.parent_id,
            "recipient_email": self.recipient_email,
            "subject_line": self.subject_line,
            "delivered": self.delivered,
            "retry_count": self.retry_count,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

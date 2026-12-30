from django.db import models
from django.urls import reverse

from .notification_channel import NotificationChannel


class SmsDispatch(models.Model):
    """Sms Dispatch record in the Notifications module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(NotificationChannel, verbose_name="Notification Channel",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="sms_dispatch_items")
    phone_number = models.CharField("Phone number", max_length=200, blank=True)
    message_text = models.CharField("Message text", max_length=200, blank=True)
    delivered = models.BooleanField("Delivered", default=False)
    cost_inr = models.DecimalField("Cost (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "sms dispatch"
        verbose_name_plural = "sms dispatches"
        indexes = [models.Index(fields=["status"], name="sms_dispatch_219_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("notifications:sms_dispatch_detail", args=[self.pk])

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
            "phone_number": self.phone_number,
            "message_text": self.message_text,
            "delivered": self.delivered,
            "cost_inr": None if self.cost_inr is None else str(self.cost_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

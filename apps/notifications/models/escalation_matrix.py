from django.db import models
from django.urls import reverse

from .notification_channel import NotificationChannel


class EscalationMatrix(models.Model):
    """Escalation Matrix record in the Notifications module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(NotificationChannel, verbose_name="Notification Channel",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="escalation_matrix_items")
    level_number = models.IntegerField("Level number", null=True, blank=True)
    wait_minutes = models.IntegerField("Wait (minutes)", null=True, blank=True)
    contact_email = models.CharField("Contact email", max_length=200, blank=True)
    after_hours = models.BooleanField("After hours", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "escalation matrix"
        verbose_name_plural = "escalation matrixes"
        indexes = [models.Index(fields=["status"], name="escalation_matrix_221_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("notifications:escalation_matrix_detail", args=[self.pk])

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
            "level_number": self.level_number,
            "wait_minutes": self.wait_minutes,
            "contact_email": self.contact_email,
            "after_hours": self.after_hours,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

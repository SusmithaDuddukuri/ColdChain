from django.db import models
from django.urls import reverse

from .guard_post import GuardPost


class AccessCard(models.Model):
    """Access Card record in the Security module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(GuardPost, verbose_name="Guard Post",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="access_card_items")
    card_number = models.CharField("Card number", max_length=200, blank=True)
    holder_name = models.CharField("Holder name", max_length=200, blank=True)
    access_level = models.IntegerField("Access level", null=True, blank=True)
    expiry_date = models.DateField("Expiry date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "access card"
        verbose_name_plural = "access cards"
        indexes = [models.Index(fields=["status"], name="access_card_181_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("security:access_card_detail", args=[self.pk])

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
            "card_number": self.card_number,
            "holder_name": self.holder_name,
            "access_level": self.access_level,
            "expiry_date": None if self.expiry_date is None else str(self.expiry_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

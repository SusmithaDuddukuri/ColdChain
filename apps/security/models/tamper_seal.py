from django.db import models
from django.urls import reverse

from .guard_post import GuardPost


class TamperSeal(models.Model):
    """Tamper Seal record in the Security module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(GuardPost, verbose_name="Guard Post",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="tamper_seal_items")
    seal_number = models.CharField("Seal number", max_length=200, blank=True)
    applied_date = models.DateField("Applied date", null=True, blank=True)
    broken = models.BooleanField("Broken", default=False)
    applied_by = models.CharField("Applied by", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "tamper seal"
        verbose_name_plural = "tamper seals"
        indexes = [models.Index(fields=["status"], name="tamper_seal_184_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("security:tamper_seal_detail", args=[self.pk])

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
            "seal_number": self.seal_number,
            "applied_date": None if self.applied_date is None else str(self.applied_date),
            "broken": self.broken,
            "applied_by": self.applied_by,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

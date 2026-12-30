from django.db import models
from django.urls import reverse

from .vehicle import Vehicle


class TyreRecord(models.Model):
    """Tyre Record record in the Fleet module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Vehicle, verbose_name="Vehicle",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="tyre_record_items")
    tread_depth_mm = models.DecimalField("Tread depth mm", max_digits=14, decimal_places=2, null=True, blank=True)
    tyre_position = models.CharField("Tyre position", max_length=200, blank=True)
    fitted_km = models.IntegerField("Fitted (km)", null=True, blank=True)
    puncture_count = models.IntegerField("Puncture count", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "tyre record"
        verbose_name_plural = "tyre records"
        indexes = [models.Index(fields=["status"], name="tyre_record_4_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("fleet:tyre_record_detail", args=[self.pk])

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
            "tread_depth_mm": None if self.tread_depth_mm is None else str(self.tread_depth_mm),
            "tyre_position": self.tyre_position,
            "fitted_km": self.fitted_km,
            "puncture_count": self.puncture_count,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

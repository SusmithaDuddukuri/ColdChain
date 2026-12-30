from django.db import models
from django.urls import reverse

from .energy_meter import EnergyMeter


class RefrigerantLog(models.Model):
    """Refrigerant Log record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(EnergyMeter, verbose_name="Energy Meter",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="refrigerant_log_items")
    gas_name = models.CharField("Gas name", max_length=200, blank=True)
    added_kg = models.DecimalField("Added (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    recovered_kg = models.DecimalField("Recovered (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    leak_found = models.BooleanField("Leak found", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "refrigerant log"
        verbose_name_plural = "refrigerant logs"
        indexes = [models.Index(fields=["status"], name="refrigerant_log_174_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:refrigerant_log_detail", args=[self.pk])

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
            "gas_name": self.gas_name,
            "added_kg": None if self.added_kg is None else str(self.added_kg),
            "recovered_kg": None if self.recovered_kg is None else str(self.recovered_kg),
            "leak_found": self.leak_found,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

from django.db import models
from django.urls import reverse

from .energy_meter import EnergyMeter


class SolarArray(models.Model):
    """Solar Array record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(EnergyMeter, verbose_name="Energy Meter",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="solar_array_items")
    capacity_kwp = models.DecimalField("Capacity kwp", max_digits=14, decimal_places=2, null=True, blank=True)
    panel_count = models.IntegerField("Panel count", null=True, blank=True)
    tilt_degrees = models.DecimalField("Tilt degrees", max_digits=14, decimal_places=2, null=True, blank=True)
    net_metered = models.BooleanField("Net metered", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "solar array"
        verbose_name_plural = "solar arrays"
        indexes = [models.Index(fields=["status"], name="solar_array_170_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:solar_array_detail", args=[self.pk])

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
            "capacity_kwp": None if self.capacity_kwp is None else str(self.capacity_kwp),
            "panel_count": self.panel_count,
            "tilt_degrees": None if self.tilt_degrees is None else str(self.tilt_degrees),
            "net_metered": self.net_metered,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

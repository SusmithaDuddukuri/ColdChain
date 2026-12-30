from django.db import models
from django.urls import reverse

from .energy_meter import EnergyMeter


class BatteryBank(models.Model):
    """Battery Bank record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(EnergyMeter, verbose_name="Energy Meter",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="battery_bank_items")
    capacity_kwh = models.DecimalField("Capacity (kWh)", max_digits=14, decimal_places=2, null=True, blank=True)
    cycle_count = models.IntegerField("Cycle count", null=True, blank=True)
    health_percent = models.IntegerField("Health (%)", null=True, blank=True)
    chemistry_name = models.CharField("Chemistry name", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "battery bank"
        verbose_name_plural = "battery banks"
        indexes = [models.Index(fields=["status"], name="battery_bank_171_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:battery_bank_detail", args=[self.pk])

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
            "capacity_kwh": None if self.capacity_kwh is None else str(self.capacity_kwh),
            "cycle_count": self.cycle_count,
            "health_percent": self.health_percent,
            "chemistry_name": self.chemistry_name,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

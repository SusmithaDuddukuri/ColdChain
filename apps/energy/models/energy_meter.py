from django.db import models
from django.urls import reverse


class EnergyMeter(models.Model):
    """Energy Meter record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    meter_number = models.CharField("Meter number", max_length=200, blank=True)
    phase_count = models.IntegerField("Phase count", null=True, blank=True)
    max_load_kw = models.DecimalField("Max load (kW)", max_digits=14, decimal_places=2, null=True, blank=True)
    smart_meter = models.BooleanField("Smart meter", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "energy meter"
        verbose_name_plural = "energy meters"
        indexes = [models.Index(fields=["status"], name="energy_meter_168_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:energy_meter_detail", args=[self.pk])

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
            "meter_number": self.meter_number,
            "phase_count": self.phase_count,
            "max_load_kw": None if self.max_load_kw is None else str(self.max_load_kw),
            "smart_meter": self.smart_meter,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

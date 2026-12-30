from django.db import models
from django.urls import reverse

from .energy_meter import EnergyMeter


class ElectricVehicleCharge(models.Model):
    """Electric Vehicle Charge record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(EnergyMeter, verbose_name="Energy Meter",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="electric_vehicle_charge_items")
    vehicle_ref = models.CharField("Vehicle ref", max_length=200, blank=True)
    units_kwh = models.DecimalField("Units (kWh)", max_digits=14, decimal_places=2, null=True, blank=True)
    charge_minutes = models.IntegerField("Charge (minutes)", null=True, blank=True)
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
        verbose_name = "electric vehicle charge"
        verbose_name_plural = "electric vehicle charges"
        indexes = [models.Index(fields=["status"], name="electric_vehicle_c_175_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:electric_vehicle_charge_detail", args=[self.pk])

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
            "vehicle_ref": self.vehicle_ref,
            "units_kwh": None if self.units_kwh is None else str(self.units_kwh),
            "charge_minutes": self.charge_minutes,
            "cost_inr": None if self.cost_inr is None else str(self.cost_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

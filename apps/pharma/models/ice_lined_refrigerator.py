from django.db import models
from django.urls import reverse

from .vaccine_lot import VaccineLot


class IceLinedRefrigerator(models.Model):
    """Ice Lined Refrigerator record in the Pharma & Vaccines module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(VaccineLot, verbose_name="Vaccine Lot",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="ice_lined_refrigerator_items")
    capacity_litres = models.IntegerField("Capacity litres", null=True, blank=True)
    holdover_hours = models.IntegerField("Holdover hours", null=True, blank=True)
    current_temp_c = models.DecimalField("Current temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    solar_powered = models.BooleanField("Solar powered", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "ice lined refrigerator"
        verbose_name_plural = "ice lined refrigerators"
        indexes = [models.Index(fields=["status"], name="ice_lined_refriger_148_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("pharma:ice_lined_refrigerator_detail", args=[self.pk])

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
            "capacity_litres": self.capacity_litres,
            "holdover_hours": self.holdover_hours,
            "current_temp_c": None if self.current_temp_c is None else str(self.current_temp_c),
            "solar_powered": self.solar_powered,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

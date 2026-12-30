from django.db import models
from django.urls import reverse

from .warehouse import Warehouse


class FreezerUnit(models.Model):
    """Freezer Unit record in the Warehouses module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Warehouse, verbose_name="Warehouse",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="freezer_unit_items")
    min_temp_c = models.DecimalField("Min temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    compressor_kw = models.DecimalField("Compressor (kW)", max_digits=14, decimal_places=2, null=True, blank=True)
    defrost_hours = models.IntegerField("Defrost hours", null=True, blank=True)
    alarm_enabled = models.BooleanField("Alarm enabled", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "freezer unit"
        verbose_name_plural = "freezer units"
        indexes = [models.Index(fields=["status"], name="freezer_unit_14_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("warehouse:freezer_unit_detail", args=[self.pk])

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
            "min_temp_c": None if self.min_temp_c is None else str(self.min_temp_c),
            "compressor_kw": None if self.compressor_kw is None else str(self.compressor_kw),
            "defrost_hours": self.defrost_hours,
            "alarm_enabled": self.alarm_enabled,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

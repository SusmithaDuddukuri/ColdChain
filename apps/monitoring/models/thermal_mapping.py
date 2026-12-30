from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class ThermalMapping(models.Model):
    """Thermal Mapping record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="thermal_mapping_items")
    probe_count = models.IntegerField("Probe count", null=True, blank=True)
    hottest_c = models.DecimalField("Hottest (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    coldest_c = models.DecimalField("Coldest (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    study_days = models.IntegerField("Study days", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "thermal mapping"
        verbose_name_plural = "thermal mappings"
        indexes = [models.Index(fields=["status"], name="thermal_mapping_70_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:thermal_mapping_detail", args=[self.pk])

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
            "probe_count": self.probe_count,
            "hottest_c": None if self.hottest_c is None else str(self.hottest_c),
            "coldest_c": None if self.coldest_c is None else str(self.coldest_c),
            "study_days": self.study_days,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

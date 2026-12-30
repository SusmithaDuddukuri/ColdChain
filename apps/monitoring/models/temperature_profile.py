from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class TemperatureProfile(models.Model):
    """Temperature Profile record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="temperature_profile_items")
    min_temp_c = models.DecimalField("Min temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    max_temp_c = models.DecimalField("Max temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    max_excursion_minutes = models.IntegerField("Max excursion (minutes)", null=True, blank=True)
    freeze_sensitive = models.BooleanField("Freeze sensitive", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "temperature profile"
        verbose_name_plural = "temperature profiles"
        indexes = [models.Index(fields=["status"], name="temperature_profil_63_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:temperature_profile_detail", args=[self.pk])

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
            "max_temp_c": None if self.max_temp_c is None else str(self.max_temp_c),
            "max_excursion_minutes": self.max_excursion_minutes,
            "freeze_sensitive": self.freeze_sensitive,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

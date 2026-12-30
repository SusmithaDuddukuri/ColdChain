from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class HumiditySensor(models.Model):
    """Humidity Sensor record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        IN_SERVICE = "IN_SERVICE", "In Service"
        UNDER_REPAIR = "UNDER_REPAIR", "Under Repair"
        RETIRED = "RETIRED", "Retired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="humidity_sensor_items")
    serial_number = models.CharField("Serial number", max_length=200, blank=True)
    accuracy_percent = models.DecimalField("Accuracy (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    battery_percent = models.IntegerField("Battery (%)", null=True, blank=True)
    sample_seconds = models.IntegerField("Sample seconds", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "humidity sensor"
        verbose_name_plural = "humidity sensors"
        indexes = [models.Index(fields=["status"], name="humidity_sensor_61_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:humidity_sensor_detail", args=[self.pk])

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
            "serial_number": self.serial_number,
            "accuracy_percent": None if self.accuracy_percent is None else str(self.accuracy_percent),
            "battery_percent": self.battery_percent,
            "sample_seconds": self.sample_seconds,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

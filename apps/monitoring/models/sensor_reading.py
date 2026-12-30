from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class SensorReading(models.Model):
    """Sensor Reading record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="sensor_reading_items")
    temperature_c = models.DecimalField("Temperature (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    humidity_percent = models.DecimalField("Humidity (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    battery_percent = models.IntegerField("Battery (%)", null=True, blank=True)
    within_range = models.BooleanField("Within range", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "sensor reading"
        verbose_name_plural = "sensor readings"
        indexes = [models.Index(fields=["status"], name="sensor_reading_62_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:sensor_reading_detail", args=[self.pk])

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
            "temperature_c": None if self.temperature_c is None else str(self.temperature_c),
            "humidity_percent": None if self.humidity_percent is None else str(self.humidity_percent),
            "battery_percent": self.battery_percent,
            "within_range": self.within_range,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

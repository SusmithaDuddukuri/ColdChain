from django.db import models
from django.urls import reverse

from .temperature_sensor import TemperatureSensor


class DoorOpenEvent(models.Model):
    """Door Open Event record in the Temperature Monitoring module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(TemperatureSensor, verbose_name="Temperature Sensor",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="door_open_event_items")
    open_seconds = models.IntegerField("Open seconds", null=True, blank=True)
    temp_rise_c = models.DecimalField("Temp rise (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    door_label = models.CharField("Door label", max_length=200, blank=True)
    authorised = models.BooleanField("Authorised", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "door open event"
        verbose_name_plural = "door open events"
        indexes = [models.Index(fields=["status"], name="door_open_event_69_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("monitoring:door_open_event_detail", args=[self.pk])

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
            "open_seconds": self.open_seconds,
            "temp_rise_c": None if self.temp_rise_c is None else str(self.temp_rise_c),
            "door_label": self.door_label,
            "authorised": self.authorised,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

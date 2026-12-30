from django.db import models
from django.urls import reverse

from .route import Route


class TripPlan(models.Model):
    """Trip Plan record in the Routes module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(Route, verbose_name="Route",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="trip_plan_items")
    trip_date = models.DateField("Trip date", null=True, blank=True)
    planned_km = models.DecimalField("Planned (km)", max_digits=14, decimal_places=2, null=True, blank=True)
    driver_name = models.CharField("Driver name", max_length=200, blank=True)
    vehicle_ref = models.CharField("Vehicle ref", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "trip plan"
        verbose_name_plural = "trip plans"
        indexes = [models.Index(fields=["status"], name="trip_plan_52_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("routes:trip_plan_detail", args=[self.pk])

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
            "trip_date": None if self.trip_date is None else str(self.trip_date),
            "planned_km": None if self.planned_km is None else str(self.planned_km),
            "driver_name": self.driver_name,
            "vehicle_ref": self.vehicle_ref,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

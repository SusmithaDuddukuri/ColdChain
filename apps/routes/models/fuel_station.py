from django.db import models
from django.urls import reverse

from .route import Route


class FuelStation(models.Model):
    """Fuel Station record in the Routes module."""

    class Status(models.TextChoices):
        OPERATIONAL = "OPERATIONAL", "Operational"
        LIMITED = "LIMITED", "Limited"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPERATIONAL)
    parent = models.ForeignKey(Route, verbose_name="Route",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="fuel_station_items")
    highway_name = models.CharField("Highway name", max_length=200, blank=True)
    diesel_price_inr = models.DecimalField("Diesel price (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    open_all_day = models.BooleanField("Open all day", default=False)
    distance_from_route_km = models.DecimalField("Distance from route (km)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "fuel station"
        verbose_name_plural = "fuel stations"
        indexes = [models.Index(fields=["status"], name="fuel_station_58_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("routes:fuel_station_detail", args=[self.pk])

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
            "highway_name": self.highway_name,
            "diesel_price_inr": None if self.diesel_price_inr is None else str(self.diesel_price_inr),
            "open_all_day": self.open_all_day,
            "distance_from_route_km": None if self.distance_from_route_km is None else str(self.distance_from_route_km),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

from django.db import models
from django.urls import reverse


class Shipment(models.Model):
    """Shipment record in the Shipments module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    origin_city = models.CharField("Origin city", max_length=200, blank=True)
    destination_city = models.CharField("Destination city", max_length=200, blank=True)
    weight_kg = models.DecimalField("Weight (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    required_temp_c = models.DecimalField("Required temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "shipment"
        verbose_name_plural = "shipments"
        indexes = [models.Index(fields=["status"], name="shipment_36_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("shipments:shipment_detail", args=[self.pk])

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
            "origin_city": self.origin_city,
            "destination_city": self.destination_city,
            "weight_kg": None if self.weight_kg is None else str(self.weight_kg),
            "required_temp_c": None if self.required_temp_c is None else str(self.required_temp_c),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

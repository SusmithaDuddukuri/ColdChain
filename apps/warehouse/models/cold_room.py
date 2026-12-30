from django.db import models
from django.urls import reverse

from .warehouse import Warehouse


class ColdRoom(models.Model):
    """Cold Room record in the Warehouses module."""

    class Status(models.TextChoices):
        OPERATIONAL = "OPERATIONAL", "Operational"
        LIMITED = "LIMITED", "Limited"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPERATIONAL)
    parent = models.ForeignKey(Warehouse, verbose_name="Warehouse",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="cold_room_items")
    target_temp_c = models.DecimalField("Target temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    volume_m3 = models.DecimalField("Volume m3", max_digits=14, decimal_places=2, null=True, blank=True)
    rack_count = models.IntegerField("Rack count", null=True, blank=True)
    door_count = models.IntegerField("Door count", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "cold room"
        verbose_name_plural = "cold rooms"
        indexes = [models.Index(fields=["status"], name="cold_room_13_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("warehouse:cold_room_detail", args=[self.pk])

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
            "target_temp_c": None if self.target_temp_c is None else str(self.target_temp_c),
            "volume_m3": None if self.volume_m3 is None else str(self.volume_m3),
            "rack_count": self.rack_count,
            "door_count": self.door_count,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

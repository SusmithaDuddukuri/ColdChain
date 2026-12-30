from django.db import models
from django.urls import reverse

from .supplier import Supplier


class DryIceOrder(models.Model):
    """Dry Ice Order record in the Suppliers module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="dry_ice_order_items")
    quantity_kg = models.DecimalField("Quantity (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    pellet_size_mm = models.DecimalField("Pellet size mm", max_digits=14, decimal_places=2, null=True, blank=True)
    delivery_date = models.DateField("Delivery date", null=True, blank=True)
    price_inr = models.DecimalField("Price (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "dry ice order"
        verbose_name_plural = "dry ice orders"
        indexes = [models.Index(fields=["status"], name="dry_ice_order_114_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:dry_ice_order_detail", args=[self.pk])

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
            "quantity_kg": None if self.quantity_kg is None else str(self.quantity_kg),
            "pellet_size_mm": None if self.pellet_size_mm is None else str(self.pellet_size_mm),
            "delivery_date": None if self.delivery_date is None else str(self.delivery_date),
            "price_inr": None if self.price_inr is None else str(self.price_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

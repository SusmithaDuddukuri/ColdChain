from django.db import models
from django.urls import reverse

from .product import Product


class PackagingType(models.Model):
    """Packaging Type record in the Inventory module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Product, verbose_name="Product",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="packaging_type_items")
    material_name = models.CharField("Material name", max_length=200, blank=True)
    volume_litres = models.DecimalField("Volume litres", max_digits=14, decimal_places=2, null=True, blank=True)
    hold_hours = models.IntegerField("Hold hours", null=True, blank=True)
    reusable = models.BooleanField("Reusable", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "packaging type"
        verbose_name_plural = "packaging types"
        indexes = [models.Index(fields=["status"], name="packaging_type_31_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("inventory:packaging_type_detail", args=[self.pk])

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
            "material_name": self.material_name,
            "volume_litres": None if self.volume_litres is None else str(self.volume_litres),
            "hold_hours": self.hold_hours,
            "reusable": self.reusable,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

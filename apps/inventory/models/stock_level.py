from django.db import models
from django.urls import reverse

from .product import Product


class StockLevel(models.Model):
    """Stock Level record in the Inventory module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Product, verbose_name="Product",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="stock_level_items")
    on_hand_qty = models.IntegerField("On hand qty", null=True, blank=True)
    reserved_qty = models.IntegerField("Reserved qty", null=True, blank=True)
    reorder_qty = models.IntegerField("Reorder qty", null=True, blank=True)
    bin_code = models.CharField("Bin code", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "stock level"
        verbose_name_plural = "stock levels"
        indexes = [models.Index(fields=["status"], name="stock_level_27_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("inventory:stock_level_detail", args=[self.pk])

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
            "on_hand_qty": self.on_hand_qty,
            "reserved_qty": self.reserved_qty,
            "reorder_qty": self.reorder_qty,
            "bin_code": self.bin_code,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

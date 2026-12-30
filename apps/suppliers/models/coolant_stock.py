from django.db import models
from django.urls import reverse

from .supplier import Supplier


class CoolantStock(models.Model):
    """Coolant Stock record in the Suppliers module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="coolant_stock_items")
    gel_pack_count = models.IntegerField("Gel pack count", null=True, blank=True)
    phase_temp_c = models.DecimalField("Phase temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    pack_weight_g = models.IntegerField("Pack weight g", null=True, blank=True)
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
        verbose_name = "coolant stock"
        verbose_name_plural = "coolant stocks"
        indexes = [models.Index(fields=["status"], name="coolant_stock_115_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:coolant_stock_detail", args=[self.pk])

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
            "gel_pack_count": self.gel_pack_count,
            "phase_temp_c": None if self.phase_temp_c is None else str(self.phase_temp_c),
            "pack_weight_g": self.pack_weight_g,
            "reusable": self.reusable,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

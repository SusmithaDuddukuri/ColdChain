from django.db import models
from django.urls import reverse

from .service_workshop import ServiceWorkshop


class SparePart(models.Model):
    """Spare Part record in the Maintenance module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(ServiceWorkshop, verbose_name="Service Workshop",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="spare_part_items")
    part_number = models.CharField("Part number", max_length=200, blank=True)
    unit_cost_inr = models.DecimalField("Unit cost (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    stock_qty = models.IntegerField("Stock qty", null=True, blank=True)
    critical = models.BooleanField("Critical", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "spare part"
        verbose_name_plural = "spare parts"
        indexes = [models.Index(fields=["status"], name="spare_part_76_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:spare_part_detail", args=[self.pk])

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
            "part_number": self.part_number,
            "unit_cost_inr": None if self.unit_cost_inr is None else str(self.unit_cost_inr),
            "stock_qty": self.stock_qty,
            "critical": self.critical,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

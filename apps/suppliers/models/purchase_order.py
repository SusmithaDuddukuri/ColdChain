from django.db import models
from django.urls import reverse

from .supplier import Supplier


class PurchaseOrder(models.Model):
    """Purchase Order record in the Suppliers module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="purchase_order_items")
    total_inr = models.DecimalField("Total (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    expected_date = models.DateField("Expected date", null=True, blank=True)
    line_count = models.IntegerField("Line count", null=True, blank=True)
    advance_paid = models.BooleanField("Advance paid", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "purchase order"
        verbose_name_plural = "purchase orders"
        indexes = [models.Index(fields=["status"], name="purchase_order_111_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:purchase_order_detail", args=[self.pk])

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
            "total_inr": None if self.total_inr is None else str(self.total_inr),
            "expected_date": None if self.expected_date is None else str(self.expected_date),
            "line_count": self.line_count,
            "advance_paid": self.advance_paid,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

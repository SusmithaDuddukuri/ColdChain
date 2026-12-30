from django.db import models
from django.urls import reverse

from .product import Product


class ExpiryAlert(models.Model):
    """Expiry Alert record in the Inventory module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(Product, verbose_name="Product",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="expiry_alert_items")
    days_left = models.IntegerField("Days left", null=True, blank=True)
    affected_qty = models.IntegerField("Affected qty", null=True, blank=True)
    action_taken = models.CharField("Action taken", max_length=200, blank=True)
    disposal_needed = models.BooleanField("Disposal needed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "expiry alert"
        verbose_name_plural = "expiry alerts"
        indexes = [models.Index(fields=["status"], name="expiry_alert_29_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("inventory:expiry_alert_detail", args=[self.pk])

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
            "days_left": self.days_left,
            "affected_qty": self.affected_qty,
            "action_taken": self.action_taken,
            "disposal_needed": self.disposal_needed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

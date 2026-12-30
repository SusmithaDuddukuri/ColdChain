from django.db import models
from django.urls import reverse

from .shipment import Shipment


class FreightQuote(models.Model):
    """Freight Quote record in the Shipments module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(Shipment, verbose_name="Shipment",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="freight_quote_items")
    quoted_inr = models.DecimalField("Quoted (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    valid_until = models.DateField("Valid until", null=True, blank=True)
    transit_days = models.IntegerField("Transit days", null=True, blank=True)
    accepted = models.BooleanField("Accepted", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "freight quote"
        verbose_name_plural = "freight quotes"
        indexes = [models.Index(fields=["status"], name="freight_quote_46_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("shipments:freight_quote_detail", args=[self.pk])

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
            "quoted_inr": None if self.quoted_inr is None else str(self.quoted_inr),
            "valid_until": None if self.valid_until is None else str(self.valid_until),
            "transit_days": self.transit_days,
            "accepted": self.accepted,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

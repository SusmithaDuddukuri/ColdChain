from django.db import models
from django.urls import reverse

from .vehicle import Vehicle


class TripAllowance(models.Model):
    """Trip Allowance record in the Fleet module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Vehicle, verbose_name="Vehicle",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="trip_allowance_items")
    amount_inr = models.DecimalField("Amount (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    trip_days = models.IntegerField("Trip days", null=True, blank=True)
    approved = models.BooleanField("Approved", default=False)
    payment_mode = models.CharField("Payment mode", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "trip allowance"
        verbose_name_plural = "trip allowances"
        indexes = [models.Index(fields=["status"], name="trip_allowance_8_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("fleet:trip_allowance_detail", args=[self.pk])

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
            "amount_inr": None if self.amount_inr is None else str(self.amount_inr),
            "trip_days": self.trip_days,
            "approved": self.approved,
            "payment_mode": self.payment_mode,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

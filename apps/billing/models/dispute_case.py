from django.db import models
from django.urls import reverse

from .invoice import Invoice


class DisputeCase(models.Model):
    """Dispute Case record in the Billing module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(Invoice, verbose_name="Invoice",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="dispute_case_items")
    invoice_ref = models.CharField("Invoice ref", max_length=200, blank=True)
    disputed_inr = models.DecimalField("Disputed (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    resolution_text = models.CharField("Resolution text", max_length=200, blank=True)
    escalated = models.BooleanField("Escalated", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "dispute case"
        verbose_name_plural = "dispute cases"
        indexes = [models.Index(fields=["status"], name="dispute_case_141_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("billing:dispute_case_detail", args=[self.pk])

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
            "invoice_ref": self.invoice_ref,
            "disputed_inr": None if self.disputed_inr is None else str(self.disputed_inr),
            "resolution_text": self.resolution_text,
            "escalated": self.escalated,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

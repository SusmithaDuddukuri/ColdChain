from django.db import models
from django.urls import reverse

from .invoice import Invoice


class PaymentTerm(models.Model):
    """Payment Term record in the Billing module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Invoice, verbose_name="Invoice",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="payment_term_items")
    due_days = models.IntegerField("Due days", null=True, blank=True)
    discount_percent = models.DecimalField("Discount (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    grace_days = models.IntegerField("Grace days", null=True, blank=True)
    late_fee_inr = models.DecimalField("Late fee (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "payment term"
        verbose_name_plural = "payment terms"
        indexes = [models.Index(fields=["status"], name="payment_term_140_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("billing:payment_term_detail", args=[self.pk])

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
            "due_days": self.due_days,
            "discount_percent": None if self.discount_percent is None else str(self.discount_percent),
            "grace_days": self.grace_days,
            "late_fee_inr": None if self.late_fee_inr is None else str(self.late_fee_inr),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

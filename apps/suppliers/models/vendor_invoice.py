from django.db import models
from django.urls import reverse

from .supplier import Supplier


class VendorInvoice(models.Model):
    """Vendor Invoice record in the Suppliers module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="vendor_invoice_items")
    invoice_amount_inr = models.DecimalField("Invoice amount (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    due_date = models.DateField("Due date", null=True, blank=True)
    tax_inr = models.DecimalField("Tax (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    paid = models.BooleanField("Paid", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "vendor invoice"
        verbose_name_plural = "vendor invoices"
        indexes = [models.Index(fields=["status"], name="vendor_invoice_117_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:vendor_invoice_detail", args=[self.pk])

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
            "invoice_amount_inr": None if self.invoice_amount_inr is None else str(self.invoice_amount_inr),
            "due_date": None if self.due_date is None else str(self.due_date),
            "tax_inr": None if self.tax_inr is None else str(self.tax_inr),
            "paid": self.paid,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

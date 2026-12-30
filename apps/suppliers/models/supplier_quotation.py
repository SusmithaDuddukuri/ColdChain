from django.db import models
from django.urls import reverse

from .supplier import Supplier


class SupplierQuotation(models.Model):
    """Supplier Quotation record in the Suppliers module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="supplier_quotation_items")
    quoted_inr = models.DecimalField("Quoted (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    lead_days = models.IntegerField("Lead days", null=True, blank=True)
    valid_until = models.DateField("Valid until", null=True, blank=True)
    selected = models.BooleanField("Selected", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "supplier quotation"
        verbose_name_plural = "supplier quotations"
        indexes = [models.Index(fields=["status"], name="supplier_quotation_112_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:supplier_quotation_detail", args=[self.pk])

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
            "lead_days": self.lead_days,
            "valid_until": None if self.valid_until is None else str(self.valid_until),
            "selected": self.selected,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

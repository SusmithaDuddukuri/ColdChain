from django.db import models
from django.urls import reverse

from .supplier import Supplier


class SupplierContract(models.Model):
    """Supplier Contract record in the Suppliers module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="supplier_contract_items")
    start_date = models.DateField("Start date", null=True, blank=True)
    end_date = models.DateField("End date", null=True, blank=True)
    value_inr = models.DecimalField("Value (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    auto_renew = models.BooleanField("Auto renew", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "supplier contract"
        verbose_name_plural = "supplier contracts"
        indexes = [models.Index(fields=["status"], name="supplier_contract_109_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:supplier_contract_detail", args=[self.pk])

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
            "start_date": None if self.start_date is None else str(self.start_date),
            "end_date": None if self.end_date is None else str(self.end_date),
            "value_inr": None if self.value_inr is None else str(self.value_inr),
            "auto_renew": self.auto_renew,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

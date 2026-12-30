from django.db import models
from django.urls import reverse

from .invoice import Invoice


class ChargeCode(models.Model):
    """Charge Code record in the Billing module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Invoice, verbose_name="Invoice",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="charge_code_items")
    unit_rate_inr = models.DecimalField("Unit rate (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    tax_percent = models.DecimalField("Tax (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    unit_basis = models.CharField("Unit basis", max_length=200, blank=True)
    surcharge = models.BooleanField("Surcharge", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "charge code"
        verbose_name_plural = "charge codes"
        indexes = [models.Index(fields=["status"], name="charge_code_135_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("billing:charge_code_detail", args=[self.pk])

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
            "unit_rate_inr": None if self.unit_rate_inr is None else str(self.unit_rate_inr),
            "tax_percent": None if self.tax_percent is None else str(self.tax_percent),
            "unit_basis": self.unit_basis,
            "surcharge": self.surcharge,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

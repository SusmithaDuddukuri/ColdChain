from django.db import models
from django.urls import reverse

from .service_workshop import ServiceWorkshop


class WarrantyClaim(models.Model):
    """Warranty Claim record in the Maintenance module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(ServiceWorkshop, verbose_name="Service Workshop",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="warranty_claim_items")
    asset_ref = models.CharField("Asset ref", max_length=200, blank=True)
    claim_inr = models.DecimalField("Claim (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    vendor_ref = models.CharField("Vendor ref", max_length=200, blank=True)
    settled = models.BooleanField("Settled", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "warranty claim"
        verbose_name_plural = "warranty claims"
        indexes = [models.Index(fields=["status"], name="warranty_claim_80_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("maintenance:warranty_claim_detail", args=[self.pk])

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
            "asset_ref": self.asset_ref,
            "claim_inr": None if self.claim_inr is None else str(self.claim_inr),
            "vendor_ref": self.vendor_ref,
            "settled": self.settled,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

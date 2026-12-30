from django.db import models
from django.urls import reverse

from .document_folder import DocumentFolder


class InsurancePolicy(models.Model):
    """Insurance Policy record in the Documents module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(DocumentFolder, verbose_name="Document Folder",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="insurance_policy_items")
    insurer_name = models.CharField("Insurer name", max_length=200, blank=True)
    cover_inr = models.DecimalField("Cover (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    premium_inr = models.DecimalField("Premium (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    expiry_date = models.DateField("Expiry date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "insurance policy"
        verbose_name_plural = "insurance policies"
        indexes = [models.Index(fields=["status"], name="insurance_policy_209_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("documents:insurance_policy_detail", args=[self.pk])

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
            "insurer_name": self.insurer_name,
            "cover_inr": None if self.cover_inr is None else str(self.cover_inr),
            "premium_inr": None if self.premium_inr is None else str(self.premium_inr),
            "expiry_date": None if self.expiry_date is None else str(self.expiry_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

from django.db import models
from django.urls import reverse

from .supplier import Supplier


class SupplierAudit(models.Model):
    """Supplier Audit record in the Suppliers module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Supplier, verbose_name="Supplier",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="supplier_audit_items")
    score_percent = models.IntegerField("Score (%)", null=True, blank=True)
    auditor_name = models.CharField("Auditor name", max_length=200, blank=True)
    passed = models.BooleanField("Passed", default=False)
    next_due_date = models.DateField("Next due date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "supplier audit"
        verbose_name_plural = "supplier audits"
        indexes = [models.Index(fields=["status"], name="supplier_audit_113_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("suppliers:supplier_audit_detail", args=[self.pk])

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
            "score_percent": self.score_percent,
            "auditor_name": self.auditor_name,
            "passed": self.passed,
            "next_due_date": None if self.next_due_date is None else str(self.next_due_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

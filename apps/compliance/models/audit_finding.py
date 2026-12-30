from django.db import models
from django.urls import reverse

from .regulatory_standard import RegulatoryStandard


class AuditFinding(models.Model):
    """Audit Finding record in the Compliance module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(RegulatoryStandard, verbose_name="Regulatory Standard",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="audit_finding_items")
    severity_score = models.IntegerField("Severity score", null=True, blank=True)
    clause_ref = models.CharField("Clause ref", max_length=200, blank=True)
    due_date = models.DateField("Due date", null=True, blank=True)
    closed = models.BooleanField("Closed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "audit finding"
        verbose_name_plural = "audit findings"
        indexes = [models.Index(fields=["status"], name="audit_finding_86_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("compliance:audit_finding_detail", args=[self.pk])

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
            "severity_score": self.severity_score,
            "clause_ref": self.clause_ref,
            "due_date": None if self.due_date is None else str(self.due_date),
            "closed": self.closed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

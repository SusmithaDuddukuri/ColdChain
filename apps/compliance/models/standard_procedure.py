from django.db import models
from django.urls import reverse

from .regulatory_standard import RegulatoryStandard


class StandardProcedure(models.Model):
    """Standard Procedure record in the Compliance module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(RegulatoryStandard, verbose_name="Regulatory Standard",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="standard_procedure_items")
    version_label = models.CharField("Version label", max_length=200, blank=True)
    department_name = models.CharField("Department name", max_length=200, blank=True)
    review_date = models.DateField("Review date", null=True, blank=True)
    page_count = models.IntegerField("Page count", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "standard procedure"
        verbose_name_plural = "standard procedures"
        indexes = [models.Index(fields=["status"], name="standard_procedure_88_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("compliance:standard_procedure_detail", args=[self.pk])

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
            "version_label": self.version_label,
            "department_name": self.department_name,
            "review_date": None if self.review_date is None else str(self.review_date),
            "page_count": self.page_count,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

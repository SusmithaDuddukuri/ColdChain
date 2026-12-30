from django.db import models
from django.urls import reverse

from .kpi_definition import KpiDefinition


class ExportJob(models.Model):
    """Export Job record in the Analytics module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(KpiDefinition, verbose_name="Kpi Definition",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="export_job_items")
    file_format = models.CharField("File format", max_length=200, blank=True)
    row_count = models.IntegerField("Row count", null=True, blank=True)
    requested_by = models.CharField("Requested by", max_length=200, blank=True)
    completed = models.BooleanField("Completed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "export job"
        verbose_name_plural = "export jobs"
        indexes = [models.Index(fields=["status"], name="export_job_203_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:export_job_detail", args=[self.pk])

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
            "file_format": self.file_format,
            "row_count": self.row_count,
            "requested_by": self.requested_by,
            "completed": self.completed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

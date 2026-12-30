from django.db import models
from django.urls import reverse

from .kpi_definition import KpiDefinition


class KpiSnapshot(models.Model):
    """Kpi Snapshot record in the Analytics module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(KpiDefinition, verbose_name="Kpi Definition",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="kpi_snapshot_items")
    kpi_ref = models.CharField("Kpi ref", max_length=200, blank=True)
    actual_value = models.DecimalField("Actual value", max_digits=14, decimal_places=2, null=True, blank=True)
    target_value = models.DecimalField("Target value", max_digits=14, decimal_places=2, null=True, blank=True)
    on_target = models.BooleanField("On target", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "kpi snapshot"
        verbose_name_plural = "kpi snapshots"
        indexes = [models.Index(fields=["status"], name="kpi_snapshot_193_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:kpi_snapshot_detail", args=[self.pk])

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
            "kpi_ref": self.kpi_ref,
            "actual_value": None if self.actual_value is None else str(self.actual_value),
            "target_value": None if self.target_value is None else str(self.target_value),
            "on_target": self.on_target,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

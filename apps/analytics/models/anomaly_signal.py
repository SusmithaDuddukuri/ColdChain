from django.db import models
from django.urls import reverse

from .kpi_definition import KpiDefinition


class AnomalySignal(models.Model):
    """Anomaly Signal record in the Analytics module."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        INVESTIGATING = "INVESTIGATING", "Investigating"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.OPEN)
    parent = models.ForeignKey(KpiDefinition, verbose_name="Kpi Definition",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="anomaly_signal_items")
    signal_source = models.CharField("Signal source", max_length=200, blank=True)
    anomaly_score = models.DecimalField("Anomaly score", max_digits=14, decimal_places=2, null=True, blank=True)
    false_positive = models.BooleanField("False positive", default=False)
    reviewed_by = models.CharField("Reviewed by", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "anomaly signal"
        verbose_name_plural = "anomaly signals"
        indexes = [models.Index(fields=["status"], name="anomaly_signal_201_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:anomaly_signal_detail", args=[self.pk])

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
            "signal_source": self.signal_source,
            "anomaly_score": None if self.anomaly_score is None else str(self.anomaly_score),
            "false_positive": self.false_positive,
            "reviewed_by": self.reviewed_by,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

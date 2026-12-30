from django.db import models
from django.urls import reverse

from .kpi_definition import KpiDefinition


class DashboardWidget(models.Model):
    """Dashboard Widget record in the Analytics module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(KpiDefinition, verbose_name="Kpi Definition",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="dashboard_widget_items")
    chart_type = models.CharField("Chart type", max_length=200, blank=True)
    data_source = models.CharField("Data source", max_length=200, blank=True)
    refresh_minutes = models.IntegerField("Refresh (minutes)", null=True, blank=True)
    column_span = models.IntegerField("Column span", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "dashboard widget"
        verbose_name_plural = "dashboard widgets"
        indexes = [models.Index(fields=["status"], name="dashboard_widget_195_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:dashboard_widget_detail", args=[self.pk])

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
            "chart_type": self.chart_type,
            "data_source": self.data_source,
            "refresh_minutes": self.refresh_minutes,
            "column_span": self.column_span,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

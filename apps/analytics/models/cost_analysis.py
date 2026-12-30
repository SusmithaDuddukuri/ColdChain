from django.db import models
from django.urls import reverse

from .kpi_definition import KpiDefinition


class CostAnalysis(models.Model):
    """Cost Analysis record in the Analytics module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(KpiDefinition, verbose_name="Kpi Definition",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="cost_analysis_items")
    lane_name = models.CharField("Lane name", max_length=200, blank=True)
    cost_per_kg_inr = models.DecimalField("Cost per kg (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    volume_kg = models.DecimalField("Volume (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    margin_percent = models.DecimalField("Margin (%)", max_digits=14, decimal_places=2, null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "cost analysis"
        verbose_name_plural = "cost analysises"
        indexes = [models.Index(fields=["status"], name="cost_analysis_198_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:cost_analysis_detail", args=[self.pk])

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
            "lane_name": self.lane_name,
            "cost_per_kg_inr": None if self.cost_per_kg_inr is None else str(self.cost_per_kg_inr),
            "volume_kg": None if self.volume_kg is None else str(self.volume_kg),
            "margin_percent": None if self.margin_percent is None else str(self.margin_percent),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

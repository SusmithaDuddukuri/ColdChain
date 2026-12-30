from django.db import models
from django.urls import reverse


class KpiDefinition(models.Model):
    """Kpi Definition record in the Analytics module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        EXPIRED = "EXPIRED", "Expired"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    unit_label = models.CharField("Unit label", max_length=200, blank=True)
    target_value = models.DecimalField("Target value", max_digits=14, decimal_places=2, null=True, blank=True)
    warning_value = models.DecimalField("Warning value", max_digits=14, decimal_places=2, null=True, blank=True)
    higher_is_better = models.BooleanField("Higher is better", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "kpi definition"
        verbose_name_plural = "kpi definitions"
        indexes = [models.Index(fields=["status"], name="kpi_definition_192_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("analytics:kpi_definition_detail", args=[self.pk])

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
            "unit_label": self.unit_label,
            "target_value": None if self.target_value is None else str(self.target_value),
            "warning_value": None if self.warning_value is None else str(self.warning_value),
            "higher_is_better": self.higher_is_better,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

from django.db import models
from django.urls import reverse

from .invoice import Invoice


class BudgetLine(models.Model):
    """Budget Line record in the Billing module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(Invoice, verbose_name="Invoice",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="budget_line_items")
    cost_centre = models.CharField("Cost centre", max_length=200, blank=True)
    budget_inr = models.DecimalField("Budget (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    spent_inr = models.DecimalField("Spent (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    fiscal_year = models.IntegerField("Fiscal year", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "budget line"
        verbose_name_plural = "budget lines"
        indexes = [models.Index(fields=["status"], name="budget_line_142_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("billing:budget_line_detail", args=[self.pk])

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
            "cost_centre": self.cost_centre,
            "budget_inr": None if self.budget_inr is None else str(self.budget_inr),
            "spent_inr": None if self.spent_inr is None else str(self.spent_inr),
            "fiscal_year": self.fiscal_year,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

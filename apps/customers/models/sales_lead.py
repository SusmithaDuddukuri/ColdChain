from django.db import models
from django.urls import reverse

from .customer import Customer


class SalesLead(models.Model):
    """Sales Lead record in the Customers module."""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONFIRMED = "CONFIRMED", "Confirmed"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.NEW)
    parent = models.ForeignKey(Customer, verbose_name="Customer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="sales_lead_items")
    company_name = models.CharField("Company name", max_length=200, blank=True)
    expected_inr = models.DecimalField("Expected (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    probability_percent = models.IntegerField("Probability (%)", null=True, blank=True)
    next_call_date = models.DateField("Next call date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "sales lead"
        verbose_name_plural = "sales leads"
        indexes = [models.Index(fields=["status"], name="sales_lead_104_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("customers:sales_lead_detail", args=[self.pk])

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
            "company_name": self.company_name,
            "expected_inr": None if self.expected_inr is None else str(self.expected_inr),
            "probability_percent": self.probability_percent,
            "next_call_date": None if self.next_call_date is None else str(self.next_call_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

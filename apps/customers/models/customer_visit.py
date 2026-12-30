from django.db import models
from django.urls import reverse

from .customer import Customer


class CustomerVisit(models.Model):
    """Customer Visit record in the Customers module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Customer, verbose_name="Customer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="customer_visit_items")
    visited_by = models.CharField("Visited by", max_length=200, blank=True)
    purpose_text = models.CharField("Purpose text", max_length=200, blank=True)
    duration_minutes = models.IntegerField("Duration (minutes)", null=True, blank=True)
    next_visit_date = models.DateField("Next visit date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "customer visit"
        verbose_name_plural = "customer visits"
        indexes = [models.Index(fields=["status"], name="customer_visit_107_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("customers:customer_visit_detail", args=[self.pk])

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
            "visited_by": self.visited_by,
            "purpose_text": self.purpose_text,
            "duration_minutes": self.duration_minutes,
            "next_visit_date": None if self.next_visit_date is None else str(self.next_visit_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

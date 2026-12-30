from django.db import models
from django.urls import reverse

from .employee import Employee


class PerformanceReview(models.Model):
    """Performance Review record in the Workforce module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Employee, verbose_name="Employee",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="performance_review_items")
    employee_ref = models.CharField("Employee ref", max_length=200, blank=True)
    rating_value = models.IntegerField("Rating value", null=True, blank=True)
    reviewer_name = models.CharField("Reviewer name", max_length=200, blank=True)
    goals_text = models.CharField("Goals text", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "performance review"
        verbose_name_plural = "performance reviews"
        indexes = [models.Index(fields=["status"], name="performance_review_129_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("workforce:performance_review_detail", args=[self.pk])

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
            "employee_ref": self.employee_ref,
            "rating_value": self.rating_value,
            "reviewer_name": self.reviewer_name,
            "goals_text": self.goals_text,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

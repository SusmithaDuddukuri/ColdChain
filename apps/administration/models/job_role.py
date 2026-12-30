from django.db import models
from django.urls import reverse

from .branch import Branch


class JobRole(models.Model):
    """Job Role record in the Administration module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(Branch, verbose_name="Branch",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="job_role_items")
    grade_level = models.IntegerField("Grade level", null=True, blank=True)
    permission_summary = models.CharField("Permission summary", max_length=200, blank=True)
    approval_limit_inr = models.DecimalField("Approval limit (₹)", max_digits=14, decimal_places=2, null=True, blank=True)
    managerial = models.BooleanField("Managerial", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "job role"
        verbose_name_plural = "job roles"
        indexes = [models.Index(fields=["status"], name="job_role_230_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("administration:job_role_detail", args=[self.pk])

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
            "grade_level": self.grade_level,
            "permission_summary": self.permission_summary,
            "approval_limit_inr": None if self.approval_limit_inr is None else str(self.approval_limit_inr),
            "managerial": self.managerial,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

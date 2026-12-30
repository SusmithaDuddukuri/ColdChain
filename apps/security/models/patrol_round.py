from django.db import models
from django.urls import reverse

from .guard_post import GuardPost


class PatrolRound(models.Model):
    """Patrol Round record in the Security module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(GuardPost, verbose_name="Guard Post",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="patrol_round_items")
    guard_name = models.CharField("Guard name", max_length=200, blank=True)
    checkpoint_count = models.IntegerField("Checkpoint count", null=True, blank=True)
    missed_count = models.IntegerField("Missed count", null=True, blank=True)
    duration_minutes = models.IntegerField("Duration (minutes)", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "patrol round"
        verbose_name_plural = "patrol rounds"
        indexes = [models.Index(fields=["status"], name="patrol_round_190_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("security:patrol_round_detail", args=[self.pk])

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
            "guard_name": self.guard_name,
            "checkpoint_count": self.checkpoint_count,
            "missed_count": self.missed_count,
            "duration_minutes": self.duration_minutes,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

from django.db import models
from django.urls import reverse

from .branch import Branch


class BackupRecord(models.Model):
    """Backup Record record in the Administration module."""

    class Status(models.TextChoices):
        RECORDED = "RECORDED", "Recorded"
        REVIEWED = "REVIEWED", "Reviewed"
        VERIFIED = "VERIFIED", "Verified"
        ARCHIVED = "ARCHIVED", "Archived"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.RECORDED)
    parent = models.ForeignKey(Branch, verbose_name="Branch",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="backup_record_items")
    size_mb = models.IntegerField("Size mb", null=True, blank=True)
    duration_seconds = models.IntegerField("Duration seconds", null=True, blank=True)
    storage_location = models.CharField("Storage location", max_length=200, blank=True)
    verified = models.BooleanField("Verified", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "backup record"
        verbose_name_plural = "backup records"
        indexes = [models.Index(fields=["status"], name="backup_record_237_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("administration:backup_record_detail", args=[self.pk])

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
            "size_mb": self.size_mb,
            "duration_seconds": self.duration_seconds,
            "storage_location": self.storage_location,
            "verified": self.verified,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

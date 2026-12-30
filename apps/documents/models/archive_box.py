from django.db import models
from django.urls import reverse

from .document_folder import DocumentFolder


class ArchiveBox(models.Model):
    """Archive Box record in the Documents module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    parent = models.ForeignKey(DocumentFolder, verbose_name="Document Folder",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="archive_box_items")
    box_number = models.CharField("Box number", max_length=200, blank=True)
    shelf_code = models.CharField("Shelf code", max_length=200, blank=True)
    file_count = models.IntegerField("File count", null=True, blank=True)
    destroy_after = models.DateField("Destroy after", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "archive box"
        verbose_name_plural = "archive boxes"
        indexes = [models.Index(fields=["status"], name="archive_box_212_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("documents:archive_box_detail", args=[self.pk])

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
            "box_number": self.box_number,
            "shelf_code": self.shelf_code,
            "file_count": self.file_count,
            "destroy_after": None if self.destroy_after is None else str(self.destroy_after),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

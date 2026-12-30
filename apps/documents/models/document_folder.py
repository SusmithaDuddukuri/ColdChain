from django.db import models
from django.urls import reverse


class DocumentFolder(models.Model):
    """Document Folder record in the Documents module."""

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        ON_HOLD = "ON_HOLD", "On Hold"
        DISCONTINUED = "DISCONTINUED", "Discontinued"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.ACTIVE)
    folder_path = models.CharField("Folder path", max_length=200, blank=True)
    owner_team = models.CharField("Owner team", max_length=200, blank=True)
    retention_years = models.IntegerField("Retention years", null=True, blank=True)
    restricted = models.BooleanField("Restricted", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "document folder"
        verbose_name_plural = "document folders"
        indexes = [models.Index(fields=["status"], name="document_folder_204_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("documents:document_folder_detail", args=[self.pk])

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
            "folder_path": self.folder_path,
            "owner_team": self.owner_team,
            "retention_years": self.retention_years,
            "restricted": self.restricted,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

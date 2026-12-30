from django.db import models
from django.urls import reverse

from .document_folder import DocumentFolder


class Manifest(models.Model):
    """Manifest record in the Documents module."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        CLOSED = "CLOSED", "Closed"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.DRAFT)
    parent = models.ForeignKey(DocumentFolder, verbose_name="Document Folder",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="manifest_items")
    vehicle_ref = models.CharField("Vehicle ref", max_length=200, blank=True)
    package_count = models.IntegerField("Package count", null=True, blank=True)
    total_kg = models.DecimalField("Total (kg)", max_digits=14, decimal_places=2, null=True, blank=True)
    dispatch_date = models.DateField("Dispatch date", null=True, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "manifest"
        verbose_name_plural = "manifests"
        indexes = [models.Index(fields=["status"], name="manifest_207_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("documents:manifest_detail", args=[self.pk])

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
            "vehicle_ref": self.vehicle_ref,
            "package_count": self.package_count,
            "total_kg": None if self.total_kg is None else str(self.total_kg),
            "dispatch_date": None if self.dispatch_date is None else str(self.dispatch_date),
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

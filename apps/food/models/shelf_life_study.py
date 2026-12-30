from django.db import models
from django.urls import reverse

from .food_producer import FoodProducer


class ShelfLifeStudy(models.Model):
    """Shelf Life Study record in the Food Safety module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(FoodProducer, verbose_name="Food Producer",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="shelf_life_study_items")
    product_ref = models.CharField("Product ref", max_length=200, blank=True)
    study_days = models.IntegerField("Study days", null=True, blank=True)
    storage_temp_c = models.DecimalField("Storage temp (°C)", max_digits=14, decimal_places=2, null=True, blank=True)
    passed = models.BooleanField("Passed", default=False)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "shelf life study"
        verbose_name_plural = "shelf life studies"
        indexes = [models.Index(fields=["status"], name="shelf_life_study_164_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("food:shelf_life_study_detail", args=[self.pk])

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
            "product_ref": self.product_ref,
            "study_days": self.study_days,
            "storage_temp_c": None if self.storage_temp_c is None else str(self.storage_temp_c),
            "passed": self.passed,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }

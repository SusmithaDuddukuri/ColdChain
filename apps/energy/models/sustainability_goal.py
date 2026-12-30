from django.db import models
from django.urls import reverse

from .energy_meter import EnergyMeter


class SustainabilityGoal(models.Model):
    """Sustainability Goal record in the Energy & Sustainability module."""

    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        SCHEDULED = "SCHEDULED", "Scheduled"
        RUNNING = "RUNNING", "Running"
        DONE = "DONE", "Done"

    code = models.CharField("Code", max_length=40, unique=True)
    name = models.CharField("Name", max_length=160)
    status = models.CharField("Status", max_length=20, choices=Status.choices, default=Status.PLANNED)
    parent = models.ForeignKey(EnergyMeter, verbose_name="Energy Meter",
                               on_delete=models.PROTECT, null=True, blank=True, related_name="sustainability_goal_items")
    target_percent = models.IntegerField("Target (%)", null=True, blank=True)
    achieved_percent = models.IntegerField("Achieved (%)", null=True, blank=True)
    target_date = models.DateField("Target date", null=True, blank=True)
    sponsor_name = models.CharField("Sponsor name", max_length=200, blank=True)
    owner_name = models.CharField("Owner name", max_length=200, blank=True)
    priority_rank = models.IntegerField("Priority rank", null=True, blank=True)
    review_on = models.DateField("Review on", null=True, blank=True)
    reference_url = models.CharField("Reference url", max_length=200, blank=True)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created", auto_now_add=True)
    updated_at = models.DateTimeField("Last updated", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "sustainability goal"
        verbose_name_plural = "sustainability goals"
        indexes = [models.Index(fields=["status"], name="sustainability_goa_178_st")]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def get_absolute_url(self):
        return reverse("energy:sustainability_goal_detail", args=[self.pk])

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
            "target_percent": self.target_percent,
            "achieved_percent": self.achieved_percent,
            "target_date": None if self.target_date is None else str(self.target_date),
            "sponsor_name": self.sponsor_name,
            "owner_name": self.owner_name,
            "priority_rank": self.priority_rank,
            "review_on": None if self.review_on is None else str(self.review_on),
            "reference_url": self.reference_url,
            "notes": self.notes,
        }
